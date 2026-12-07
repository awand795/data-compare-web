package com.dbdiff.s3.service;

import com.dbdiff.s3.model.S3Profile;
import com.dbdiff.s3.repository.S3ProfileRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.core.ResponseBytes;
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.S3ClientBuilder;
import software.amazon.awssdk.services.s3.S3Configuration;
import software.amazon.awssdk.services.s3.model.*;
import software.amazon.awssdk.services.s3.presigner.S3Presigner;
import software.amazon.awssdk.services.s3.presigner.model.GetObjectPresignRequest;

import java.io.IOException;
import java.io.OutputStream;
import java.net.URI;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.format.DateTimeFormatter;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

@Service
public class S3GalleryService {

    private static final ZoneId JAKARTA_ZONE = ZoneId.of("Asia/Jakarta");
    private static final DateTimeFormatter MONTH_FMT = DateTimeFormatter.ofPattern("yyyy-MM").withZone(JAKARTA_ZONE);
    private static final DateTimeFormatter DATE_FMT = DateTimeFormatter.ofPattern("yyyy-MM-dd").withZone(JAKARTA_ZONE);
    private static final DateTimeFormatter TS_SUFFIX_FMT = DateTimeFormatter.ofPattern("yyyyMMdd_HHmmss").withZone(JAKARTA_ZONE);

    private static final Set<String> IMAGE_EXTENSIONS = Set.of(
            "jpg", "jpeg", "png", "gif", "webp", "bmp", "svg", "avif", "heic", "jfif"
    );

    private final Map<String, String> bucketRegionCache = new ConcurrentHashMap<>();

    @Autowired
    private S3ProfileRepository profileRepository;

    private S3Profile requireProfile(String profileId) {
        S3Profile p = profileRepository.findById(profileId);
        if (p == null) {
            throw new IllegalArgumentException("S3 Profile tidak ditemukan: " + profileId);
        }
        return p;
    }

    private Region parseRegion(String rawRegion) {
        if (rawRegion == null || rawRegion.trim().isEmpty()) {
            return Region.AP_SOUTHEAST_1;
        }
        return Region.of(rawRegion.trim());
    }

    private S3Client buildClient(S3Profile p, Region region) {
        StaticCredentialsProvider creds = StaticCredentialsProvider.create(
                AwsBasicCredentials.create(p.getAccessKey(), p.getSecretKey())
        );
        S3ClientBuilder builder = S3Client.builder()
                .region(region)
                .credentialsProvider(creds);
        if (p.getEndpointUrl() != null && !p.getEndpointUrl().trim().isEmpty()) {
            builder.endpointOverride(URI.create(p.getEndpointUrl().trim()))
                    .serviceConfiguration(S3Configuration.builder().pathStyleAccessEnabled(true).build());
        }
        return builder.build();
    }

    private S3Presigner buildPresigner(S3Profile p, Region region) {
        StaticCredentialsProvider creds = StaticCredentialsProvider.create(
                AwsBasicCredentials.create(p.getAccessKey(), p.getSecretKey())
        );
        S3Presigner.Builder builder = S3Presigner.builder()
                .region(region)
                .credentialsProvider(creds);
        if (p.getEndpointUrl() != null && !p.getEndpointUrl().trim().isEmpty()) {
            builder.endpointOverride(URI.create(p.getEndpointUrl().trim()))
                    .serviceConfiguration(S3Configuration.builder().pathStyleAccessEnabled(true).build());
        }
        return builder.build();
    }

    private Region resolveBucketRegion(S3Profile p, String bucket) {
        if (p.getEndpointUrl() != null && !p.getEndpointUrl().trim().isEmpty()) {
            return parseRegion(p.getRegion());
        }
        String cacheKey = p.getId() + ":" + bucket;
        String cached = bucketRegionCache.get(cacheKey);
        if (cached != null) {
            return Region.of(cached);
        }
        Region defaultRegion = parseRegion(p.getRegion());
        try (S3Client client = buildClient(p, defaultRegion)) {
            GetBucketLocationResponse loc = client.getBucketLocation(
                    GetBucketLocationRequest.builder().bucket(bucket).build()
            );
            String constraint = loc.locationConstraintAsString();
            String resolved = (constraint == null || constraint.isEmpty()) ? "us-east-1" : constraint;
            if ("EU".equalsIgnoreCase(resolved)) {
                resolved = "eu-west-1";
            }
            bucketRegionCache.put(cacheKey, resolved);
            return Region.of(resolved);
        } catch (Exception e) {
            return defaultRegion;
        }
    }

    public List<Map<String, Object>> testProfile(S3Profile profile) {
        try (S3Client client = buildClient(profile, parseRegion(profile.getRegion()))) {
            ListBucketsResponse resp = client.listBuckets();
            return mapBuckets(resp.buckets());
        }
    }

    public List<Map<String, Object>> listBuckets(String profileId) {
        S3Profile p = requireProfile(profileId);
        try (S3Client client = buildClient(p, parseRegion(p.getRegion()))) {
            ListBucketsResponse resp = client.listBuckets();
            return mapBuckets(resp.buckets());
        }
    }

    private List<Map<String, Object>> mapBuckets(List<Bucket> buckets) {
        List<Map<String, Object>> out = new ArrayList<>();
        if (buckets != null) {
            for (Bucket b : buckets) {
                Map<String, Object> m = new LinkedHashMap<>();
                m.put("name", b.name());
                m.put("creationDate", b.creationDate() != null ? b.creationDate().toString() : null);
                out.add(m);
            }
        }
        return out;
    }

    public Map<String, Object> listGalleryObjects(
            String profileId,
            String bucket,
            String prefix,
            String month,
            boolean includeSubfolders,
            String continuationToken,
            int maxKeys
    ) {
        return listGalleryObjects(profileId, bucket, prefix, month, "", includeSubfolders, continuationToken, maxKeys);
    }

    public Map<String, Object> listGalleryObjects(
            String profileId,
            String bucket,
            String prefix,
            String month,
            String date,
            boolean includeSubfolders,
            String continuationToken,
            int maxKeys
    ) {
        S3Profile p = requireProfile(profileId);
        Region bucketRegion = resolveBucketRegion(p, bucket);
        String cleanPrefix = (prefix == null) ? "" : prefix.trim();
        if (!cleanPrefix.isEmpty() && !cleanPrefix.endsWith("/")) {
            cleanPrefix = cleanPrefix + "/";
        }
        String targetMonth = (month == null || month.trim().isEmpty()) ? "ALL" : month.trim();
        String targetDate = (date == null || date.trim().isEmpty()) ? "ALL" : date.trim();
        int pageLimit = Math.min(Math.max(maxKeys, 50), 2000);

        List<Map<String, Object>> folders = new ArrayList<>();
        List<Map<String, Object>> items = new ArrayList<>();
        String nextToken = null;
        boolean isTruncated = false;

        try (S3Client client = buildClient(p, bucketRegion);
             S3Presigner presigner = buildPresigner(p, bucketRegion)) {

            // Always fetch immediate subfolders for navigation (first page only)
            if (continuationToken == null || continuationToken.isEmpty()) {
                ListObjectsV2Request folderReq = ListObjectsV2Request.builder()
                        .bucket(bucket)
                        .prefix(cleanPrefix)
                        .delimiter("/")
                        .maxKeys(1000)
                        .build();
                ListObjectsV2Response folderRes = client.listObjectsV2(folderReq);
                if (folderRes.commonPrefixes() != null) {
                    for (CommonPrefix cp : folderRes.commonPrefixes()) {
                        String fullPrefix = cp.prefix();
                        String folderName = fullPrefix.substring(cleanPrefix.length());
                        if (folderName.endsWith("/")) {
                            folderName = folderName.substring(0, folderName.length() - 1);
                        }
                        if (!folderName.isEmpty()) {
                            Map<String, Object> fm = new LinkedHashMap<>();
                            fm.put("name", folderName);
                            fm.put("prefix", fullPrefix);
                            folders.add(fm);
                        }
                    }
                }
            }

            // Scan objects until we collect up to pageLimit matching images (or reach end)
            String currentToken = (continuationToken != null && !continuationToken.isEmpty()) ? continuationToken : null;
            int safetyLoops = 0;
            do {
                ListObjectsV2Request.Builder reqBuilder = ListObjectsV2Request.builder()
                        .bucket(bucket)
                        .prefix(cleanPrefix)
                        .maxKeys(1000);
                if (!includeSubfolders) {
                    reqBuilder.delimiter("/");
                }
                if (currentToken != null) {
                    reqBuilder.continuationToken(currentToken);
                }

                ListObjectsV2Response res = client.listObjectsV2(reqBuilder.build());
                if (res.contents() != null) {
                    for (S3Object obj : res.contents()) {
                        String key = obj.key();
                        if (key == null || key.endsWith("/")) continue;
                        if (!isImageKey(key)) continue;

                        Instant lm = obj.lastModified();
                        if (!"ALL".equalsIgnoreCase(targetDate)) {
                            if (lm == null) continue;
                            String objDate = DATE_FMT.format(lm);
                            if (!targetDate.equals(objDate)) continue;
                        } else if (!"ALL".equalsIgnoreCase(targetMonth)) {
                            if (lm == null) continue;
                            String objMonth = MONTH_FMT.format(lm);
                            if (!targetMonth.equals(objMonth)) continue;
                        }

                        String presignedUrl = presignGetUrl(presigner, bucket, key);
                        String fileName = key.contains("/") ? key.substring(key.lastIndexOf('/') + 1) : key;
                        String dateKey = lm != null ? DATE_FMT.format(lm) : "Unknown";

                        Map<String, Object> item = new LinkedHashMap<>();
                        item.put("key", key);
                        item.put("fileName", fileName);
                        item.put("size", obj.size() != null ? obj.size() : 0L);
                        item.put("lastModified", lm != null ? lm.toString() : null);
                        item.put("dateKey", dateKey);
                        item.put("url", presignedUrl);
                        items.add(item);
                    }
                }

                isTruncated = Boolean.TRUE.equals(res.isTruncated());
                currentToken = res.nextContinuationToken();
                nextToken = isTruncated ? currentToken : null;
                safetyLoops++;
            } while (isTruncated && items.size() < pageLimit && safetyLoops < 30);
        }

        // Sort newest first
        items.sort((a, b) -> {
            String lmA = (String) a.get("lastModified");
            String lmB = (String) b.get("lastModified");
            if (lmA == null && lmB == null) return 0;
            if (lmA == null) return 1;
            if (lmB == null) return -1;
            return lmB.compareTo(lmA);
        });

        Map<String, Object> result = new LinkedHashMap<>();
        result.put("bucket", bucket);
        result.put("prefix", cleanPrefix);
        result.put("month", targetMonth);
        result.put("region", bucketRegion.id());
        result.put("folders", folders);
        result.put("items", items);
        result.put("isTruncated", isTruncated);
        result.put("nextContinuationToken", nextToken);
        return result;
    }

    public Map<String, Object> deleteObjects(String profileId, String bucket, List<String> keys) {
        if (keys == null || keys.isEmpty()) {
            return Map.of("deletedCount", 0, "errors", List.of());
        }
        S3Profile p = requireProfile(profileId);
        Region bucketRegion = resolveBucketRegion(p, bucket);

        int deletedCount = 0;
        List<Map<String, String>> errors = new ArrayList<>();

        try (S3Client client = buildClient(p, bucketRegion)) {
            for (int i = 0; i < keys.size(); i += 1000) {
                List<String> chunk = keys.subList(i, Math.min(i + 1000, keys.size()));
                List<ObjectIdentifier> objIds = chunk.stream()
                        .map(k -> ObjectIdentifier.builder().key(k).build())
                        .toList();
                DeleteObjectsRequest req = DeleteObjectsRequest.builder()
                        .bucket(bucket)
                        .delete(Delete.builder().objects(objIds).build())
                        .build();
                DeleteObjectsResponse resp = client.deleteObjects(req);
                if (resp.deleted() != null) {
                    deletedCount += resp.deleted().size();
                }
                if (resp.errors() != null) {
                    for (S3Error err : resp.errors()) {
                        errors.add(Map.of(
                                "key", err.key() != null ? err.key() : "",
                                "message", err.message() != null ? err.message() : "Unknown error"
                        ));
                    }
                }
            }
        }

        Map<String, Object> out = new LinkedHashMap<>();
        out.put("deletedCount", deletedCount);
        out.put("errors", errors);
        return out;
    }

    public record DownloadedObject(
            String key,
            String fileName,
            String contentType,
            long size,
            Instant lastModified,
            byte[] bytes
    ) {}

    public Map<String, Object> uploadBytes(
            String profileId,
            String bucket,
            String folder,
            String rawFileName,
            byte[] bytes,
            String contentType,
            boolean overwrite
    ) {
        if (bytes == null || bytes.length == 0) {
            throw new IllegalArgumentException("File kosong.");
        }
        S3Profile p = requireProfile(profileId);
        Region bucketRegion = resolveBucketRegion(p, bucket);

        String cleanFileName = sanitizeFileName(rawFileName);
        String cleanFolder = normalizeFolderPrefix(folder);
        String resolvedContentType = (contentType != null && !contentType.trim().isEmpty())
                ? contentType.trim()
                : guessContentType(cleanFileName);

        try (S3Client client = buildClient(p, bucketRegion);
             S3Presigner presigner = buildPresigner(p, bucketRegion)) {

            String targetKey = cleanFolder + cleanFileName;
            if (!overwrite) {
                targetKey = resolveUniqueKey(client, bucket, cleanFolder, cleanFileName);
            }

            PutObjectRequest putReq = PutObjectRequest.builder()
                    .bucket(bucket)
                    .key(targetKey)
                    .contentType(resolvedContentType)
                    .contentLength((long) bytes.length)
                    .build();

            client.putObject(putReq, RequestBody.fromBytes(bytes));

            Instant now = Instant.now();
            String finalFileName = targetKey.contains("/")
                    ? targetKey.substring(targetKey.lastIndexOf('/') + 1)
                    : targetKey;

            Map<String, Object> item = new LinkedHashMap<>();
            item.put("key", targetKey);
            item.put("fileName", finalFileName);
            item.put("folder", cleanFolder);
            item.put("contentType", resolvedContentType);
            item.put("size", bytes.length);
            item.put("lastModified", now.toString());
            item.put("dateKey", DATE_FMT.format(now));
            item.put("url", presignGetUrl(presigner, bucket, targetKey));
            return item;
        }
    }

    public DownloadedObject downloadObject(String profileId, String bucket, String key) {
        if (key == null || key.trim().isEmpty()) {
            throw new IllegalArgumentException("Key file wajib diisi.");
        }
        S3Profile p = requireProfile(profileId);
        Region bucketRegion = resolveBucketRegion(p, bucket);
        String cleanKey = key.trim().replaceAll("^/+", "");

        try (S3Client client = buildClient(p, bucketRegion)) {
            GetObjectRequest getReq = GetObjectRequest.builder()
                    .bucket(bucket)
                    .key(cleanKey)
                    .build();
            ResponseBytes<GetObjectResponse> respBytes = client.getObjectAsBytes(getReq);
            GetObjectResponse meta = respBytes.response();
            String fileName = cleanKey.contains("/")
                    ? cleanKey.substring(cleanKey.lastIndexOf('/') + 1)
                    : cleanKey;
            String ct = meta.contentType() != null && !meta.contentType().isEmpty()
                    ? meta.contentType()
                    : guessContentType(fileName);
            long size = meta.contentLength() != null ? meta.contentLength() : respBytes.asByteArray().length;
            return new DownloadedObject(
                    cleanKey,
                    fileName,
                    ct,
                    size,
                    meta.lastModified(),
                    respBytes.asByteArray()
            );
        }
    }

    public void streamZip(String profileId, String bucket, List<String> keys, OutputStream out) throws IOException {
        if (keys == null || keys.isEmpty()) {
            throw new IllegalArgumentException("Daftar key kosong.");
        }
        S3Profile p = requireProfile(profileId);
        Region bucketRegion = resolveBucketRegion(p, bucket);
        Set<String> usedEntryNames = new HashSet<>();

        try (S3Client client = buildClient(p, bucketRegion);
             ZipOutputStream zos = new ZipOutputStream(out)) {
            for (String rawKey : keys) {
                if (rawKey == null || rawKey.trim().isEmpty()) continue;
                String cleanKey = rawKey.trim().replaceAll("^/+", "");
                GetObjectRequest getReq = GetObjectRequest.builder()
                        .bucket(bucket)
                        .key(cleanKey)
                        .build();
                ResponseBytes<GetObjectResponse> respBytes = client.getObjectAsBytes(getReq);

                String baseName = cleanKey.contains("/")
                        ? cleanKey.substring(cleanKey.lastIndexOf('/') + 1)
                        : cleanKey;
                String entryName = baseName;
                int counter = 1;
                while (usedEntryNames.contains(entryName)) {
                    int dot = baseName.lastIndexOf('.');
                    if (dot > 0) {
                        entryName = baseName.substring(0, dot) + "_" + counter + baseName.substring(dot);
                    } else {
                        entryName = baseName + "_" + counter;
                    }
                    counter++;
                }
                usedEntryNames.add(entryName);

                zos.putNextEntry(new ZipEntry(entryName));
                zos.write(respBytes.asByteArray());
                zos.closeEntry();
            }
            zos.finish();
        }
    }

    private String resolveUniqueKey(S3Client client, String bucket, String folder, String fileName) {
        String candidate = folder + fileName;
        if (!objectExists(client, bucket, candidate)) {
            return candidate;
        }
        String suffix = TS_SUFFIX_FMT.format(Instant.now());
        int dot = fileName.lastIndexOf('.');
        String stem = dot > 0 ? fileName.substring(0, dot) : fileName;
        String ext = dot > 0 ? fileName.substring(dot) : "";

        candidate = folder + stem + "_" + suffix + ext;
        int seq = 1;
        while (objectExists(client, bucket, candidate) && seq < 50) {
            candidate = folder + stem + "_" + suffix + "_" + seq + ext;
            seq++;
        }
        return candidate;
    }

    private boolean objectExists(S3Client client, String bucket, String key) {
        try {
            client.headObject(HeadObjectRequest.builder().bucket(bucket).key(key).build());
            return true;
        } catch (NoSuchKeyException e) {
            return false;
        } catch (S3Exception e) {
            if (e.statusCode() == 404) return false;
            throw e;
        }
    }

    public static String normalizeFolderPrefix(String folder) {
        if (folder == null) return "";
        String cleaned = folder.trim().replace("\\", "/");
        cleaned = cleaned.replaceAll("^/+", "").replaceAll("/+$", "");
        if (cleaned.isEmpty() || cleaned.contains("..")) {
            return "";
        }
        return cleaned + "/";
    }

    public static String sanitizeFileName(String rawFileName) {
        String name = rawFileName == null ? "" : rawFileName.trim().replace("\\", "/");
        if (name.contains("/")) {
            name = name.substring(name.lastIndexOf('/') + 1);
        }
        name = name.replaceAll("[\\r\\n]", "").replace("..", "");
        if (name.isEmpty()) {
            name = "image_" + TS_SUFFIX_FMT.format(Instant.now()) + ".png";
        }
        return name;
    }

    public static String guessContentType(String fileName) {
        int dot = fileName.lastIndexOf('.');
        String ext = dot >= 0 && dot < fileName.length() - 1
                ? fileName.substring(dot + 1).toLowerCase(Locale.ROOT)
                : "";
        return switch (ext) {
            case "jpg", "jpeg", "jfif" -> "image/jpeg";
            case "png" -> "image/png";
            case "gif" -> "image/gif";
            case "webp" -> "image/webp";
            case "bmp" -> "image/bmp";
            case "svg" -> "image/svg+xml";
            case "avif" -> "image/avif";
            case "heic" -> "image/heic";
            default -> "application/octet-stream";
        };
    }

    private String presignGetUrl(S3Presigner presigner, String bucket, String key) {
        GetObjectRequest getReq = GetObjectRequest.builder()
                .bucket(bucket)
                .key(key)
                .build();
        GetObjectPresignRequest presignReq = GetObjectPresignRequest.builder()
                .signatureDuration(Duration.ofMinutes(60))
                .getObjectRequest(getReq)
                .build();
        return presigner.presignGetObject(presignReq).url().toString();
    }

    private boolean isImageKey(String key) {
        int dot = key.lastIndexOf('.');
        if (dot < 0 || dot == key.length() - 1) return false;
        String ext = key.substring(dot + 1).toLowerCase(Locale.ROOT);
        return IMAGE_EXTENSIONS.contains(ext);
    }
}
