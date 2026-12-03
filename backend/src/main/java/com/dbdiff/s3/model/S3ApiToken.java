package com.dbdiff.s3.model;

import lombok.Data;

import java.time.LocalDateTime;

@Data
public class S3ApiToken {
    private String id;
    private String name;
    private String token;
    private String profileId;
    private String bucket;
    private String basePrefix;
    private boolean allowGet = true;
    private boolean allowUpload = true;
    private boolean allowDelete = true;
    private boolean isActive = true;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
}
