package com.dbdiff.s3.service;

import com.dbdiff.s3.model.S3Profile;
import com.dbdiff.s3.repository.S3ProfileRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.S3ClientBuilder;
import software.amazon.awssdk.services.s3.S3Configuration;
import software.amazon.awssdk.services.s3.model.*;
import software.amazon.awssdk.services.s3.presigner.S3Presigner;
import software.amazon.awssdk.services.s3.presigner.model.GetObjectPresignRequest;

import java.net.URI;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.format.DateTimeFormatter;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

@Service
public class S3GalleryService {

    private static final ZoneId JAKARTA_ZONE = ZoneId.of("Asia/Jakarta");
    private static final DateTimeFormatter MONTH_FMT = DateTimeFormatter.ofPattern("yyyy-MM").withZone(JAKARTA_ZONE);
    private static final DateTimeFormatter DATE_FMT = DateTimeFormatter.ofPattern("yyyy-MM-dd").withZone(JAKARTA_ZONE);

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
        S3Profile p = requireProfile(profileId);
        Region bucketRegion = resolveBucketRegion(p, bucket);
        String cleanPrefix = (prefix == null) ? "" : prefix.trim();
        String targetMonth = (month == null || month.trim().isEmpty()) ? "ALL" : month.trim();
        int pageLimit = Math.min(Math.max(maxKeys, 50), 1000);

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
                        if (!"ALL".equalsIgnoreCase(targetMonth)) {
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
            } while (isTruncated && items.size() < pageLimit && safetyLoops < 15);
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
