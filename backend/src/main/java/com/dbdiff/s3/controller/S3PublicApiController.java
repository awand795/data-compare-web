package com.dbdiff.s3.controller;

import com.dbdiff.s3.model.S3ApiToken;
import com.dbdiff.s3.repository.S3ApiTokenRepository;
import com.dbdiff.s3.service.S3GalleryService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.*;

@RestController
@CrossOrigin(origins = "*")
@RequestMapping("/api/s3/v1")
public class S3PublicApiController {

    @Autowired
    private S3ApiTokenRepository tokenRepository;

    @Autowired
    private S3GalleryService galleryService;

    private S3ApiToken authenticate(String authorization, String apiKeyHeader) {
        return authenticate(authorization, apiKeyHeader, null, null);
    }

    private S3ApiToken authenticate(String authorization, String apiKeyHeader, String queryToken, String queryApiKey) {
        String raw = null;
        if (authorization != null && authorization.trim().toLowerCase(Locale.ROOT).startsWith("bearer ")) {
            raw = authorization.trim().substring(7).trim();
        } else if (apiKeyHeader != null && !apiKeyHeader.trim().isEmpty()) {
            raw = apiKeyHeader.trim();
        } else if (queryToken != null && !queryToken.trim().isEmpty()) {
            raw = queryToken.trim();
        } else if (queryApiKey != null && !queryApiKey.trim().isEmpty()) {
            raw = queryApiKey.trim();
        }
        if (raw == null || raw.isEmpty()) {
            return null;
        }
        S3ApiToken token = tokenRepository.findByToken(raw);
        if (token == null || !token.isActive()) {
            return null;
        }
        return token;
    }

    private ResponseEntity<?> unauthorized() {
        return ResponseEntity.status(HttpStatus.UNAUTHORIZED)
                .body(Map.of("success", false, "error", "Token API tidak valid atau tidak aktif."));
    }

    private ResponseEntity<?> forbidden(String action) {
        return ResponseEntity.status(HttpStatus.FORBIDDEN)
                .body(Map.of("success", false, "error", "Token ini tidak memiliki izin untuk aksi: " + action));
    }

    private String combineFolder(String basePrefix, String folder) {
        String base = S3GalleryService.normalizeFolderPrefix(basePrefix);
        String sub = S3GalleryService.normalizeFolderPrefix(folder);
        return base + sub;
    }

    private String resolveKeyFromInput(S3ApiToken token, String keyInput, String folderInput, String fileNameInput) {
        String base = S3GalleryService.normalizeFolderPrefix(token.getBasePrefix());
        if (keyInput != null && !keyInput.trim().isEmpty()) {
            String cleanKey = keyInput.trim().replace("\\", "/").replaceAll("^/+", "");
            if (cleanKey.contains("..")) {
                throw new IllegalArgumentException("Key tidak valid.");
            }
            if (!base.isEmpty() && !cleanKey.startsWith(base)) {
                cleanKey = base + cleanKey;
            }
            return cleanKey;
        }
        String folder = combineFolder(token.getBasePrefix(), folderInput);
        String fileName = S3GalleryService.sanitizeFileName(fileNameInput);
        return folder + fileName;
    }

    private byte[] decodeBase64Payload(String rawBase64, String[] outDetectedContentType) {
        if (rawBase64 == null || rawBase64.trim().isEmpty()) {
            throw new IllegalArgumentException("Data base64 kosong.");
        }
        String payload = rawBase64.trim();
        if (payload.startsWith("data:") && payload.contains(",")) {
            int comma = payload.indexOf(',');
            String header = payload.substring(5, comma);
            if (header.contains(";")) {
                outDetectedContentType[0] = header.substring(0, header.indexOf(';')).trim();
            }
            payload = payload.substring(comma + 1);
        }
        payload = payload.replaceAll("\\s+", "");
        return Base64.getDecoder().decode(payload);
    }

    private Map<String, Object> buildBase64PhotoResponse(S3GalleryService.DownloadedObject obj) {
        String b64 = Base64.getEncoder().encodeToString(obj.bytes());
        String folder = obj.key().contains("/")
                ? obj.key().substring(0, obj.key().lastIndexOf('/') + 1)
                : "";
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("key", obj.key());
        out.put("fileName", obj.fileName());
        out.put("folder", folder);
        out.put("contentType", obj.contentType());
        out.put("size", obj.size());
        out.put("lastModified", obj.lastModified() != null ? obj.lastModified().toString() : null);
        out.put("base64", b64);
        out.put("dataUri", "data:" + obj.contentType() + ";base64," + b64);
        return out;
    }

    /**
     * Upload single or multiple base64 photos.
     * Body:
     * {
     *   "folder": "invoices/2026-12",
     *   "overwrite": false,
     *   "files": [
     *     { "fileName": "foto1.jpg", "base64": "...", "folder": "optional-override", "contentType": "image/jpeg" }
     *   ]
     * }
     * Or shorthand single file: { "fileName": "foto1.jpg", "base64": "...", "folder": "..." }
     */
    @PostMapping("/upload")
    @SuppressWarnings("unchecked")
    public ResponseEntity<?> uploadPhotos(
            @RequestHeader(value = "Authorization", required = false) String authorization,
            @RequestHeader(value = "X-API-Key", required = false) String apiKey,
            @RequestBody Map<String, Object> body
    ) {
        S3ApiToken token = authenticate(authorization, apiKey);
        if (token == null) return unauthorized();
        if (!token.isAllowUpload()) return forbidden("upload");

        try {
            String defaultFolder = body.get("folder") != null ? body.get("folder").toString() : "";
            boolean overwrite = Boolean.TRUE.equals(body.get("overwrite"));

            List<Map<String, Object>> filesInput;
            if (body.get("files") instanceof List) {
                filesInput = (List<Map<String, Object>>) body.get("files");
            } else if (body.get("base64") != null) {
                filesInput = List.of(body);
            } else {
                return ResponseEntity.badRequest().body(Map.of(
                        "success", false,
                        "error", "Body harus berisi array 'files' atau field 'base64' & 'fileName'."
                ));
            }

            List<Map<String, Object>> uploaded = new ArrayList<>();
            List<Map<String, String>> errors = new ArrayList<>();

            for (Map<String, Object> f : filesInput) {
                String fileName = f.get("fileName") != null ? f.get("fileName").toString() : "";
                try {
                    String rawB64 = f.get("base64") != null ? f.get("base64").toString() : "";
                    String itemFolder = f.get("folder") != null ? f.get("folder").toString() : defaultFolder;
                    String explicitCt = f.get("contentType") != null ? f.get("contentType").toString() : null;
                    boolean itemOverwrite = f.containsKey("overwrite")
                            ? Boolean.TRUE.equals(f.get("overwrite"))
                            : overwrite;

                    String[] detectedCt = new String[1];
                    byte[] bytes = decodeBase64Payload(rawB64, detectedCt);
                    String ct = (explicitCt != null && !explicitCt.isBlank()) ? explicitCt : detectedCt[0];

                    String targetFolder = combineFolder(token.getBasePrefix(), itemFolder);
                    Map<String, Object> resItem = galleryService.uploadBytes(
                            token.getProfileId(),
                            token.getBucket(),
                            targetFolder,
                            fileName,
                            bytes,
                            ct,
                            itemOverwrite
                    );
                    resItem.remove("url"); // Public base64 API returns key/metadata cleanly
                    uploaded.add(resItem);
                } catch (Exception ex) {
                    errors.add(Map.of(
                            "fileName", fileName,
                            "message", ex.getMessage() != null ? ex.getMessage() : "Upload gagal"
                    ));
                }
            }

            Map<String, Object> resp = new LinkedHashMap<>();
            resp.put("success", errors.isEmpty());
            resp.put("bucket", token.getBucket());
            resp.put("uploadedCount", uploaded.size());
            resp.put("uploaded", uploaded);
            resp.put("errors", errors);
            return ResponseEntity.ok(resp);
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("success", false, "error", e.getMessage()));
        }
    }

    /**
     * Get single photo as base64 JSON or raw image bytes (for NetworkImage / <img>) by key or folder + fileName.
     * Supports auth via Authorization / X-API-Key headers or ?token=... / ?api_key=... query params.
     */
    @GetMapping("/photo")
    public ResponseEntity<?> getSinglePhoto(
            @RequestHeader(value = "Authorization", required = false) String authorization,
            @RequestHeader(value = "X-API-Key", required = false) String apiKey,
            @RequestParam(required = false) String token,
            @RequestParam(name = "api_key", required = false) String queryApiKey,
            @RequestParam(required = false) String key,
            @RequestParam(required = false, defaultValue = "") String folder,
            @RequestParam(required = false) String fileName,
            @RequestParam(required = false, defaultValue = "false") boolean raw,
            @RequestParam(required = false, defaultValue = "") String format
    ) {
        S3ApiToken s3Token = authenticate(authorization, apiKey, token, queryApiKey);
        if (s3Token == null) return unauthorized();
        if (!s3Token.isAllowGet()) return forbidden("get");

        try {
            if ((key == null || key.isBlank()) && (fileName == null || fileName.isBlank())) {
                return ResponseEntity.badRequest().body(Map.of(
                        "success", false,
                        "error", "Parameter 'key' atau 'fileName' wajib diisi."
                ));
            }
            String resolvedKey = resolveKeyFromInput(s3Token, key, folder, fileName);
            S3GalleryService.DownloadedObject obj = galleryService.downloadObject(
                    s3Token.getProfileId(), s3Token.getBucket(), resolvedKey
            );

            boolean hasQueryToken = (token != null && !token.isBlank()) || (queryApiKey != null && !queryApiKey.isBlank());
            boolean returnRawBytes = raw || (hasQueryToken && !"json".equalsIgnoreCase(format));
            if (returnRawBytes) {
                org.springframework.http.MediaType mediaType = org.springframework.http.MediaType.APPLICATION_OCTET_STREAM;
                try {
                    if (obj.contentType() != null && !obj.contentType().isBlank()) {
                        mediaType = org.springframework.http.MediaType.parseMediaType(obj.contentType());
                    }
                } catch (Exception ignored) {}
                return ResponseEntity.ok()
                        .contentType(mediaType)
                        .header(org.springframework.http.HttpHeaders.CACHE_CONTROL, "private, max-age=3600")
                        .body(obj.bytes());
            }

            Map<String, Object> resp = buildBase64PhotoResponse(obj);
            resp.put("success", true);
            return ResponseEntity.ok(resp);
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("success", false, "error", e.getMessage()));
        }
    }

    /**
     * Get single or multiple photos as base64 via POST JSON.
     * Supports: { "key": "..." } or { "folder": "...", "fileName": "..." }
     * or { "keys": ["..."] } or { "files": [{ "folder": "...", "fileName": "..." }] }
     */
    @PostMapping("/get")
    @SuppressWarnings("unchecked")
    public ResponseEntity<?> getPhotosPost(
            @RequestHeader(value = "Authorization", required = false) String authorization,
            @RequestHeader(value = "X-API-Key", required = false) String apiKey,
            @RequestBody Map<String, Object> body
    ) {
        S3ApiToken token = authenticate(authorization, apiKey);
        if (token == null) return unauthorized();
        if (!token.isAllowGet()) return forbidden("get");

        try {
            List<String> keysToFetch = new ArrayList<>();
            if (body.get("keys") instanceof List<?> list) {
                for (Object k : list) {
                    if (k != null && !k.toString().isBlank()) {
                        keysToFetch.add(resolveKeyFromInput(token, k.toString(), null, null));
                    }
                }
            } else if (body.get("files") instanceof List<?> files) {
                String defaultFolder = body.get("folder") != null ? body.get("folder").toString() : "";
                for (Object item : files) {
                    if (item instanceof Map<?, ?> m) {
                        String k = m.get("key") != null ? m.get("key").toString() : null;
                        String f = m.get("folder") != null ? m.get("folder").toString() : defaultFolder;
                        String fn = m.get("fileName") != null ? m.get("fileName").toString() : null;
                        keysToFetch.add(resolveKeyFromInput(token, k, f, fn));
                    }
                }
            } else {
                String k = body.get("key") != null ? body.get("key").toString() : null;
                String f = body.get("folder") != null ? body.get("folder").toString() : "";
                String fn = body.get("fileName") != null ? body.get("fileName").toString() : null;
                if ((k == null || k.isBlank()) && (fn == null || fn.isBlank())) {
                    return ResponseEntity.badRequest().body(Map.of(
                            "success", false,
                            "error", "Kirim 'key', 'fileName', 'keys', atau 'files'."
                    ));
                }
                keysToFetch.add(resolveKeyFromInput(token, k, f, fn));
            }

            List<Map<String, Object>> items = new ArrayList<>();
            List<Map<String, String>> errors = new ArrayList<>();
            for (String k : keysToFetch) {
                try {
                    S3GalleryService.DownloadedObject obj = galleryService.downloadObject(
                            token.getProfileId(), token.getBucket(), k
                    );
                    items.add(buildBase64PhotoResponse(obj));
                } catch (Exception ex) {
                    errors.add(Map.of(
                            "key", k,
                            "message", ex.getMessage() != null ? ex.getMessage() : "File tidak ditemukan"
                    ));
                }
            }

            Map<String, Object> resp = new LinkedHashMap<>();
            resp.put("success", errors.isEmpty());
            resp.put("count", items.size());
            resp.put("items", items);
            resp.put("errors", errors);
            if (items.size() == 1 && errors.isEmpty()) {
                resp.putAll(items.get(0));
            }
            return ResponseEntity.ok(resp);
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("success", false, "error", e.getMessage()));
        }
    }

    /**
     * List photos in a folder (optionally filtered by month YYYY-MM).
     */
    @GetMapping("/list")
    @SuppressWarnings("unchecked")
    public ResponseEntity<?> listPhotos(
            @RequestHeader(value = "Authorization", required = false) String authorization,
            @RequestHeader(value = "X-API-Key", required = false) String apiKey,
            @RequestParam(required = false, defaultValue = "") String folder,
            @RequestParam(required = false, defaultValue = "") String month,
            @RequestParam(required = false, defaultValue = "false") boolean includeBase64,
            @RequestParam(required = false, defaultValue = "50") int maxKeys
    ) {
        S3ApiToken token = authenticate(authorization, apiKey);
        if (token == null) return unauthorized();
        if (!token.isAllowGet()) return forbidden("get");

        try {
            String targetFolder = combineFolder(token.getBasePrefix(), folder);
            int limit = Math.min(Math.max(maxKeys, 1), includeBase64 ? 30 : 200);
            Map<String, Object> listed = galleryService.listGalleryObjects(
                    token.getProfileId(),
                    token.getBucket(),
                    targetFolder,
                    month,
                    true,
                    "",
                    limit
            );

            List<Map<String, Object>> rawItems = (List<Map<String, Object>>) listed.get("items");
            List<Map<String, Object>> outItems = new ArrayList<>();
            if (rawItems != null) {
                for (Map<String, Object> it : rawItems) {
                    String k = (String) it.get("key");
                    if (includeBase64) {
                        S3GalleryService.DownloadedObject obj = galleryService.downloadObject(
                                token.getProfileId(), token.getBucket(), k
                        );
                        outItems.add(buildBase64PhotoResponse(obj));
                    } else {
                        Map<String, Object> copy = new LinkedHashMap<>(it);
                        copy.remove("url");
                        outItems.add(copy);
                    }
                }
            }

            Map<String, Object> resp = new LinkedHashMap<>();
            resp.put("success", true);
            resp.put("bucket", token.getBucket());
            resp.put("folder", targetFolder);
            resp.put("count", outItems.size());
            resp.put("items", outItems);
            return ResponseEntity.ok(resp);
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("success", false, "error", e.getMessage()));
        }
    }

    /**
     * Delete single or multiple photos.
     * Body: { "key": "..." } or { "keys": ["..."] } or { "folder": "...", "fileName": "..." }
     */
    @PostMapping("/delete")
    @SuppressWarnings("unchecked")
    public ResponseEntity<?> deletePhotos(
            @RequestHeader(value = "Authorization", required = false) String authorization,
            @RequestHeader(value = "X-API-Key", required = false) String apiKey,
            @RequestBody Map<String, Object> body
    ) {
        S3ApiToken token = authenticate(authorization, apiKey);
        if (token == null) return unauthorized();
        if (!token.isAllowDelete()) return forbidden("delete");

        try {
            List<String> keysToDelete = new ArrayList<>();
            if (body.get("keys") instanceof List<?> list) {
                for (Object k : list) {
                    if (k != null && !k.toString().isBlank()) {
                        keysToDelete.add(resolveKeyFromInput(token, k.toString(), null, null));
                    }
                }
            } else if (body.get("files") instanceof List<?> files) {
                String defaultFolder = body.get("folder") != null ? body.get("folder").toString() : "";
                for (Object item : files) {
                    if (item instanceof Map<?, ?> m) {
                        String k = m.get("key") != null ? m.get("key").toString() : null;
                        String f = m.get("folder") != null ? m.get("folder").toString() : defaultFolder;
                        String fn = m.get("fileName") != null ? m.get("fileName").toString() : null;
                        keysToDelete.add(resolveKeyFromInput(token, k, f, fn));
                    }
                }
            } else {
                String k = body.get("key") != null ? body.get("key").toString() : null;
                String f = body.get("folder") != null ? body.get("folder").toString() : "";
                String fn = body.get("fileName") != null ? body.get("fileName").toString() : null;
                if ((k == null || k.isBlank()) && (fn == null || fn.isBlank())) {
                    return ResponseEntity.badRequest().body(Map.of(
                            "success", false,
                            "error", "Kirim 'key', 'fileName', 'keys', atau 'files'."
                    ));
                }
                keysToDelete.add(resolveKeyFromInput(token, k, f, fn));
            }

            Map<String, Object> result = galleryService.deleteObjects(
                    token.getProfileId(), token.getBucket(), keysToDelete
            );
            Map<String, Object> resp = new LinkedHashMap<>(result);
            resp.put("success", true);
            resp.put("deletedKeys", keysToDelete);
            return ResponseEntity.ok(resp);
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("success", false, "error", e.getMessage()));
        }
    }

    @DeleteMapping("/photo")
    public ResponseEntity<?> deleteSinglePhoto(
            @RequestHeader(value = "Authorization", required = false) String authorization,
            @RequestHeader(value = "X-API-Key", required = false) String apiKey,
            @RequestParam(required = false) String key,
            @RequestParam(required = false, defaultValue = "") String folder,
            @RequestParam(required = false) String fileName
    ) {
        Map<String, Object> body = new LinkedHashMap<>();
        if (key != null) body.put("key", key);
        if (folder != null) body.put("folder", folder);
        if (fileName != null) body.put("fileName", fileName);
        return deletePhotos(authorization, apiKey, body);
    }
}
