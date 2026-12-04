package com.dbdiff.controller;

import com.dbdiff.model.ApiEndpoint;
import com.dbdiff.repository.ApiEndpointRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Set;
import java.util.Optional;
import java.util.UUID;
import java.util.Map;
import java.util.HashMap;

import com.dbdiff.model.ApiShareToken;
import com.dbdiff.repository.ApiShareTokenRepository;

import com.dbdiff.model.ConnectionDetails;
import com.dbdiff.repository.ConnectionRepository;
import com.dbdiff.service.ConnectionManagerService;
import com.dbdiff.service.ApiParameterValidator;
import com.dbdiff.service.JwtService;

@RestController
@RequestMapping("/api/api-builder")
public class ApiEndpointController {

    @Autowired
    private ApiParameterValidator apiParameterValidator;

    @Autowired
    private ApiEndpointRepository apiEndpointRepository;
    
    @Autowired
    private ApiShareTokenRepository apiShareTokenRepository;
    
    @Autowired
    private ConnectionRepository connectionRepository;

    @Autowired
    private ConnectionManagerService connectionManagerService;

    @Autowired
    private com.dbdiff.service.ApiCronPushService apiCronPushService;

    @Autowired
    private com.dbdiff.service.ApiGatewayService apiGatewayService;

    @Autowired(required = false)
    private com.dbdiff.service.ApiFileUploadService apiFileUploadService;

    @Autowired(required = false)
    private org.springframework.security.crypto.password.PasswordEncoder passwordEncoder;

    @Autowired(required = false)
    private com.dbdiff.service.JwtService jwtService;

    public static class TestRequest {
        public ApiEndpoint api;
        public Map<String, Object> params;
    }

    @PostMapping("/test-query")
    public void testQuery(@RequestBody TestRequest request, jakarta.servlet.http.HttpServletResponse response) throws Exception {
        ApiEndpoint endpoint = request.api;
        Map<String, Object> params = request.params;
        if (params == null) params = new HashMap<>();

        ApiParameterValidator.ValidationResult result = apiParameterValidator.validate(endpoint.getParameters(), params);
        if (!result.isValid()) {
            sendJsonError(response, 400, Map.of("errors", result.getErrors()));
            return;
        }
        params = result.getParams();

        // ── Direct Database File / Photo Upload Processing for Test Console ──────
        if (endpoint.isEnableFileUpload()) {
            String fileParam = endpoint.getFileParamName() != null && !endpoint.getFileParamName().trim().isEmpty()
                    ? endpoint.getFileParamName().trim() : "file";
            
            for (String fKey : new String[]{fileParam, "file", "foto", "image"}) {
                Object rawFileObj = params.get(fKey);
                if (rawFileObj instanceof String str && !str.trim().isEmpty()) {
                    try {
                        String base64Data = str;
                        String detectedMime = "image/jpeg";
                        if (str.startsWith("data:")) {
                            int commaIdx = str.indexOf(",");
                            if (commaIdx != -1) {
                                String header = str.substring(5, commaIdx);
                                if (header.contains(";")) {
                                    detectedMime = header.split(";")[0];
                                }
                                base64Data = str.substring(commaIdx + 1);
                            }
                        }
                        byte[] fileBytes = java.util.Base64.getDecoder().decode(base64Data.trim());
                        int originalSize = fileBytes.length;

                        // Auto compression if enabled
                        if (endpoint.isAutoCompressImage() && (detectedMime.startsWith("image/") || isLikelyImage(fileBytes))) {
                            try {
                                java.io.ByteArrayOutputStream baos = new java.io.ByteArrayOutputStream();
                                int maxWidth = endpoint.getImageMaxWidth() != null ? endpoint.getImageMaxWidth() : 1920;
                                int maxHeight = endpoint.getImageMaxHeight() != null ? endpoint.getImageMaxHeight() : 1920;
                                int qualityPct = endpoint.getImageQualityPercent() != null ? endpoint.getImageQualityPercent() : 80;
                                double quality = Math.min(1.0, Math.max(0.05, (double) qualityPct / 100.0));

                                net.coobird.thumbnailator.Thumbnails.of(new java.io.ByteArrayInputStream(fileBytes))
                                        .size(maxWidth, maxHeight)
                                        .outputQuality(quality)
                                        .toOutputStream(baos);

                                byte[] comp = baos.toByteArray();
                                if (comp.length > 0 && comp.length < fileBytes.length) {
                                    fileBytes = comp;
                                }
                            } catch (Exception compressEx) {
                                org.slf4j.LoggerFactory.getLogger(ApiEndpointController.class).warn("Test image compression failed: {}", compressEx.getMessage());
                            }
                        }

                        String finalBase64 = java.util.Base64.getEncoder().encodeToString(fileBytes);
                        String dataUri = "data:" + detectedMime + ";base64," + finalBase64;
                        
                        params.put(fKey, fileBytes);
                        params.put(fKey + "_bytes", fileBytes);
                        params.put(fKey + "_base64", finalBase64);
                        params.put(fKey + "_base64_data", dataUri);
                        params.put(fKey + "_mime", detectedMime);
                        params.put(fKey + "_size", fileBytes.length);
                        params.put(fKey + "_original_size", originalSize);
                        params.putIfAbsent(fKey + "_name", "upload.jpg");

                        if (!fKey.equals(fileParam)) {
                            params.put(fileParam, fileBytes);
                            params.put(fileParam + "_bytes", fileBytes);
                            params.put(fileParam + "_base64", finalBase64);
                            params.put(fileParam + "_base64_data", dataUri);
                            params.put(fileParam + "_mime", detectedMime);
                            params.put(fileParam + "_size", fileBytes.length);
                            params.put(fileParam + "_original_size", originalSize);
                            params.putIfAbsent(fileParam + "_name", "upload.jpg");
                        }
                        break;
                    } catch (Exception decodeEx) {
                        // Not base64 or failed to decode
                    }
                }
            }
        }

        // ── Auto-Inject System Variables ───────────────────────────────────────
        String nowTimestamp = java.time.LocalDateTime.now().format(java.time.format.DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss"));
        String todayDate = java.time.LocalDate.now().format(java.time.format.DateTimeFormatter.ofPattern("yyyy-MM-dd"));
        params.putIfAbsent("sys_now", nowTimestamp);
        params.putIfAbsent("sys_today", todayDate);
        params.putIfAbsent("current_timestamp", nowTimestamp);
        params.putIfAbsent("current_date", todayDate);
        params.putIfAbsent("sys_client_ip", "127.0.0.1");
        params.putIfAbsent("sys_user", "test-console");

        // ── Process File / Base64 Upload to S3 Target in Test Console ──────────
        if (endpoint.isEnableFileUpload() && apiFileUploadService != null) {
            try {
                apiFileUploadService.processS3TargetIfEnabled(endpoint, params, null);
            } catch (Exception upEx) {
                sendJsonError(response, 400, Map.of(
                    "success", false,
                    "error", upEx.getMessage() != null ? upEx.getMessage() : "Gagal memproses upload file."
                ));
                return;
            }
        }

        // ── Auth Action: REFRESH_TOKEN ───────────────────────────────────────────
        if ("REFRESH_TOKEN".equalsIgnoreCase(endpoint.getAuthAction())) {
            String rawRefreshToken = null;
            if (params.containsKey("refresh_token") && params.get("refresh_token") != null) {
                rawRefreshToken = params.get("refresh_token").toString().trim();
            } else if (params.containsKey("refreshToken") && params.get("refreshToken") != null) {
                rawRefreshToken = params.get("refreshToken").toString().trim();
            }

            if (rawRefreshToken == null || rawRefreshToken.isEmpty()) {
                sendJsonError(response, 400, Map.of("errors", List.of("Parameter 'refresh_token' wajib diisi untuk menguji Refresh Token.")));
                return;
            }

            if (jwtService == null) {
                sendJsonError(response, 500, Map.of("error", "JWT service tidak aktif pada server."));
                return;
            }

            try {
                JwtService.TokenPair tokenPair = jwtService.refreshDynamic(rawRefreshToken, endpoint.getRequiredAppId());
                response.setStatus(200);
                response.setContentType("application/json;charset=UTF-8");
                com.fasterxml.jackson.databind.ObjectMapper mapper = new com.fasterxml.jackson.databind.ObjectMapper();
                Map<String, Object> respMap = new HashMap<>();
                respMap.put("success", true);
                respMap.put("message", (endpoint.getSuccessMessage() != null && !endpoint.getSuccessMessage().trim().isEmpty())
                        ? endpoint.getSuccessMessage() : "Token berhasil diperbarui.");
                respMap.put("access_token", tokenPair.getAccessToken());
                respMap.put("refresh_token", tokenPair.getRefreshToken());
                respMap.put("token_type", "Bearer");
                respMap.put("expires_in", tokenPair.getExpiresIn());
                respMap.put("user", tokenPair.getUserData() != null ? tokenPair.getUserData() : tokenPair.getUser());
                respMap.put("timestamp", nowTimestamp);

                response.getWriter().write(mapper.writeValueAsString(respMap));
                response.getWriter().flush();
                return;
            } catch (Exception ex) {
                sendJsonError(response, 401, Map.of("error", "Unauthorized", "message", ex.getMessage()));
                return;
            }
        }

        if ("GATEWAY".equalsIgnoreCase(endpoint.getEndpointType())) {
            com.dbdiff.service.ApiGatewayService.GatewayResult gwResult = apiGatewayService.executeGateway(endpoint, params, true);
            response.setStatus(200);
            response.setContentType("application/json;charset=UTF-8");
            com.fasterxml.jackson.databind.ObjectMapper gwMapper = new com.fasterxml.jackson.databind.ObjectMapper();
            Map<String, Object> respMap = new HashMap<>();
            respMap.put("success", gwResult.getStatusCode() >= 200 && gwResult.getStatusCode() < 300);
            respMap.put("statusCode", gwResult.getStatusCode());
            respMap.put("durationMs", gwResult.getDurationMs());
            respMap.put("data", gwResult.getBody());
            respMap.put("debugTrace", gwResult.getDebugTrace());
            if (gwResult.getError() != null) respMap.put("error", gwResult.getError());
            response.getWriter().write(gwMapper.writeValueAsString(respMap));
            response.getWriter().flush();
            return;
        }

        ConnectionDetails conn = connectionRepository.findById(endpoint.getConnectionId());
        if (conn == null) {
            sendJsonError(response, 500, Map.of("error", "Connection not found"));
            return;
        }
        try {
            javax.sql.DataSource dataSource = connectionManagerService.getDataSource(conn);
            org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate jdbcTemplate = new org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate(dataSource);

            // ── Pre-Validation Business Rules Check ────────────────────────────────
            if (endpoint.getValidationRules() != null && !endpoint.getValidationRules().trim().isEmpty() && !endpoint.getValidationRules().equals("[]")) {
                com.fasterxml.jackson.databind.ObjectMapper ruleMapper = new com.fasterxml.jackson.databind.ObjectMapper();
                try {
                    List<Map<String, Object>> rules = ruleMapper.readValue(endpoint.getValidationRules(), new com.fasterxml.jackson.core.type.TypeReference<List<Map<String, Object>>>() {});
                    for (Map<String, Object> rule : rules) {
                        String ruleName = (String) rule.getOrDefault("name", "Business Rule");
                        String ruleSql = (String) rule.get("sqlQuery");
                        String condition = (String) rule.getOrDefault("condition", "EQ_0");
                        String customErr = (String) rule.get("customErrorMessage");

                        // 1. SpEL Expression Validation
                        String expr = (String) rule.get("expression");
                        if (expr != null && !expr.trim().isEmpty()) {
                            try {
                                org.springframework.expression.ExpressionParser spelParser = new org.springframework.expression.spel.standard.SpelExpressionParser();
                                org.springframework.expression.spel.support.StandardEvaluationContext spelCtx = new org.springframework.expression.spel.support.StandardEvaluationContext();
                                spelCtx.setVariable("p", params);
                                for (Map.Entry<String, Object> entry : params.entrySet()) {
                                    spelCtx.setVariable(entry.getKey(), entry.getValue());
                                }
                                Boolean passed = spelParser.parseExpression(expr).getValue(spelCtx, Boolean.class);
                                if (passed == null || !passed) {
                                    String errMsg = (customErr != null && !customErr.trim().isEmpty())
                                            ? customErr
                                            : "Validasi logika bisnis '" + ruleName + "' tidak terpenuhi.";
                                    sendJsonError(response, 400, Map.of(
                                        "success", false,
                                        "error", "Bad Request",
                                        "message", errMsg,
                                        "errors", List.of(errMsg)
                                    ));
                                    return;
                                }
                            } catch (Exception spex) {
                                org.slf4j.LoggerFactory.getLogger(ApiEndpointController.class).warn("SpEL rule error: {}", spex.getMessage());
                            }
                        }

                        // 2. SQL Query Assertion
                        if (ruleSql != null && !ruleSql.trim().isEmpty()) {
                            try {
                                Long count = jdbcTemplate.queryForObject(ruleSql, params, Long.class);
                                if (count == null) count = 0L;

                                boolean passed = true;
                                if ("EQ_0".equalsIgnoreCase(condition)) {
                                    passed = (count == 0);
                                } else if ("GT_0".equalsIgnoreCase(condition)) {
                                    passed = (count > 0);
                                } else if ("EQ_1".equalsIgnoreCase(condition)) {
                                    passed = (count == 1);
                                }

                                if (!passed) {
                                    String errMsg = (customErr != null && !customErr.trim().isEmpty())
                                            ? customErr
                                            : "Validasi bisnis '" + ruleName + "' tidak terpenuhi.";
                                    sendJsonError(response, 400, Map.of(
                                        "success", false,
                                        "error", "Bad Request",
                                        "message", errMsg,
                                        "errors", List.of(errMsg)
                                    ));
                                    return;
                                }
                            } catch (Exception rex) {
                                org.slf4j.LoggerFactory.getLogger(ApiEndpointController.class).warn("Pre-validation rule evaluation error: {}", rex.getMessage());
                            }
                        }
                    }
                } catch (Exception ex) {
                    // Ignore parse errors on malformed rule JSON
                }
            }

            String sql = endpoint.getSqlQuery();

            // ── Raw SQL Condition Support (Opsi 1) ──────────────────────────────────
            String rawCondition = null;
            for (String key : new String[]{"where_condition", "raw_sql", "condition", "whereCondition"}) {
                if (params.containsKey(key) && params.get(key) != null) {
                    rawCondition = params.get(key).toString().trim();
                    break;
                }
            }
            
            // Remove raw condition keys from params so NamedParameterJdbcTemplate never expects them
            params.remove("where_condition");
            params.remove("raw_sql");
            params.remove("condition");
            params.remove("whereCondition");

            boolean hasRawPlaceholder = sql.contains(":where_condition") || sql.contains("{{where_condition}}")
                                     || sql.contains(":raw_sql") || sql.contains("{{raw_sql}}");

            if (rawCondition != null && !rawCondition.isEmpty()) {
                if (hasRawPlaceholder) {
                    sql = sql.replace(":where_condition", rawCondition)
                             .replace("{{where_condition}}", rawCondition)
                             .replace(":raw_sql", rawCondition)
                             .replace("{{raw_sql}}", rawCondition);
                } else if (endpoint.isAllowRawSql()) {
                    String trimmed = sql.trim();
                    if (trimmed.endsWith(";")) trimmed = trimmed.substring(0, trimmed.length() - 1).trim();
                    if (trimmed.toUpperCase().contains(" WHERE ")) {
                        sql = trimmed + " AND (" + rawCondition + ")";
                    } else {
                        sql = trimmed + " WHERE " + rawCondition;
                    }
                }
            } else {
                // Replace any placeholders with 1=1 if no condition supplied
                sql = sql.replace(":where_condition", "1=1")
                         .replace("{{where_condition}}", "1=1")
                         .replace(":raw_sql", "1=1")
                         .replace("{{raw_sql}}", "1=1");
            }
            // ───────────────────────────────────────────────────────────────────────

            // ── Structured JSON Filter Support (Opsi 2) ─────────────────────────────
            if (sql.contains("{{filters}}")) {
                Object filtersObj = params.remove("filters");
                String builtClause = buildFilterClause(filtersObj, params);
                sql = sql.replace("{{filters}}", builtClause);
            }
            // ───────────────────────────────────────────────────────────────────────

            // ── Auth Action: REGISTER ───────────────────────────────────────────────
            if ("REGISTER".equalsIgnoreCase(endpoint.getAuthAction())) {
                String passParam = endpoint.getPasswordParam();
                if (params.containsKey(passParam) && params.get(passParam) != null) {
                    String rawPass = params.get(passParam).toString();
                    String hashed = (passwordEncoder != null) ? passwordEncoder.encode(rawPass) : rawPass;
                    params.put(endpoint.getPasswordHashColumn(), hashed);
                    params.put("password_hash", hashed);
                    params.put(passParam, hashed);
                }
            }

            // ── Auth Action: LOGIN ───────────────────────────────────────────────────
            if ("LOGIN".equalsIgnoreCase(endpoint.getAuthAction())) {
                String passParam = endpoint.getPasswordParam();
                Object inputPassObj = params.get(passParam);
                if (inputPassObj == null || inputPassObj.toString().trim().isEmpty()) {
                    sendJsonError(response, 400, Map.of("errors", List.of("Parameter password '" + passParam + "' wajib diisi untuk menguji login.")));
                    return;
                }
                String inputPassword = inputPassObj.toString();

                List<Map<String, Object>> userRows = jdbcTemplate.queryForList(sql, params);
                if (userRows == null || userRows.isEmpty()) {
                    sendJsonError(response, 401, Map.of("errors", List.of("User tidak ditemukan atau kredensial salah.")));
                    return;
                }

                Map<String, Object> userRow = new HashMap<>(userRows.get(0));
                String hashCol = endpoint.getPasswordHashColumn();
                Object storedHashObj = userRow.get(hashCol);
                if (storedHashObj == null) storedHashObj = userRow.get("password_hash");
                if (storedHashObj == null) storedHashObj = userRow.get("password");
                String storedHash = (storedHashObj != null) ? storedHashObj.toString() : "";

                boolean matches = false;
                if (passwordEncoder != null && !storedHash.isEmpty()) {
                    try {
                        matches = passwordEncoder.matches(inputPassword, storedHash);
                    } catch (Exception ignored) {}
                }
                if (!matches && (inputPassword.equals(storedHash) || storedHash.isEmpty())) {
                    matches = inputPassword.equals(storedHash);
                }

                if (!matches) {
                    sendJsonError(response, 401, Map.of("errors", List.of("Password salah.")));
                    return;
                }

                userRow.remove("password_hash");
                userRow.remove("password");
                userRow.remove("passwordHash");
                userRow.remove("passwd");

                JwtService.TokenPair tokenPair = (jwtService != null)
                    ? jwtService.issueDynamicTokenPair(userRow, endpoint.getRequiredAppId(), endpoint.getTokenTtlMinutes(), endpoint.getRefreshTokenTtlDays())
                    : null;

                response.setStatus(200);
                response.setContentType("application/json;charset=UTF-8");
                com.fasterxml.jackson.databind.ObjectMapper mapper = new com.fasterxml.jackson.databind.ObjectMapper();
                Map<String, Object> respMap = new HashMap<>();
                respMap.put("success", true);
                respMap.put("message", (endpoint.getSuccessMessage() != null && !endpoint.getSuccessMessage().trim().isEmpty())
                        ? endpoint.getSuccessMessage() : "Login berhasil.");
                if (tokenPair != null) {
                    respMap.put("access_token", tokenPair.getAccessToken());
                    respMap.put("refresh_token", tokenPair.getRefreshToken());
                    respMap.put("token_type", "Bearer");
                    respMap.put("expires_in", tokenPair.getExpiresIn());
                }
                respMap.put("user", userRow);
                respMap.put("timestamp", nowTimestamp);

                response.getWriter().write(mapper.writeValueAsString(respMap));
                response.getWriter().flush();
                return;
            }

            // ── Mutation Check (INSERT, UPDATE, DELETE) ────────────────────────────
            String upperSql = sql.trim().toUpperCase();
            String method = endpoint.getMethod() != null ? endpoint.getMethod().toUpperCase() : "GET";
            boolean isMutation = upperSql.startsWith("INSERT") || upperSql.startsWith("UPDATE") || upperSql.startsWith("DELETE")
                    || (!upperSql.startsWith("SELECT") && !upperSql.startsWith("WITH") && !upperSql.startsWith("EXPLAIN") && (method.equals("POST") || method.equals("PUT") || method.equals("PATCH") || method.equals("DELETE")));

            if (isMutation) {
                String[] rawStatements = sql.split(";(?=(?:[^']*'[^']*')*[^']*$)");
                List<String> statements = new ArrayList<>();
                for (String s : rawStatements) {
                    if (s != null && !s.trim().isEmpty()) {
                        statements.add(s.trim());
                    }
                }

                int rowsAffected = 0;
                List<Map<String, Object>> returningRows = new ArrayList<>();
                boolean hasReturning = false;

                if (statements.size() > 1) {
                    org.springframework.jdbc.datasource.DataSourceTransactionManager txManager = 
                        new org.springframework.jdbc.datasource.DataSourceTransactionManager(dataSource);
                    org.springframework.transaction.support.DefaultTransactionDefinition def = 
                        new org.springframework.transaction.support.DefaultTransactionDefinition();
                    def.setName("AtomicTestTx_" + System.currentTimeMillis());
                    def.setPropagationBehavior(org.springframework.transaction.TransactionDefinition.PROPAGATION_REQUIRED);
                    org.springframework.transaction.TransactionStatus txStatus = txManager.getTransaction(def);
                    try {
                        for (String singleStmt : statements) {
                            boolean isRet = singleStmt.toUpperCase().matches("(?s).*\\bRETURNING\\b.*");
                            if (isRet) {
                                hasReturning = true;
                                List<Map<String, Object>> ret = jdbcTemplate.queryForList(singleStmt, params);
                                returningRows = ret;
                                rowsAffected += ret.size();
                            } else {
                                rowsAffected += jdbcTemplate.update(singleStmt, params);
                            }
                        }
                        txManager.commit(txStatus);
                    } catch (Exception ex) {
                        txManager.rollback(txStatus);
                        throw ex;
                    }
                } else {
                    boolean isRet = sql.toUpperCase().matches("(?s).*\\bRETURNING\\b.*");
                    if (isRet) {
                        hasReturning = true;
                        List<Map<String, Object>> ret = jdbcTemplate.queryForList(sql, params);
                        returningRows = ret;
                        rowsAffected = ret.size();
                    } else {
                        rowsAffected = jdbcTemplate.update(sql, params);
                    }
                }

                String operation = "MUTATION";
                if (upperSql.startsWith("INSERT")) operation = "INSERT";
                else if (upperSql.startsWith("UPDATE")) operation = "UPDATE";
                else if (upperSql.startsWith("DELETE")) operation = "DELETE";
                else operation = method;

                String successMsg = endpoint.getSuccessMessage();
                if (successMsg == null || successMsg.trim().isEmpty()) {
                    switch (operation) {
                        case "INSERT": successMsg = "Data berhasil disimpan."; break;
                        case "UPDATE": successMsg = "Data berhasil diperbarui."; break;
                        case "DELETE": successMsg = "Data berhasil dihapus."; break;
                        default: successMsg = "Operasi berhasil dieksekusi."; break;
                    }
                }

                response.setStatus(200);
                response.setContentType("application/json;charset=UTF-8");
                com.fasterxml.jackson.databind.ObjectMapper mapper = new com.fasterxml.jackson.databind.ObjectMapper();
                Map<String, Object> respMap = new HashMap<>();
                respMap.put("success", true);
                respMap.put("operation", operation);
                respMap.put("rows_affected", rowsAffected);
                respMap.put("message", successMsg);
                respMap.put("timestamp", nowTimestamp);
                if (hasReturning) {
                    if (returningRows.size() == 1) {
                        respMap.put("data", returningRows.get(0));
                    } else {
                        respMap.put("data", returningRows);
                    }
                }
                response.getWriter().write(mapper.writeValueAsString(respMap));
                response.getWriter().flush();
                return;
            }

            response.setStatus(200);
            response.setContentType("application/json;charset=UTF-8");
            response.setHeader("X-Accel-Buffering", "no");
            response.setHeader("Cache-Control", "no-cache");

            com.fasterxml.jackson.databind.ObjectMapper mapper = new com.fasterxml.jackson.databind.ObjectMapper();

            if (endpoint.isEnablePagination()) {
                int limit = 10;
                int offset = 0;
                int page = 1;

                if (params.containsKey("limit")) {
                    String val = params.get("limit").toString();
                    if (!val.matches("-?\\d+")) {
                        sendJsonError(response, 400, Map.of("errors", List.of("Parameter 'limit' must be a valid integer")));
                        return;
                    }
                    limit = Integer.parseInt(val);
                } else if (params.containsKey("size")) {
                    String val = params.get("size").toString();
                    if (!val.matches("-?\\d+")) {
                        sendJsonError(response, 400, Map.of("errors", List.of("Parameter 'size' must be a valid integer")));
                        return;
                    }
                    limit = Integer.parseInt(val);
                }
                
                if (params.containsKey("page")) {
                    String val = params.get("page").toString();
                    if (!val.matches("-?\\d+")) {
                        sendJsonError(response, 400, Map.of("errors", List.of("Parameter 'page' must be a valid integer")));
                        return;
                    }
                    page = Integer.parseInt(val);
                    if (page < 1) page = 1;
                    offset = (page - 1) * limit;
                } else if (params.containsKey("offset")) {
                    String val = params.get("offset").toString();
                    if (!val.matches("-?\\d+")) {
                        sendJsonError(response, 400, Map.of("errors", List.of("Parameter 'offset' must be a valid integer")));
                        return;
                    }
                    offset = Integer.parseInt(val);
                    page = (limit > 0 ? (offset / limit) + 1 : 1);
                }
                
                // Clean SQL query by removing trailing semicolon if present
                String cleanSql = sql.trim();
                if (cleanSql.endsWith(";")) {
                    cleanSql = cleanSql.substring(0, cleanSql.length() - 1).trim();
                }

                // Calculate total records for pagination metadata
                int totalRecords = 0;
                try {
                    String countSql = "SELECT COUNT(*) FROM (" + cleanSql + ") AS _total_count_subquery";
                    Integer count = jdbcTemplate.queryForObject(countSql, params, Integer.class);
                    if (count != null) totalRecords = count;
                } catch (Exception ex) {
                    // Ignore count fallback if dialect query fails
                }

                String paginatedSql;
                if (conn.getType() != null && conn.getType().equalsIgnoreCase("SQLSERVER")) {
                    paginatedSql = cleanSql + " OFFSET " + offset + " ROWS FETCH NEXT " + limit + " ROWS ONLY";
                } else if (conn.getType() != null && conn.getType().equalsIgnoreCase("ORACLE")) {
                    paginatedSql = cleanSql + " OFFSET " + offset + " ROWS FETCH NEXT " + limit + " ROWS ONLY";
                } else {
                    paginatedSql = cleanSql + " LIMIT " + limit + " OFFSET " + offset;
                }

                int totalPages = limit > 0 ? (int) Math.ceil((double) totalRecords / limit) : (totalRecords > 0 ? 1 : 0);

                try (com.fasterxml.jackson.core.JsonGenerator gen = mapper.getFactory().createGenerator(response.getOutputStream(), com.fasterxml.jackson.core.JsonEncoding.UTF8)) {
                    gen.writeStartObject(); // {

                    // Pagination metadata
                    gen.writeObjectFieldStart("pagination");
                    gen.writeNumberField("current_page", page);
                    gen.writeNumberField("limit", limit);
                    gen.writeNumberField("offset", offset);
                    gen.writeNumberField("total_records", totalRecords);
                    gen.writeNumberField("total_pages", totalPages);
                    gen.writeEndObject();

                    // Data array start
                    gen.writeArrayFieldStart("data");

                    final String[] colNamesRef = new String[1];
                    final int[] colCountRef = new int[1];
                    final int[] rowCount = new int[]{0};

                    jdbcTemplate.query(paginatedSql, params, (java.sql.ResultSet rs) -> {
                        try {
                            if (colNamesRef[0] == null) {
                                java.sql.ResultSetMetaData meta = rs.getMetaData();
                                colCountRef[0] = meta.getColumnCount();
                                String[] cols = new String[colCountRef[0]];
                                for (int i = 1; i <= colCountRef[0]; i++) {
                                    cols[i - 1] = meta.getColumnLabel(i);
                                }
                                colNamesRef[0] = String.join("\u0000", cols);
                            }
                            String[] colNames = colNamesRef[0].split("\u0000", -1);
                            gen.writeStartObject();
                            for (int i = 1; i <= colCountRef[0]; i++) {
                                gen.writeObjectField(colNames[i - 1], getSafeObject(rs, i));
                            }
                            gen.writeEndObject();
                            rowCount[0]++;
                            if (rowCount[0] % 1000 == 0) {
                                gen.flush();
                            }
                        } catch (Exception ex) {
                            throw new RuntimeException(ex);
                        }
                    });

                    gen.writeEndArray(); // end data array
                    gen.writeEndObject(); // end root object
                    gen.flush();
                }
            } else {
                try (com.fasterxml.jackson.core.JsonGenerator gen = mapper.getFactory().createGenerator(response.getOutputStream(), com.fasterxml.jackson.core.JsonEncoding.UTF8)) {
                    gen.writeStartArray(); // [

                    final String[] colNamesRef = new String[1];
                    final int[] colCountRef = new int[1];
                    final int[] rowCount = new int[]{0};

                    jdbcTemplate.query(sql, params, (java.sql.ResultSet rs) -> {
                        try {
                            if (colNamesRef[0] == null) {
                                java.sql.ResultSetMetaData meta = rs.getMetaData();
                                colCountRef[0] = meta.getColumnCount();
                                String[] cols = new String[colCountRef[0]];
                                for (int i = 1; i <= colCountRef[0]; i++) {
                                    cols[i - 1] = meta.getColumnLabel(i);
                                }
                                colNamesRef[0] = String.join("\u0000", cols);
                            }
                            String[] colNames = colNamesRef[0].split("\u0000", -1);
                            gen.writeStartObject();
                            for (int i = 1; i <= colCountRef[0]; i++) {
                                gen.writeObjectField(colNames[i - 1], getSafeObject(rs, i));
                            }
                            gen.writeEndObject();
                            rowCount[0]++;
                            if (rowCount[0] % 1000 == 0) {
                                gen.flush();
                            }
                        } catch (Exception ex) {
                            throw new RuntimeException(ex);
                        }
                    });

                    gen.writeEndArray(); // ]
                    gen.flush();
                }
            }
        } catch(Exception e) {
            org.slf4j.LoggerFactory.getLogger(ApiEndpointController.class).error("Test query error: {}", e.getMessage());
            sendJsonError(response, 500, Map.of("error", e.getMessage() != null ? e.getMessage() : "Unknown error"));
        }
    }

    private void sendJsonError(jakarta.servlet.http.HttpServletResponse response, int status, Object body) {
        try {
            if (!response.isCommitted()) {
                response.setStatus(status);
                response.setContentType("application/json;charset=UTF-8");
                com.fasterxml.jackson.databind.ObjectMapper mapper = new com.fasterxml.jackson.databind.ObjectMapper();
                response.getWriter().write(mapper.writeValueAsString(body));
                response.getWriter().flush();
            }
        } catch (Exception ignored) {}
    }

    private boolean isLikelyImage(byte[] data) {
        if (data == null || data.length < 4) return false;
        // JPEG (FF D8 FF)
        if ((data[0] & 0xFF) == 0xFF && (data[1] & 0xFF) == 0xD8 && (data[2] & 0xFF) == 0xFF) return true;
        // PNG (89 50 4E 47)
        if ((data[0] & 0xFF) == 0x89 && data[1] == 0x50 && data[2] == 0x4E && data[3] == 0x47) return true;
        // GIF (GIF8)
        if (data[0] == 'G' && data[1] == 'I' && data[2] == 'F' && data[3] == '8') return true;
        // WEBP (RIFF....WEBP)
        if (data.length > 12 && data[0] == 'R' && data[1] == 'I' && data[2] == 'F' && data[3] == 'F'
                && data[8] == 'W' && data[9] == 'E' && data[10] == 'B' && data[11] == 'P') return true;
        return false;
    }

    private Object getSafeObject(java.sql.ResultSet rs, int colIdx) throws java.sql.SQLException {
        Object val = rs.getObject(colIdx);
        if (val == null) return null;
        if (val instanceof java.sql.Blob) {
            try {
                java.sql.Blob b = (java.sql.Blob) val;
                long len = b.length();
                if (len > 0) {
                    byte[] bytes = b.getBytes(1, (int) Math.min(len, 20_000_000));
                    return java.util.Base64.getEncoder().encodeToString(bytes);
                }
                return "";
            } catch (Exception ex) {
                return "[BLOB Data]";
            }
        } else if (val instanceof java.sql.Clob) {
            java.sql.Clob c = (java.sql.Clob) val;
            return "[CLOB Data: " + c.length() + " chars]";
        } else if (val instanceof byte[]) {
            byte[] bytes = (byte[]) val;
            return java.util.Base64.getEncoder().encodeToString(bytes);
        } else if (val instanceof java.sql.Timestamp) {
            return new java.text.SimpleDateFormat("yyyy-MM-dd HH:mm:ss").format((java.util.Date) val);
        } else if (val instanceof java.sql.Date) {
            return new java.text.SimpleDateFormat("yyyy-MM-dd").format((java.util.Date) val);
        } else if (val instanceof java.sql.Time) {
            return new java.text.SimpleDateFormat("HH:mm:ss").format((java.util.Date) val);
        } else if (val instanceof java.util.Date) {
            return new java.text.SimpleDateFormat("yyyy-MM-dd HH:mm:ss").format((java.util.Date) val);
        } else if (val instanceof java.time.LocalDateTime) {
            return java.time.format.DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss").format((java.time.LocalDateTime) val);
        } else if (val instanceof java.time.LocalDate) {
            return java.time.format.DateTimeFormatter.ofPattern("yyyy-MM-dd").format((java.time.LocalDate) val);
        } else if (val instanceof java.time.LocalTime) {
            return java.time.format.DateTimeFormatter.ofPattern("HH:mm:ss").format((java.time.LocalTime) val);
        } else if (val instanceof java.time.ZonedDateTime) {
            return java.time.format.DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss z").format((java.time.ZonedDateTime) val);
        } else if (val instanceof java.time.OffsetDateTime) {
            return java.time.format.DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss XXX").format((java.time.OffsetDateTime) val);
        }
        return val;
    }

    private static final Set<String> ALLOWED_OPS = new HashSet<>(Arrays.asList(
        "=", "!=", "<>", "<", ">", "<=", ">=",
        "LIKE", "NOT LIKE", "ILIKE", "NOT ILIKE",
        "IN", "NOT IN",
        "IS NULL", "IS NOT NULL"
    ));

    @SuppressWarnings("unchecked")
    private String buildFilterClause(Object filtersObj, Map<String, Object> sqlParams) {
        if (filtersObj == null) return "1=1";
        if (!(filtersObj instanceof List)) return "1=1";

        List<?> filters = (List<?>) filtersObj;
        if (filters.isEmpty()) return "1=1";

        List<String> clauses = new ArrayList<>();
        int idx = 0;

        for (Object filterObj : filters) {
            if (!(filterObj instanceof Map)) continue;
            Map<String, Object> filter = (Map<String, Object>) filterObj;

            String field = filter.get("field") != null ? filter.get("field").toString().trim() : null;
            String op    = filter.get("op")    != null ? filter.get("op").toString().trim().toUpperCase() : null;
            Object value = filter.get("value");

            if (field == null || op == null) continue;

            if (!field.matches("[a-zA-Z_][a-zA-Z0-9_.]*")) {
                throw new IllegalArgumentException("Invalid field name in filters: '" + field + "'");
            }

            if (!ALLOWED_OPS.contains(op)) {
                throw new IllegalArgumentException("Invalid operator in filters: '" + op + "'");
            }

            if (op.equals("IS NULL") || op.equals("IS NOT NULL")) {
                clauses.add(field + " " + op);
            } else if (op.equals("IN") || op.equals("NOT IN")) {
                List<Object> inValues = new ArrayList<>();
                if (value instanceof List) {
                    inValues.addAll((List<Object>) value);
                } else if (value != null) {
                    for (String v : value.toString().split(",")) {
                        inValues.add(v.trim());
                    }
                }
                if (inValues.isEmpty()) {
                    clauses.add(op.equals("IN") ? "1=0" : "1=1");
                } else {
                    String paramName = "f_" + field.replace(".", "_") + "_" + idx;
                    sqlParams.put(paramName, inValues);
                    clauses.add(field + " " + op + " (:" + paramName + ")");
                }
            } else {
                String paramName = "f_" + field.replace(".", "_") + "_" + idx;
                sqlParams.put(paramName, value != null ? value.toString() : null);
                clauses.add(field + " " + op + " :" + paramName);
            }
            idx++;
        }

        return clauses.isEmpty() ? "1=1" : String.join(" AND ", clauses);
    }

    @GetMapping
    public ResponseEntity<List<ApiEndpoint>> getAll() {
        return ResponseEntity.ok(apiEndpointRepository.findAll());
    }

    @GetMapping("/{id}")
    public ResponseEntity<?> getById(@PathVariable String id) {
        Optional<ApiEndpoint> endpoint = apiEndpointRepository.findById(id);
        if (endpoint.isEmpty()) {
            return ResponseEntity.notFound().build();
        }
        return ResponseEntity.ok(endpoint.get());
    }

    @PostMapping
    public ResponseEntity<?> create(@RequestBody ApiEndpoint apiEndpoint) {
        if (apiEndpoint.getId() == null || apiEndpoint.getId().isEmpty()) {
            apiEndpoint.setId(UUID.randomUUID().toString());
        }
        
        // Ensure path starts with /
        if (!apiEndpoint.getEndpointPath().startsWith("/")) {
            apiEndpoint.setEndpointPath("/" + apiEndpoint.getEndpointPath());
        }
        
        try {
            apiEndpointRepository.insert(apiEndpoint);
            if (appGroupRepository != null && apiEndpoint.getGroupName() != null) {
                appGroupRepository.addGroup("API_BUILDER", apiEndpoint.getGroupName());
            }
            if (apiEndpoint.isCronEnabled()) {
                apiCronPushService.refreshSchedule(apiEndpoint.getId());
            }
            return ResponseEntity.ok(apiEndpoint);
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage() != null ? e.getMessage() : "Failed to create endpoint"));
        }
    }

    @PutMapping("/{id}")
    public ResponseEntity<?> update(@PathVariable String id, @RequestBody ApiEndpoint apiEndpoint) {
        apiEndpoint.setId(id);
        if (!apiEndpoint.getEndpointPath().startsWith("/")) {
            apiEndpoint.setEndpointPath("/" + apiEndpoint.getEndpointPath());
        }
        
        try {
            apiEndpointRepository.update(apiEndpoint);
            if (appGroupRepository != null && apiEndpoint.getGroupName() != null) {
                appGroupRepository.addGroup("API_BUILDER", apiEndpoint.getGroupName());
            }
            apiCronPushService.refreshSchedule(id);
            return ResponseEntity.ok(apiEndpoint);
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage() != null ? e.getMessage() : "Failed to update endpoint"));
        }
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<?> delete(@PathVariable String id) {
        try {
            apiCronPushService.cancelSchedule(id);
            apiEndpointRepository.deleteById(id);
            return ResponseEntity.ok().build();
        } catch (Exception e) {
            return ResponseEntity.badRequest().body("Error: " + e.getMessage());
        }
    }

    @PatchMapping("/{id}/ip-allowlist")
    public ResponseEntity<?> updateIpAllowlist(@PathVariable String id, @RequestBody Map<String, String> body) {
        String ipAllowlist = body.get("ipAllowlist");
        try {
            apiEndpointRepository.updateIpAllowlist(id, ipAllowlist);
            Optional<ApiEndpoint> updated = apiEndpointRepository.findById(id);
            return ResponseEntity.ok(updated.orElse(null));
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage() != null ? e.getMessage() : "Failed to update IP allowlist"));
        }
    }

    @PatchMapping("/{id}/group")
    public ResponseEntity<?> updateGroupName(@PathVariable String id, @RequestBody Map<String, String> body) {
        String groupName = body.get("groupName");
        try {
            apiEndpointRepository.updateGroupName(id, groupName);
            if (appGroupRepository != null && groupName != null) {
                appGroupRepository.addGroup("API_BUILDER", groupName);
            }
            Optional<ApiEndpoint> updated = apiEndpointRepository.findById(id);
            return ResponseEntity.ok(updated.orElse(null));
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage() != null ? e.getMessage() : "Failed to update group name"));
        }
    }

    @Autowired
    private com.dbdiff.repository.AppGroupRepository appGroupRepository;

    @PutMapping("/groups/rename")
    public ResponseEntity<?> renameGroup(@RequestBody Map<String, String> body) {
        String oldName = body.get("oldName");
        String newName = body.get("newName");
        try {
            int affected = apiEndpointRepository.renameGroup(oldName, newName);
            if (appGroupRepository != null) {
                appGroupRepository.renameGroup("API_BUILDER", oldName, newName);
            }
            return ResponseEntity.ok(Map.of("success", true, "message", "Renamed group successfully", "affected", affected));
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage() != null ? e.getMessage() : "Failed to rename group"));
        }
    }

    @DeleteMapping("/groups/{groupName}")
    public ResponseEntity<?> deleteGroup(@PathVariable String groupName) {
        try {
            int affected = apiEndpointRepository.deleteGroup(groupName);
            if (appGroupRepository != null) {
                appGroupRepository.deleteGroup("API_BUILDER", groupName);
            }
            return ResponseEntity.ok(Map.of("success", true, "message", "Group deleted successfully and items moved to General", "affected", affected));
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage() != null ? e.getMessage() : "Failed to delete group"));
        }
    }

    @PostMapping("/{id}/share")
    public ResponseEntity<?> share(@PathVariable String id) {
        Optional<ApiEndpoint> endpointOpt = apiEndpointRepository.findById(id);
        if (endpointOpt.isEmpty()) {
            return ResponseEntity.notFound().build();
        }
        
        ApiShareToken shareToken = new ApiShareToken();
        String tokenId = UUID.randomUUID().toString();
        shareToken.setId(tokenId);
        shareToken.setApiEndpointId(id);
        shareToken.setToken(tokenId);
        shareToken.setUsed(false);
        
        try {
            apiShareTokenRepository.deleteByApiEndpointId(id);
            apiShareTokenRepository.insert(shareToken);
            Map<String, String> response = new HashMap<>();
            response.put("token", tokenId);
            response.put("shareUrl", "/share/" + tokenId);
            return ResponseEntity.ok(response);
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        }
    }

    @PostMapping("/{id}/run-cron-now")
    public ResponseEntity<?> runCronNow(@PathVariable String id) {
        Map<String, Object> result = apiCronPushService.executePush(id);
        return ResponseEntity.ok(result);
    }

    @PostMapping("/test-push")
    public ResponseEntity<?> testPush(@RequestBody Map<String, Object> body) {
        try {
            ApiEndpoint ep;
            Map<String, Object> params = new HashMap<>();

            com.fasterxml.jackson.databind.ObjectMapper om = new com.fasterxml.jackson.databind.ObjectMapper();
            om.configure(com.fasterxml.jackson.databind.DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES, false);

            if (body.containsKey("api") && body.get("api") != null) {
                ep = om.convertValue(body.get("api"), ApiEndpoint.class);
                if (body.get("params") instanceof Map) {
                    params.putAll((Map<String, Object>) body.get("params"));
                }
            } else {
                ep = om.convertValue(body, ApiEndpoint.class);
                if (body.get("extraParams") instanceof Map) {
                    params.putAll((Map<String, Object>) body.get("extraParams"));
                }
            }

            if (ep == null) {
                return ResponseEntity.badRequest().body(Map.of("error", "API endpoint configuration is required"));
            }
            Map<String, Object> result = apiCronPushService.executePushInternal(ep, params);
            return ResponseEntity.ok(result);
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(Map.of("error", "Execution test failed: " + e.getMessage()));
        }
    }
}
