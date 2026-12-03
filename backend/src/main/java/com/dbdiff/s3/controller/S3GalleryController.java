package com.dbdiff.s3.controller;

import com.dbdiff.s3.model.S3ApiToken;
import com.dbdiff.s3.model.S3Profile;
import com.dbdiff.s3.repository.S3ApiTokenRepository;
import com.dbdiff.s3.repository.S3ProfileRepository;
import com.dbdiff.s3.service.S3GalleryService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ContentDisposition;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.servlet.mvc.method.annotation.StreamingResponseBody;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

@RestController
@CrossOrigin(origins = "*")
@RequestMapping("/api/s3")
public class S3GalleryController {

    @Autowired
    private S3ProfileRepository profileRepository;

    @Autowired
    private S3ApiTokenRepository tokenRepository;

    @Autowired
    private S3GalleryService galleryService;

    private S3Profile sanitize(S3Profile p) {
        if (p == null) return null;
        S3Profile copy = new S3Profile();
        copy.setId(p.getId());
        copy.setName(p.getName());
        copy.setAccessKey(p.getAccessKey());
        copy.setSecretKey("********");
        copy.setRegion(p.getRegion());
        copy.setEndpointUrl(p.getEndpointUrl());
        copy.setHasSecret(p.isHasSecret());
        copy.setCreatedAt(p.getCreatedAt());
        copy.setUpdatedAt(p.getUpdatedAt());
        return copy;
    }

    @GetMapping("/profiles")
    public List<S3Profile> listProfiles() {
        return profileRepository.findAll().stream().map(this::sanitize).toList();
    }

    @PostMapping("/profiles")
    public ResponseEntity<?> createProfile(@RequestBody S3Profile profile) {
        if (profile.getName() == null || profile.getName().trim().isEmpty()
                || profile.getAccessKey() == null || profile.getAccessKey().trim().isEmpty()
                || profile.getSecretKey() == null || profile.getSecretKey().trim().isEmpty()) {
            return ResponseEntity.badRequest().body(Map.of("error", "Nama profile, Access Key, dan Secret Key wajib diisi."));
        }
        return ResponseEntity.ok(sanitize(profileRepository.save(profile)));
    }

    @PutMapping("/profiles/{id}")
    public ResponseEntity<?> updateProfile(@PathVariable String id, @RequestBody S3Profile profile) {
        S3Profile updated = profileRepository.update(id, profile);
        if (updated == null) {
            return ResponseEntity.notFound().build();
        }
        return ResponseEntity.ok(sanitize(updated));
    }

    @DeleteMapping("/profiles/{id}")
    public ResponseEntity<?> deleteProfile(@PathVariable String id) {
        profileRepository.delete(id);
        return ResponseEntity.ok(Map.of("success", true));
    }

    @PostMapping("/profiles/test")
    public ResponseEntity<?> testProfile(@RequestBody S3Profile profile) {
        try {
            if ((profile.getSecretKey() == null || profile.getSecretKey().trim().isEmpty()
                    || "********".equals(profile.getSecretKey().trim()))
                    && profile.getId() != null && !profile.getId().isEmpty()) {
                S3Profile existing = profileRepository.findById(profile.getId());
                if (existing != null) {
                    profile.setSecretKey(existing.getSecretKey());
                    if (profile.getAccessKey() == null || profile.getAccessKey().trim().isEmpty()) {
                        profile.setAccessKey(existing.getAccessKey());
                    }
                }
            }
            List<Map<String, Object>> buckets = galleryService.testProfile(profile);
            return ResponseEntity.ok(Map.of("success", true, "bucketCount", buckets.size(), "buckets", buckets));
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("success", false, "error", e.getMessage()));
        }
    }

    @GetMapping("/buckets")
    public ResponseEntity<?> listBuckets(@RequestParam String profileId) {
        try {
            return ResponseEntity.ok(galleryService.listBuckets(profileId));
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        }
    }

    @GetMapping("/objects")
    public ResponseEntity<?> listObjects(
            @RequestParam String profileId,
            @RequestParam String bucket,
            @RequestParam(required = false, defaultValue = "") String prefix,
            @RequestParam(required = false, defaultValue = "") String month,
            @RequestParam(required = false, defaultValue = "") String date,
            @RequestParam(required = false, defaultValue = "false") boolean includeSubfolders,
            @RequestParam(required = false, defaultValue = "") String continuationToken,
            @RequestParam(required = false, defaultValue = "200") int maxKeys
    ) {
        try {
            return ResponseEntity.ok(galleryService.listGalleryObjects(
                    profileId, bucket, prefix, month, date, includeSubfolders, continuationToken, maxKeys
            ));
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        }
    }

    @PostMapping("/objects/delete")
    @SuppressWarnings("unchecked")
    public ResponseEntity<?> deleteObjects(@RequestBody Map<String, Object> body) {
        try {
            String profileId = body.get("profileId") != null ? body.get("profileId").toString() : "";
            String bucket = body.get("bucket") != null ? body.get("bucket").toString() : "";
            List<String> keys = body.get("keys") instanceof List ? (List<String>) body.get("keys") : List.of();
            return ResponseEntity.ok(galleryService.deleteObjects(profileId, bucket, keys));
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        }
    }

    @PostMapping(value = "/objects/upload", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public ResponseEntity<?> uploadObjects(
            @RequestParam String profileId,
            @RequestParam String bucket,
            @RequestParam(required = false, defaultValue = "") String prefix,
            @RequestParam(required = false, defaultValue = "false") boolean overwrite,
            @RequestPart("files") List<MultipartFile> files
    ) {
        try {
            if (files == null || files.isEmpty()) {
                return ResponseEntity.badRequest().body(Map.of("error", "Tidak ada file yang dipilih."));
            }
            List<Map<String, Object>> uploaded = new ArrayList<>();
            List<Map<String, String>> errors = new ArrayList<>();
            for (MultipartFile file : files) {
                String origName = file.getOriginalFilename();
                try {
                    Map<String, Object> item = galleryService.uploadBytes(
                            profileId,
                            bucket,
                            prefix,
                            origName,
                            file.getBytes(),
                            file.getContentType(),
                            overwrite
                    );
                    uploaded.add(item);
                } catch (Exception ex) {
                    errors.add(Map.of(
                            "fileName", origName != null ? origName : "unknown",
                            "message", ex.getMessage() != null ? ex.getMessage() : "Upload gagal"
                    ));
                }
            }
            return ResponseEntity.ok(Map.of(
                    "uploadedCount", uploaded.size(),
                    "uploaded", uploaded,
                    "errors", errors
            ));
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        }
    }

    @GetMapping("/objects/download")
    public ResponseEntity<?> downloadSingleObject(
            @RequestParam String profileId,
            @RequestParam String bucket,
            @RequestParam String key
    ) {
        try {
            S3GalleryService.DownloadedObject obj = galleryService.downloadObject(profileId, bucket, key);
            HttpHeaders headers = new HttpHeaders();
            headers.setContentDisposition(
                    ContentDisposition.attachment().filename(obj.fileName(), StandardCharsets.UTF_8).build()
            );
            headers.setContentType(MediaType.parseMediaType(obj.contentType()));
            headers.setContentLength(obj.bytes().length);
            return ResponseEntity.ok().headers(headers).body(obj.bytes());
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        }
    }

    @PostMapping("/objects/download-zip")
    @SuppressWarnings("unchecked")
    public ResponseEntity<StreamingResponseBody> downloadZip(@RequestBody Map<String, Object> body) {
        String profileId = body.get("profileId") != null ? body.get("profileId").toString() : "";
        String bucket = body.get("bucket") != null ? body.get("bucket").toString() : "";
        List<String> keys = body.get("keys") instanceof List ? (List<String>) body.get("keys") : List.of();

        StreamingResponseBody stream = outputStream -> {
            galleryService.streamZip(profileId, bucket, keys, outputStream);
        };

        HttpHeaders headers = new HttpHeaders();
        headers.setContentDisposition(
                ContentDisposition.attachment().filename("s3-gallery-photos.zip", StandardCharsets.UTF_8).build()
        );
        headers.setContentType(MediaType.parseMediaType("application/zip"));
        return ResponseEntity.ok().headers(headers).body(stream);
    }

    // ─── API Tokens CRUD ───────────────────────────────────────────────────────

    @GetMapping("/tokens")
    public List<S3ApiToken> listTokens() {
        return tokenRepository.findAll();
    }

    @PostMapping("/tokens")
    public ResponseEntity<?> createToken(@RequestBody S3ApiToken token) {
        if (token.getName() == null || token.getName().trim().isEmpty()
                || token.getProfileId() == null || token.getProfileId().trim().isEmpty()
                || token.getBucket() == null || token.getBucket().trim().isEmpty()) {
            return ResponseEntity.badRequest().body(Map.of("error", "Nama token, Profile S3, dan Bucket wajib diisi."));
        }
        return ResponseEntity.ok(tokenRepository.save(token));
    }

    @PutMapping("/tokens/{id}")
    public ResponseEntity<?> updateToken(
            @PathVariable String id,
            @RequestParam(required = false, defaultValue = "false") boolean regenerate,
            @RequestBody S3ApiToken token
    ) {
        S3ApiToken updated = tokenRepository.update(id, token, regenerate);
        if (updated == null) {
            return ResponseEntity.notFound().build();
        }
        return ResponseEntity.ok(updated);
    }

    @DeleteMapping("/tokens/{id}")
    public ResponseEntity<?> deleteToken(@PathVariable String id) {
        tokenRepository.delete(id);
        return ResponseEntity.ok(Map.of("success", true));
    }
}
