package com.dbdiff.s3.model;

import lombok.Data;

import java.time.LocalDateTime;

@Data
public class S3Profile {
    private String id;
    private String name;
    private String accessKey;
    private String secretKey;
    private String region;
    private String endpointUrl;
    private boolean hasSecret;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
}
