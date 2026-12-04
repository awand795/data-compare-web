package com.dbdiff.service;

import com.dbdiff.model.ApiEndpoint;
import com.dbdiff.s3.model.S3ApiToken;
import com.dbdiff.s3.repository.S3ApiTokenRepository;
import com.dbdiff.s3.service.S3GalleryService;
import net.coobird.thumbnailator.Thumbnails;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Shared helper for processing file / base64 uploads on API Builder endpoints,
 * supporting both DATABASE storage (byte[]/base64 params) and S3 storage.
 */
@Service
public class ApiFileUploadService {

    private static final Logger log = LoggerFactory.getLogger(ApiFileUploadService.class);
    private static final Pattern TEMPLATE_PATTERN = Pattern.compile("\\{\\{\\s*([a-zA-Z0-9_.-]+)\\s*\\}\\}");

    @Autowired(required = false)
    private S3ApiTokenRepository s3ApiTokenRepository;

    @Autowired(required = false)
    private S3GalleryService s3GalleryService;

    /**
     * Ensures raw base64 strings (without data: URI prefix) on the configured fileParamName
     * are also decoded and compressed when enableFileUpload is active, then if target == S3,
     * uploads the bytes to S3 and injects :<param>, :<param>_s3_key, :<param>_s3_folder, :<param>_file_name.
     */
    public void processS3TargetIfEnabled(
            ApiEndpoint endpoint,
            Map<String, Object> allParams,
            Map<String, Object> uploadMetadata
    ) {
        if (endpoint == null || !endpoint.isEnableFileUpload()) {
            return;
        }

        String fileParam = (endpoint.getFileParamName() != null && !endpoint.getFileParamName().trim().isEmpty())
                ? endpoint.getFileParamName().trim()
                : "foto";

        // 1. Ensure raw base64 (without data: prefix) on fileParam is decoded if not already processed
        ensureDecodedIfBase64(endpoint, allParams, fileParam, uploadMetadata);

        // 2. If target is DATABASE (default), nothing further to do
        if (!"S3".equalsIgnoreCase(endpoint.getFileStorageTarget())) {
            return;
        }

        if (s3ApiTokenRepository == null || s3GalleryService == null) {
            throw new IllegalStateException("Layanan S3 belum tersedia di server.");
        }
        String tokenId = endpoint.getS3TokenId();
        if (tokenId == null || tokenId.trim().isEmpty()) {
            throw new IllegalArgumentException("Endpoint diset ke storage S3, tetapi S3 Token belum dipilih.");
        }

        S3ApiToken token = s3ApiTokenRepository.findById(tokenId.trim());
        if (token == null || !token.isActive()) {
            throw new IllegalArgumentException("S3 Token yang dipilih tidak ditemukan atau tidak aktif.");
        }
        if (!token.isAllowUpload()) {
            throw new IllegalArgumentException("S3 Token '" + token.getName() + "' tidak memiliki izin Upload.");
        }

        // Locate bytes from allParams
        byte[] fileBytes = extractBytes(allParams, fileParam);
        if (fileBytes == null || fileBytes.length == 0) {
            // No file payload provided in this request; skip S3 upload gracefully
            return;
        }

        String mime = str(allParams.get(fileParam + "_mime"));
        if (mime.isEmpty()) mime = "image/jpeg";

        String ext = extensionFromMime(mime);
        String resolvedFolder = renderTemplate(endpoint.getS3Folder(), allParams);
        String targetFolder = combineFolder(token.getBasePrefix(), resolvedFolder);

        String fileNameTemplate = endpoint.getS3FileNameTemplate();
        String rawFileName;
        if (fileNameTemplate != null && !fileNameTemplate.trim().isEmpty()) {
            rawFileName = renderTemplate(fileNameTemplate, allParams);
        } else {
            String existingName = str(allParams.get(fileParam + "_name"));
            if (!existingName.isEmpty() && !"upload.jpg".equals(existingName)) {
                rawFileName = existingName;
            } else {
                rawFileName = "upload_" + System.currentTimeMillis() + "." + ext;
            }
        }
        if (!rawFileName.contains(".")) {
            rawFileName = rawFileName + "." + ext;
        }

        Map<String, Object> uploaded = s3GalleryService.uploadBytes(
                token.getProfileId(),
                token.getBucket(),
                targetFolder,
                rawFileName,
                fileBytes,
                mime,
                false
        );

        String s3Key = str(uploaded.get("key"));
        String s3Folder = str(uploaded.get("folder"));
        String s3FileName = str(uploaded.get("fileName"));
        String s3PhotoUrl = "/api/s3/v1/photo?folder=" + urlEncode(s3Folder)
                + "&fileName=" + urlEncode(s3FileName)
                + "&token=" + urlEncode(token.getToken());

        // Replace :<fileParam> with the S3 object key, and expose S3 variables
        allParams.put(fileParam, s3Key);
        allParams.put(fileParam + "_s3_key", s3Key);
        allParams.put(fileParam + "_s3_folder", s3Folder);
        allParams.put(fileParam + "_file_name", s3FileName);
        allParams.put(fileParam + "_name", s3FileName);
        allParams.put(fileParam + "_s3_url", s3PhotoUrl);

        if (uploadMetadata != null) {
            uploadMetadata.put("storage", "S3");
            uploadMetadata.put("s3_bucket", token.getBucket());
            uploadMetadata.put("s3_key", s3Key);
            uploadMetadata.put("s3_folder", s3Folder);
            uploadMetadata.put("s3_file_name", s3FileName);
        }

        log.info("API Builder S3 upload succeeded for endpoint '{}' -> bucket={}, key={}",
                endpoint.getEndpointPath(), token.getBucket(), s3Key);
    }

    private void ensureDecodedIfBase64(
            ApiEndpoint endpoint,
            Map<String, Object> allParams,
            String fileParam,
            Map<String, Object> uploadMetadata
    ) {
        for (String key : new String[]{fileParam, "file", "foto", "image"}) {
            Object val = allParams.get(key);
            if (val instanceof byte[]) {
                if (!key.equals(fileParam)) {
                    allParams.putIfAbsent(fileParam, val);
                }
                return;
            }
            if (val instanceof String strVal && !strVal.trim().isEmpty()) {
                // Skip if already an S3 key or URL
                if (strVal.startsWith("http://") || strVal.startsWith("https://")) {
                    continue;
                }
                try {
                    String mime = "image/jpeg";
                    String b64 = strVal.trim();
                    if (b64.startsWith("data:") && b64.contains(",")) {
                        int comma = b64.indexOf(',');
                        String header = b64.substring(5, comma);
                        if (header.contains(";")) {
                            mime = header.substring(0, header.indexOf(';')).trim();
                        }
                        b64 = b64.substring(comma + 1);
                    }
                    b64 = b64.replaceAll("\\s+", "");
                    byte[] decoded = Base64.getDecoder().decode(b64);
                    if (decoded.length == 0) continue;

                    long maxBytes = (long) (endpoint.getMaxFileSizeMb() != null ? endpoint.getMaxFileSizeMb() : 10) * 1024L * 1024L;
                    if (decoded.length > maxBytes) {
                        throw new IllegalArgumentException("Ukuran file melebihi batas maksimal " + endpoint.getMaxFileSizeMb() + " MB.");
                    }

                    byte[] finalBytes = decoded;
                    boolean wasComp = false;
                    if (endpoint.isAutoCompressImage() && mime.startsWith("image/")) {
                        try {
                            ByteArrayOutputStream baos = new ByteArrayOutputStream();
                            int maxW = endpoint.getImageMaxWidth() != null ? endpoint.getImageMaxWidth() : 1920;
                            int maxH = endpoint.getImageMaxHeight() != null ? endpoint.getImageMaxHeight() : 1920;
                            int qPct = endpoint.getImageQualityPercent() != null ? endpoint.getImageQualityPercent() : 80;
                            double q = Math.min(1.0, Math.max(0.05, (double) qPct / 100.0));
                            Thumbnails.of(new ByteArrayInputStream(decoded))
                                    .size(maxW, maxH)
                                    .outputQuality(q)
                                    .toOutputStream(baos);
                            byte[] comp = baos.toByteArray();
                            if (comp.length > 0 && comp.length < finalBytes.length) {
                                finalBytes = comp;
                                wasComp = true;
                            }
                        } catch (Exception ignored) {}
                    }

                    String newB64 = Base64.getEncoder().encodeToString(finalBytes);
                    String dataUri = "data:" + mime + ";base64," + newB64;

                    allParams.put(key, finalBytes);
                    allParams.put(key + "_bytes", finalBytes);
                    allParams.put(key + "_base64", newB64);
                    allParams.put(key + "_base64_data", dataUri);
                    allParams.put(key + "_mime", mime);
                    allParams.put(key + "_size", (long) finalBytes.length);
                    allParams.put(key + "_original_size", (long) decoded.length);

                    if (!key.equals(fileParam)) {
                        allParams.put(fileParam, finalBytes);
                        allParams.put(fileParam + "_bytes", finalBytes);
                        allParams.put(fileParam + "_base64", newB64);
                        allParams.put(fileParam + "_base64_data", dataUri);
                        allParams.put(fileParam + "_mime", mime);
                        allParams.put(fileParam + "_size", (long) finalBytes.length);
                        allParams.put(fileParam + "_original_size", (long) decoded.length);
                    }

                    if (uploadMetadata != null) {
                        uploadMetadata.put("field", fileParam);
                        uploadMetadata.put("original_size", (long) decoded.length);
                        uploadMetadata.put("size", (long) finalBytes.length);
                        uploadMetadata.put("mime_type", mime);
                        uploadMetadata.put("compressed", wasComp);
                    }
                    return;
                } catch (IllegalArgumentException ex) {
                    // Propagate size limit error, ignore non-base64 strings
                    if (ex.getMessage() != null && ex.getMessage().contains("batas maksimal")) {
                        throw ex;
                    }
                }
            }
        }
    }

    private byte[] extractBytes(Map<String, Object> allParams, String fileParam) {
        for (String key : new String[]{fileParam + "_bytes", fileParam, "file_bytes", "file", "foto_bytes", "foto", "image_bytes", "image"}) {
            Object v = allParams.get(key);
            if (v instanceof byte[] b && b.length > 0) {
                return b;
            }
        }
        return null;
    }

    private String renderTemplate(String template, Map<String, Object> params) {
        if (template == null || template.trim().isEmpty()) return "";
        Matcher m = TEMPLATE_PATTERN.matcher(template.trim());
        StringBuffer sb = new StringBuffer();
        while (m.find()) {
            String key = m.group(1);
            String val;
            if ("timestamp".equalsIgnoreCase(key)) {
                val = String.valueOf(System.currentTimeMillis());
            } else if ("uuid".equalsIgnoreCase(key)) {
                val = UUID.randomUUID().toString().substring(0, 8);
            } else {
                Object raw = params.get(key);
                val = raw != null ? raw.toString().trim() : "";
            }
            // Sanitize path traversal
            val = val.replace("..", "").replace("\\", "/");
            m.appendReplacement(sb, Matcher.quoteReplacement(val));
        }
        m.appendTail(sb);
        return sb.toString();
    }

    private String combineFolder(String basePrefix, String subFolder) {
        String base = S3GalleryService.normalizeFolderPrefix(basePrefix);
        String sub = S3GalleryService.normalizeFolderPrefix(subFolder);
        return base + sub;
    }

    private String extensionFromMime(String mime) {
        if (mime == null) return "jpg";
        String m = mime.toLowerCase(Locale.ROOT);
        if (m.contains("png")) return "png";
        if (m.contains("webp")) return "webp";
        if (m.contains("gif")) return "gif";
        if (m.contains("pdf")) return "pdf";
        return "jpg";
    }

    private String urlEncode(String val) {
        if (val == null) return "";
        return URLEncoder.encode(val, StandardCharsets.UTF_8);
    }

    private String str(Object o) {
        return o == null ? "" : o.toString().trim();
    }
}
