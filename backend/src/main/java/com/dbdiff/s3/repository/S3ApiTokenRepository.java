package com.dbdiff.s3.repository;

import com.dbdiff.s3.model.S3ApiToken;
import jakarta.annotation.PostConstruct;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;

import java.security.SecureRandom;
import java.sql.Timestamp;
import java.time.LocalDateTime;
import java.util.List;
import java.util.UUID;

@Repository
public class S3ApiTokenRepository {

    private static final Logger logger = LoggerFactory.getLogger(S3ApiTokenRepository.class);
    private static final SecureRandom RANDOM = new SecureRandom();

    @Autowired
    private JdbcTemplate jdbcTemplate;

    @PostConstruct
    public void init() {
        try {
            jdbcTemplate.execute("""
                CREATE TABLE IF NOT EXISTS s3_api_tokens (
                    id VARCHAR(64) PRIMARY KEY,
                    name VARCHAR(150) NOT NULL,
                    token VARCHAR(128) NOT NULL UNIQUE,
                    profile_id VARCHAR(64) NOT NULL,
                    bucket VARCHAR(255) NOT NULL,
                    base_prefix TEXT,
                    allow_get BOOLEAN NOT NULL DEFAULT TRUE,
                    allow_upload BOOLEAN NOT NULL DEFAULT TRUE,
                    allow_delete BOOLEAN NOT NULL DEFAULT TRUE,
                    is_active BOOLEAN NOT NULL DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """);
            logger.info("Successfully initialized table s3_api_tokens");
        } catch (Exception e) {
            logger.warn("Failed to initialize table s3_api_tokens: {}", e.getMessage());
        }
    }

    private final RowMapper<S3ApiToken> mapper = (rs, rowNum) -> {
        S3ApiToken t = new S3ApiToken();
        t.setId(rs.getString("id"));
        t.setName(rs.getString("name"));
        t.setToken(rs.getString("token"));
        t.setProfileId(rs.getString("profile_id"));
        t.setBucket(rs.getString("bucket"));
        t.setBasePrefix(rs.getString("base_prefix"));
        t.setAllowGet(rs.getBoolean("allow_get"));
        t.setAllowUpload(rs.getBoolean("allow_upload"));
        t.setAllowDelete(rs.getBoolean("allow_delete"));
        t.setActive(rs.getBoolean("is_active"));
        Timestamp ct = rs.getTimestamp("created_at");
        Timestamp ut = rs.getTimestamp("updated_at");
        t.setCreatedAt(ct != null ? ct.toLocalDateTime() : null);
        t.setUpdatedAt(ut != null ? ut.toLocalDateTime() : null);
        return t;
    };

    public static String generateTokenString() {
        byte[] bytes = new byte[24];
        RANDOM.nextBytes(bytes);
        StringBuilder sb = new StringBuilder("ds3_");
        for (byte b : bytes) {
            sb.append(String.format("%02x", b));
        }
        return sb.toString();
    }

    public List<S3ApiToken> findAll() {
        return jdbcTemplate.query("SELECT * FROM s3_api_tokens ORDER BY created_at DESC", mapper);
    }

    public S3ApiToken findById(String id) {
        List<S3ApiToken> list = jdbcTemplate.query("SELECT * FROM s3_api_tokens WHERE id = ?", mapper, id);
        return list.isEmpty() ? null : list.get(0);
    }

    public S3ApiToken findByToken(String token) {
        if (token == null || token.trim().isEmpty()) return null;
        List<S3ApiToken> list = jdbcTemplate.query("SELECT * FROM s3_api_tokens WHERE token = ?", mapper, token.trim());
        return list.isEmpty() ? null : list.get(0);
    }

    public S3ApiToken save(S3ApiToken t) {
        if (t.getId() == null || t.getId().trim().isEmpty()) {
            t.setId("s3t-" + UUID.randomUUID().toString().substring(0, 8));
        }
        if (t.getToken() == null || t.getToken().trim().isEmpty()) {
            t.setToken(generateTokenString());
        }
        LocalDateTime now = LocalDateTime.now();
        t.setCreatedAt(now);
        t.setUpdatedAt(now);

        jdbcTemplate.update(
                """
                INSERT INTO s3_api_tokens
                (id, name, token, profile_id, bucket, base_prefix, allow_get, allow_upload, allow_delete, is_active, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                t.getId(),
                t.getName(),
                t.getToken(),
                t.getProfileId(),
                t.getBucket(),
                t.getBasePrefix() != null ? t.getBasePrefix().trim() : "",
                t.isAllowGet(),
                t.isAllowUpload(),
                t.isAllowDelete(),
                t.isActive(),
                Timestamp.valueOf(now),
                Timestamp.valueOf(now)
        );
        return findById(t.getId());
    }

    public S3ApiToken update(String id, S3ApiToken updates, boolean regenerateToken) {
        S3ApiToken existing = findById(id);
        if (existing == null) return null;

        LocalDateTime now = LocalDateTime.now();
        String nextToken = regenerateToken ? generateTokenString() : existing.getToken();

        jdbcTemplate.update(
                """
                UPDATE s3_api_tokens
                SET name = ?, token = ?, profile_id = ?, bucket = ?, base_prefix = ?,
                    allow_get = ?, allow_upload = ?, allow_delete = ?, is_active = ?, updated_at = ?
                WHERE id = ?
                """,
                updates.getName() != null ? updates.getName() : existing.getName(),
                nextToken,
                updates.getProfileId() != null ? updates.getProfileId() : existing.getProfileId(),
                updates.getBucket() != null ? updates.getBucket() : existing.getBucket(),
                updates.getBasePrefix() != null ? updates.getBasePrefix().trim() : existing.getBasePrefix(),
                updates.isAllowGet(),
                updates.isAllowUpload(),
                updates.isAllowDelete(),
                updates.isActive(),
                Timestamp.valueOf(now),
                id
        );
        return findById(id);
    }

    public void delete(String id) {
        jdbcTemplate.update("DELETE FROM s3_api_tokens WHERE id = ?", id);
    }
}
