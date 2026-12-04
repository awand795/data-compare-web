package com.dbdiff.repository;

import com.dbdiff.model.ApiEndpoint;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.stereotype.Repository;

import jakarta.annotation.PostConstruct;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.List;
import java.util.Optional;

@Repository
public class ApiEndpointRepository {

    @Autowired
    private JdbcTemplate jdbcTemplate;

    @PostConstruct
    public void initTable() {
        try {
            String[] alterSqls = {
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS allow_raw_sql BOOLEAN DEFAULT FALSE",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS ip_allowlist TEXT",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS group_name VARCHAR(100) DEFAULT 'General'",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS cron_enabled BOOLEAN DEFAULT FALSE",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS cron_expression VARCHAR(255)",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS target_endpoint_id VARCHAR(255)",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS target_url TEXT",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS target_method VARCHAR(50) DEFAULT 'POST'",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS target_headers TEXT",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS notification_channel_id TEXT",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS notify_on_success BOOLEAN DEFAULT FALSE",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS notify_on_failure BOOLEAN DEFAULT TRUE",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS last_push_at TIMESTAMP",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS last_push_status VARCHAR(50)",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS last_push_message TEXT",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS success_message TEXT",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS validation_rules TEXT",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS required_app_id VARCHAR(100)",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS auth_action VARCHAR(50) DEFAULT 'NONE'",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS password_param VARCHAR(50) DEFAULT 'password'",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS password_hash_column VARCHAR(50) DEFAULT 'password_hash'",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS token_ttl_minutes INT DEFAULT 15",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS refresh_token_ttl_days INT DEFAULT 30",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS security_mode VARCHAR(50) DEFAULT 'JWT_AUTH'",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS allowed_roles TEXT",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS enable_file_upload BOOLEAN DEFAULT FALSE",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS file_param_name VARCHAR(100) DEFAULT 'foto'",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS allowed_extensions VARCHAR(255) DEFAULT 'jpg,jpeg,png,webp'",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS max_file_size_mb INT DEFAULT 10",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS auto_compress_image BOOLEAN DEFAULT TRUE",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS image_quality_percent INT DEFAULT 80",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS image_max_width INT DEFAULT 1920",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS image_max_height INT DEFAULT 1920",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS enable_email_verification BOOLEAN DEFAULT FALSE",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS email_param VARCHAR(50) DEFAULT 'email'",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS verification_token_column VARCHAR(100)",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS verification_status_column VARCHAR(100)",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS verification_user_table VARCHAR(100)",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS verification_mail_from TEXT",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS verification_email_subject TEXT",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS verification_email_template TEXT",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS verification_success_url TEXT",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS verification_endpoint_path VARCHAR(255)",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS endpoint_type VARCHAR(30) DEFAULT 'DATABASE'",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS gateway_config TEXT",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS file_storage_target VARCHAR(30) DEFAULT 'DATABASE'",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS s3_token_id VARCHAR(100)",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS s3_folder TEXT",
                "ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS s3_file_name_template TEXT"
            };
            for (String sql : alterSqls) {
                try {
                    jdbcTemplate.execute(sql);
                } catch (Exception ignored) {}
            }
        } catch (Exception ignored) {}
    }

    private final RowMapper<ApiEndpoint> rowMapper = new RowMapper<ApiEndpoint>() {
        @Override
        public ApiEndpoint mapRow(ResultSet rs, int rowNum) throws SQLException {
            ApiEndpoint api = new ApiEndpoint();
            api.setId(rs.getString("id"));
            api.setName(rs.getString("name"));
            api.setMethod(rs.getString("method"));
            api.setEndpointPath(rs.getString("endpoint_path"));
            api.setConnectionId(rs.getString("connection_id"));
            api.setSqlQuery(rs.getString("sql_query"));
            api.setParameters(rs.getString("parameters"));
            api.setEnablePagination(rs.getBoolean("enable_pagination"));
            api.setPublic(rs.getBoolean("is_public"));
            try {
                api.setAllowRawSql(rs.getBoolean("allow_raw_sql"));
            } catch (SQLException ignored) {}
            try {
                api.setIpAllowlist(rs.getString("ip_allowlist"));
            } catch (SQLException ignored) {}
            try {
                String grp = rs.getString("group_name");
                api.setGroupName(grp != null && !grp.trim().isEmpty() ? grp : "General");
            } catch (SQLException ignored) {}
            api.setAuthToken(rs.getString("auth_token"));
            try {
                api.setRequiredAppId(rs.getString("required_app_id"));
            } catch (SQLException ignored) {}

            try {
                api.setCronEnabled(rs.getBoolean("cron_enabled"));
            } catch (SQLException ignored) {}
            try {
                api.setCronExpression(rs.getString("cron_expression"));
            } catch (SQLException ignored) {}
            try {
                api.setTargetEndpointId(rs.getString("target_endpoint_id"));
            } catch (SQLException ignored) {}
            try {
                api.setTargetUrl(rs.getString("target_url"));
            } catch (SQLException ignored) {}
            try {
                api.setTargetMethod(rs.getString("target_method"));
            } catch (SQLException ignored) {}
            try {
                api.setTargetHeaders(rs.getString("target_headers"));
            } catch (SQLException ignored) {}
            try {
                api.setNotificationChannelId(rs.getString("notification_channel_id"));
            } catch (SQLException ignored) {}
            try {
                api.setNotifyOnSuccess(rs.getBoolean("notify_on_success"));
            } catch (SQLException ignored) {}
            try {
                api.setNotifyOnFailure(rs.getBoolean("notify_on_failure"));
            } catch (SQLException ignored) {}
            try {
                if (rs.getTimestamp("last_push_at") != null) {
                    api.setLastPushAt(rs.getTimestamp("last_push_at").toLocalDateTime());
                }
            } catch (SQLException ignored) {}
            try {
                api.setLastPushStatus(rs.getString("last_push_status"));
            } catch (SQLException ignored) {}
            try {
                api.setLastPushMessage(rs.getString("last_push_message"));
            } catch (SQLException ignored) {}
            try {
                api.setSuccessMessage(rs.getString("success_message"));
            } catch (SQLException ignored) {}
            try {
                api.setValidationRules(rs.getString("validation_rules"));
            } catch (SQLException ignored) {}
            try {
                String act = rs.getString("auth_action");
                api.setAuthAction(act != null ? act : "NONE");
            } catch (SQLException ignored) {}
            try {
                api.setPasswordParam(rs.getString("password_param"));
            } catch (SQLException ignored) {}
            try {
                api.setPasswordHashColumn(rs.getString("password_hash_column"));
            } catch (SQLException ignored) {}
            try {
                int ttl = rs.getInt("token_ttl_minutes");
                if (!rs.wasNull()) api.setTokenTtlMinutes(ttl);
            } catch (SQLException ignored) {}
            try {
                int rttl = rs.getInt("refresh_token_ttl_days");
                if (!rs.wasNull()) api.setRefreshTokenTtlDays(rttl);
            } catch (SQLException ignored) {}
            try {
                String sm = rs.getString("security_mode");
                if (sm != null && !sm.trim().isEmpty()) api.setSecurityMode(sm);
            } catch (SQLException ignored) {}
            try {
                api.setAllowedRoles(rs.getString("allowed_roles"));
            } catch (SQLException ignored) {}
            try {
                api.setEnableFileUpload(rs.getBoolean("enable_file_upload"));
            } catch (SQLException ignored) {}
            try {
                api.setFileParamName(rs.getString("file_param_name"));
            } catch (SQLException ignored) {}
            try {
                api.setAllowedExtensions(rs.getString("allowed_extensions"));
            } catch (SQLException ignored) {}
            try {
                int maxMb = rs.getInt("max_file_size_mb");
                if (!rs.wasNull()) api.setMaxFileSizeMb(maxMb);
            } catch (SQLException ignored) {}
            try {
                api.setAutoCompressImage(rs.getBoolean("auto_compress_image"));
            } catch (SQLException ignored) {}
            try {
                int q = rs.getInt("image_quality_percent");
                if (!rs.wasNull()) api.setImageQualityPercent(q);
            } catch (SQLException ignored) {}
            try {
                int mw = rs.getInt("image_max_width");
                if (!rs.wasNull()) api.setImageMaxWidth(mw);
            } catch (SQLException ignored) {}
            try {
                int mh = rs.getInt("image_max_height");
                if (!rs.wasNull()) api.setImageMaxHeight(mh);
            } catch (SQLException ignored) {}
            try {
                String fst = rs.getString("file_storage_target");
                if (fst != null && !fst.trim().isEmpty()) api.setFileStorageTarget(fst);
            } catch (SQLException ignored) {}
            try {
                api.setS3TokenId(rs.getString("s3_token_id"));
            } catch (SQLException ignored) {}
            try {
                api.setS3Folder(rs.getString("s3_folder"));
            } catch (SQLException ignored) {}
            try {
                api.setS3FileNameTemplate(rs.getString("s3_file_name_template"));
            } catch (SQLException ignored) {}

            try {
                api.setEnableEmailVerification(rs.getBoolean("enable_email_verification"));
            } catch (SQLException ignored) {}
            try {
                api.setEmailParam(rs.getString("email_param"));
            } catch (SQLException ignored) {}
            try {
                api.setVerificationTokenColumn(rs.getString("verification_token_column"));
            } catch (SQLException ignored) {}
            try {
                api.setVerificationStatusColumn(rs.getString("verification_status_column"));
            } catch (SQLException ignored) {}
            try {
                api.setVerificationUserTable(rs.getString("verification_user_table"));
            } catch (SQLException ignored) {}
            try {
                api.setVerificationMailFrom(rs.getString("verification_mail_from"));
            } catch (SQLException ignored) {}
            try {
                api.setVerificationEmailSubject(rs.getString("verification_email_subject"));
            } catch (SQLException ignored) {}
            try {
                api.setVerificationEmailTemplate(rs.getString("verification_email_template"));
            } catch (SQLException ignored) {}
            try {
                api.setVerificationSuccessUrl(rs.getString("verification_success_url"));
            } catch (SQLException ignored) {}
            try {
                api.setVerificationEndpointPath(rs.getString("verification_endpoint_path"));
            } catch (SQLException ignored) {}
            try {
                String epType = rs.getString("endpoint_type");
                api.setEndpointType(epType != null && !epType.trim().isEmpty() ? epType : "DATABASE");
            } catch (SQLException ignored) {}
            try {
                api.setGatewayConfig(rs.getString("gateway_config"));
            } catch (SQLException ignored) {}
            
            if (rs.getTimestamp("created_at") != null) {
                api.setCreatedAt(rs.getTimestamp("created_at").toLocalDateTime());
            }
            if (rs.getTimestamp("updated_at") != null) {
                api.setUpdatedAt(rs.getTimestamp("updated_at").toLocalDateTime());
            }
            return api;
        }
    };

    public List<ApiEndpoint> findAll() {
        return jdbcTemplate.query("SELECT * FROM api_endpoints ORDER BY created_at DESC", rowMapper);
    }

    public Optional<ApiEndpoint> findById(String id) {
        List<ApiEndpoint> results = jdbcTemplate.query("SELECT * FROM api_endpoints WHERE id = ?", rowMapper, id);
        return results.isEmpty() ? Optional.empty() : Optional.of(results.get(0));
    }

    public Optional<ApiEndpoint> findByPathAndMethod(String path, String method) {
        List<ApiEndpoint> results = jdbcTemplate.query(
                "SELECT * FROM api_endpoints WHERE endpoint_path = ? AND method = ?", 
                rowMapper, path, method);
        return results.isEmpty() ? Optional.empty() : Optional.of(results.get(0));
    }

    public int insert(ApiEndpoint api) {
        String groupName = (api.getGroupName() != null && !api.getGroupName().trim().isEmpty()) ? api.getGroupName().trim() : "General";
        try {
            return jdbcTemplate.update(
                "INSERT INTO api_endpoints (id, name, method, endpoint_path, connection_id, sql_query, parameters, enable_pagination, is_public, allow_raw_sql, ip_allowlist, group_name, auth_token, required_app_id, cron_enabled, cron_expression, target_endpoint_id, target_url, target_method, target_headers, notification_channel_id, notify_on_success, notify_on_failure, success_message, validation_rules, auth_action, password_param, password_hash_column, token_ttl_minutes, refresh_token_ttl_days, security_mode, allowed_roles, enable_file_upload, file_param_name, allowed_extensions, max_file_size_mb, auto_compress_image, image_quality_percent, image_max_width, image_max_height, enable_email_verification, email_param, verification_token_column, verification_status_column, verification_user_table, verification_mail_from, verification_email_subject, verification_email_template, verification_success_url, verification_endpoint_path, endpoint_type, gateway_config, file_storage_target, s3_token_id, s3_folder, s3_file_name_template, created_at, updated_at) " +
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)",
                api.getId(), api.getName(), api.getMethod(), api.getEndpointPath(),
                api.getConnectionId(), api.getSqlQuery(), api.getParameters(),
                api.isEnablePagination(), api.isPublic(), api.isAllowRawSql(), api.getIpAllowlist(), groupName, api.getAuthToken(), api.getRequiredAppId(),
                api.isCronEnabled(), api.getCronExpression(), api.getTargetEndpointId(), api.getTargetUrl(),
                api.getTargetMethod(), api.getTargetHeaders(), api.getNotificationChannelId(),
                api.isNotifyOnSuccess(), api.isNotifyOnFailure(), api.getSuccessMessage(), api.getValidationRules(),
                api.getAuthAction(), api.getPasswordParam(), api.getPasswordHashColumn(), api.getTokenTtlMinutes(), api.getRefreshTokenTtlDays(),
                api.getSecurityMode(), api.getAllowedRoles(),
                api.isEnableFileUpload(), api.getFileParamName(), api.getAllowedExtensions(), api.getMaxFileSizeMb(),
                api.isAutoCompressImage(), api.getImageQualityPercent(), api.getImageMaxWidth(), api.getImageMaxHeight(),
                api.isEnableEmailVerification(), api.getEmailParam(), api.getVerificationTokenColumn(), api.getVerificationStatusColumn(),
                api.getVerificationUserTable(), api.getVerificationMailFrom(), api.getVerificationEmailSubject(),
                api.getVerificationEmailTemplate(), api.getVerificationSuccessUrl(), api.getVerificationEndpointPath(),
                api.getEndpointType(), api.getGatewayConfig(),
                api.getFileStorageTarget(), api.getS3TokenId(), api.getS3Folder(), api.getS3FileNameTemplate()
            );
        } catch (Exception e0) {
            try {
                return jdbcTemplate.update(
                    "INSERT INTO api_endpoints (id, name, method, endpoint_path, connection_id, sql_query, parameters, enable_pagination, is_public, allow_raw_sql, ip_allowlist, group_name, auth_token, required_app_id, cron_enabled, cron_expression, target_endpoint_id, target_url, target_method, target_headers, notification_channel_id, notify_on_success, notify_on_failure, success_message, validation_rules, auth_action, password_param, password_hash_column, token_ttl_minutes, refresh_token_ttl_days, security_mode, allowed_roles, created_at, updated_at) " +
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)",
                    api.getId(), api.getName(), api.getMethod(), api.getEndpointPath(),
                    api.getConnectionId(), api.getSqlQuery(), api.getParameters(),
                    api.isEnablePagination(), api.isPublic(), api.isAllowRawSql(), api.getIpAllowlist(), groupName, api.getAuthToken(), api.getRequiredAppId(),
                    api.isCronEnabled(), api.getCronExpression(), api.getTargetEndpointId(), api.getTargetUrl(),
                    api.getTargetMethod(), api.getTargetHeaders(), api.getNotificationChannelId(),
                    api.isNotifyOnSuccess(), api.isNotifyOnFailure(), api.getSuccessMessage(), api.getValidationRules(),
                    api.getAuthAction(), api.getPasswordParam(), api.getPasswordHashColumn(), api.getTokenTtlMinutes(), api.getRefreshTokenTtlDays(),
                    api.getSecurityMode(), api.getAllowedRoles()
                );
            } catch (Exception e1) {
                return jdbcTemplate.update(
                    "INSERT INTO api_endpoints (id, name, method, endpoint_path, connection_id, sql_query, parameters, enable_pagination, is_public, allow_raw_sql, ip_allowlist, group_name, auth_token, created_at, updated_at) " +
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)",
                    api.getId(), api.getName(), api.getMethod(), api.getEndpointPath(),
                    api.getConnectionId(), api.getSqlQuery(), api.getParameters(),
                    api.isEnablePagination(), api.isPublic(), api.isAllowRawSql(), api.getIpAllowlist(), groupName, api.getAuthToken()
                );
            }
        }
    }

    public int update(ApiEndpoint api) {
        String groupName = (api.getGroupName() != null && !api.getGroupName().trim().isEmpty()) ? api.getGroupName().trim() : "General";
        try {
            return jdbcTemplate.update(
                "UPDATE api_endpoints SET name = ?, method = ?, endpoint_path = ?, connection_id = ?, " +
                "sql_query = ?, parameters = ?, enable_pagination = ?, is_public = ?, allow_raw_sql = ?, ip_allowlist = ?, group_name = ?, auth_token = ?, required_app_id = ?, " +
                "cron_enabled = ?, cron_expression = ?, target_endpoint_id = ?, target_url = ?, target_method = ?, target_headers = ?, notification_channel_id = ?, " +
                "notify_on_success = ?, notify_on_failure = ?, success_message = ?, validation_rules = ?, auth_action = ?, password_param = ?, password_hash_column = ?, token_ttl_minutes = ?, refresh_token_ttl_days = ?, security_mode = ?, allowed_roles = ?, " +
                "enable_file_upload = ?, file_param_name = ?, allowed_extensions = ?, max_file_size_mb = ?, auto_compress_image = ?, image_quality_percent = ?, image_max_width = ?, image_max_height = ?, " +
                "enable_email_verification = ?, email_param = ?, verification_token_column = ?, verification_status_column = ?, verification_user_table = ?, verification_mail_from = ?, verification_email_subject = ?, verification_email_template = ?, verification_success_url = ?, verification_endpoint_path = ?, endpoint_type = ?, gateway_config = ?, file_storage_target = ?, s3_token_id = ?, s3_folder = ?, s3_file_name_template = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                api.getName(), api.getMethod(), api.getEndpointPath(), api.getConnectionId(),
                api.getSqlQuery(), api.getParameters(), api.isEnablePagination(), api.isPublic(), api.isAllowRawSql(), api.getIpAllowlist(), groupName, api.getAuthToken(), api.getRequiredAppId(),
                api.isCronEnabled(), api.getCronExpression(), api.getTargetEndpointId(), api.getTargetUrl(), api.getTargetMethod(), api.getTargetHeaders(), api.getNotificationChannelId(),
                api.isNotifyOnSuccess(), api.isNotifyOnFailure(), api.getSuccessMessage(), api.getValidationRules(),
                api.getAuthAction(), api.getPasswordParam(), api.getPasswordHashColumn(), api.getTokenTtlMinutes(), api.getRefreshTokenTtlDays(),
                api.getSecurityMode(), api.getAllowedRoles(),
                api.isEnableFileUpload(), api.getFileParamName(), api.getAllowedExtensions(), api.getMaxFileSizeMb(),
                api.isAutoCompressImage(), api.getImageQualityPercent(), api.getImageMaxWidth(), api.getImageMaxHeight(),
                api.isEnableEmailVerification(), api.getEmailParam(), api.getVerificationTokenColumn(), api.getVerificationStatusColumn(),
                api.getVerificationUserTable(), api.getVerificationMailFrom(), api.getVerificationEmailSubject(),
                api.getVerificationEmailTemplate(), api.getVerificationSuccessUrl(), api.getVerificationEndpointPath(),
                api.getEndpointType(), api.getGatewayConfig(),
                api.getFileStorageTarget(), api.getS3TokenId(), api.getS3Folder(), api.getS3FileNameTemplate(),
                api.getId()
            );
        } catch (Exception e0) {
            try {
                return jdbcTemplate.update(
                    "UPDATE api_endpoints SET name = ?, method = ?, endpoint_path = ?, connection_id = ?, " +
                    "sql_query = ?, parameters = ?, enable_pagination = ?, is_public = ?, allow_raw_sql = ?, ip_allowlist = ?, group_name = ?, auth_token = ?, required_app_id = ?, " +
                    "cron_enabled = ?, cron_expression = ?, target_endpoint_id = ?, target_url = ?, target_method = ?, target_headers = ?, notification_channel_id = ?, " +
                    "notify_on_success = ?, notify_on_failure = ?, success_message = ?, validation_rules = ?, auth_action = ?, password_param = ?, password_hash_column = ?, token_ttl_minutes = ?, refresh_token_ttl_days = ?, security_mode = ?, allowed_roles = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                    api.getName(), api.getMethod(), api.getEndpointPath(), api.getConnectionId(),
                    api.getSqlQuery(), api.getParameters(), api.isEnablePagination(), api.isPublic(), api.isAllowRawSql(), api.getIpAllowlist(), groupName, api.getAuthToken(), api.getRequiredAppId(),
                    api.isCronEnabled(), api.getCronExpression(), api.getTargetEndpointId(), api.getTargetUrl(), api.getTargetMethod(), api.getTargetHeaders(), api.getNotificationChannelId(),
                    api.isNotifyOnSuccess(), api.isNotifyOnFailure(), api.getSuccessMessage(), api.getValidationRules(),
                    api.getAuthAction(), api.getPasswordParam(), api.getPasswordHashColumn(), api.getTokenTtlMinutes(), api.getRefreshTokenTtlDays(),
                    api.getSecurityMode(), api.getAllowedRoles(), api.getId()
                );
            } catch (Exception e1) {
                return jdbcTemplate.update(
                    "UPDATE api_endpoints SET name = ?, method = ?, endpoint_path = ?, connection_id = ?, sql_query = ?, parameters = ?, enable_pagination = ?, is_public = ?, allow_raw_sql = ?, ip_allowlist = ?, group_name = ?, auth_token = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                    api.getName(), api.getMethod(), api.getEndpointPath(),
                    api.getConnectionId(), api.getSqlQuery(), api.getParameters(),
                    api.isEnablePagination(), api.isPublic(), api.isAllowRawSql(), api.getIpAllowlist(), groupName, api.getAuthToken(), api.getId()
                );
            }
        }
    }

    public int updateIpAllowlist(String id, String ipAllowlist) {
        try {
            return jdbcTemplate.update(
                "UPDATE api_endpoints SET ip_allowlist = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                ipAllowlist, id
            );
        } catch (Exception e) {
            try {
                jdbcTemplate.execute("ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS ip_allowlist TEXT");
                return jdbcTemplate.update(
                    "UPDATE api_endpoints SET ip_allowlist = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                    ipAllowlist, id
                );
            } catch (Exception ex) {
                throw new RuntimeException("Failed to update IP allowlist: " + ex.getMessage(), ex);
            }
        }
    }

    public int updateGroupName(String id, String groupName) {
        String finalGroup = (groupName != null && !groupName.trim().isEmpty()) ? groupName.trim() : "General";
        try {
            return jdbcTemplate.update(
                "UPDATE api_endpoints SET group_name = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                finalGroup, id
            );
        } catch (Exception e) {
            try {
                jdbcTemplate.execute("ALTER TABLE api_endpoints ADD COLUMN IF NOT EXISTS group_name VARCHAR(100) DEFAULT 'General'");
                return jdbcTemplate.update(
                    "UPDATE api_endpoints SET group_name = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                    finalGroup, id
                );
            } catch (Exception ex) {
                throw new RuntimeException("Failed to update group name: " + ex.getMessage(), ex);
            }
        }
    }

    public int renameGroup(String oldName, String newName) {
        String from = (oldName != null && !oldName.trim().isEmpty()) ? oldName.trim() : "General";
        String to = (newName != null && !newName.trim().isEmpty()) ? newName.trim() : "General";
        return jdbcTemplate.update("UPDATE api_endpoints SET group_name = ?, updated_at = CURRENT_TIMESTAMP WHERE group_name = ?", to, from);
    }

    public int deleteGroup(String groupName) {
        String target = (groupName != null && !groupName.trim().isEmpty()) ? groupName.trim() : "General";
        return jdbcTemplate.update("UPDATE api_endpoints SET group_name = 'General', updated_at = CURRENT_TIMESTAMP WHERE group_name = ?", target);
    }

    public int updatePushResult(String id, String status, String message) {
        return jdbcTemplate.update(
            "UPDATE api_endpoints SET last_push_at = CURRENT_TIMESTAMP, last_push_status = ?, last_push_message = ? WHERE id = ?",
            status, message, id
        );
    }

    public int delete(String id) {
        return jdbcTemplate.update("DELETE FROM api_endpoints WHERE id = ?", id);
    }

    public int deleteById(String id) {
        return delete(id);
    }
}
