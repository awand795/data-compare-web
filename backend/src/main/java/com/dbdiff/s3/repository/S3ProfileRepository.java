package com.dbdiff.s3.repository;

import com.dbdiff.s3.model.S3Profile;
import jakarta.annotation.PostConstruct;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;

import java.sql.Timestamp;
import java.time.LocalDateTime;
import java.util.List;
import java.util.UUID;

@Repository
public class S3ProfileRepository {

    private static final Logger logger = LoggerFactory.getLogger(S3ProfileRepository.class);

    @Autowired
    private JdbcTemplate jdbcTemplate;

    @PostConstruct
    public void init() {
        try {
            jdbcTemplate.execute("""
                CREATE TABLE IF NOT EXISTS s3_profiles (
                    id VARCHAR(64) PRIMARY KEY,
                    name VARCHAR(150) NOT NULL,
                    access_key VARCHAR(255) NOT NULL,
                    secret_key TEXT NOT NULL,
                    region VARCHAR(64) NOT NULL DEFAULT 'ap-southeast-1',
                    endpoint_url TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """);
            logger.info("Successfully initialized table s3_profiles");
        } catch (Exception e) {
            logger.warn("Failed to initialize table s3_profiles: {}", e.getMessage());
        }
    }

    private final RowMapper<S3Profile> mapper = (rs, rowNum) -> {
        S3Profile p = new S3Profile();
        p.setId(rs.getString("id"));
        p.setName(rs.getString("name"));
        p.setAccessKey(rs.getString("access_key"));
        p.setSecretKey(rs.getString("secret_key"));
        p.setRegion(rs.getString("region"));
        p.setEndpointUrl(rs.getString("endpoint_url"));
        p.setHasSecret(p.getSecretKey() != null && !p.getSecretKey().isEmpty());
        Timestamp ct = rs.getTimestamp("created_at");
        Timestamp ut = rs.getTimestamp("updated_at");
        p.setCreatedAt(ct != null ? ct.toLocalDateTime() : null);
        p.setUpdatedAt(ut != null ? ut.toLocalDateTime() : null);
        return p;
    };

    public List<S3Profile> findAll() {
        return jdbcTemplate.query("SELECT * FROM s3_profiles ORDER BY created_at DESC", mapper);
    }

    public S3Profile findById(String id) {
        List<S3Profile> list = jdbcTemplate.query("SELECT * FROM s3_profiles WHERE id = ?", mapper, id);
        return list.isEmpty() ? null : list.get(0);
    }

    public S3Profile save(S3Profile profile) {
        if (profile.getId() == null || profile.getId().trim().isEmpty()) {
            profile.setId("s3p-" + UUID.randomUUID().toString().substring(0, 8));
        }
        String region = (profile.getRegion() == null || profile.getRegion().trim().isEmpty())
                ? "ap-southeast-1"
                : profile.getRegion().trim();
        String endpoint = profile.getEndpointUrl() != null ? profile.getEndpointUrl().trim() : "";
        LocalDateTime now = LocalDateTime.now();

        jdbcTemplate.update("""
            INSERT INTO s3_profiles (id, name, access_key, secret_key, region, endpoint_url, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, profile.getId(), profile.getName().trim(), profile.getAccessKey().trim(),
                profile.getSecretKey().trim(), region, endpoint, Timestamp.valueOf(now), Timestamp.valueOf(now));

        return findById(profile.getId());
    }

    public S3Profile update(String id, S3Profile incoming) {
        S3Profile existing = findById(id);
        if (existing == null) {
            return null;
        }
        String name = (incoming.getName() != null && !incoming.getName().trim().isEmpty())
                ? incoming.getName().trim() : existing.getName();
        String accessKey = (incoming.getAccessKey() != null && !incoming.getAccessKey().trim().isEmpty())
                ? incoming.getAccessKey().trim() : existing.getAccessKey();
        String secretKey = (incoming.getSecretKey() != null && !incoming.getSecretKey().trim().isEmpty()
                && !"********".equals(incoming.getSecretKey().trim()))
                ? incoming.getSecretKey().trim() : existing.getSecretKey();
        String region = (incoming.getRegion() != null && !incoming.getRegion().trim().isEmpty())
                ? incoming.getRegion().trim() : existing.getRegion();
        String endpoint = incoming.getEndpointUrl() != null ? incoming.getEndpointUrl().trim() : existing.getEndpointUrl();

        jdbcTemplate.update("""
            UPDATE s3_profiles
            SET name = ?, access_key = ?, secret_key = ?, region = ?, endpoint_url = ?, updated_at = ?
            WHERE id = ?
        """, name, accessKey, secretKey, region, endpoint, Timestamp.valueOf(LocalDateTime.now()), id);

        return findById(id);
    }

    public void delete(String id) {
        jdbcTemplate.update("DELETE FROM s3_profiles WHERE id = ?", id);
    }
}
