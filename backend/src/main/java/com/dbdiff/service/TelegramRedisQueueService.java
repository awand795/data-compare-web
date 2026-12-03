package com.dbdiff.service;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.*;

@Service
public class TelegramRedisQueueService {

    private static final Logger logger = LoggerFactory.getLogger(TelegramRedisQueueService.class);
    public static final String TELEGRAM_QUEUE_KEY = "darkosync:telegram:queue";
    public static final String TELEGRAM_RETRY_ZSET_KEY = "darkosync:telegram:retry_zset";
    public static final String TELEGRAM_DLQ_KEY = "darkosync:telegram:dlq";

    private final StringRedisTemplate redisTemplate;
    private final ObjectMapper objectMapper;

    @Autowired
    public TelegramRedisQueueService(StringRedisTemplate redisTemplate) {
        this.redisTemplate = redisTemplate;
        this.objectMapper = new ObjectMapper();
    }

    public boolean isRedisAvailable() {
        try {
            if (redisTemplate.getConnectionFactory() == null) return false;
            String ping = redisTemplate.getConnectionFactory().getConnection().ping();
            return "PONG".equalsIgnoreCase(ping);
        } catch (Exception e) {
            return false;
        }
    }

    public boolean pushMessageTask(
            String botToken,
            String chatId,
            String message,
            String executionId,
            String scheduleId,
            String scheduleName,
            String botId,
            String botName,
            String triggerType,
            String recipientName,
            String recipientPhone
    ) {
        try {
            Map<String, Object> task = new LinkedHashMap<>();
            task.put("id", UUID.randomUUID().toString());
            task.put("botToken", botToken);
            task.put("chatId", chatId);
            task.put("message", message);
            task.put("executionId", executionId);
            task.put("scheduleId", scheduleId);
            task.put("scheduleName", scheduleName);
            task.put("botId", botId);
            task.put("botName", botName);
            task.put("triggerType", triggerType);
            task.put("recipientName", recipientName);
            task.put("recipientPhone", recipientPhone);
            task.put("round", 0);
            task.put("queuedAt", LocalDateTime.now().toString());

            String json = objectMapper.writeValueAsString(task);
            redisTemplate.opsForList().leftPush(TELEGRAM_QUEUE_KEY, json);
            return true;
        } catch (Exception e) {
            logger.warn("Failed to push Telegram task to Redis queue: {}", e.getMessage());
            return false;
        }
    }

    @SuppressWarnings("unchecked")
    public Map<String, Object> popMessageTask() {
        try {
            String json = redisTemplate.opsForList().rightPop(TELEGRAM_QUEUE_KEY);
            if (json == null || json.isEmpty()) {
                return null;
            }
            return objectMapper.readValue(json, Map.class);
        } catch (Exception e) {
            logger.warn("Error popping Telegram task from Redis queue: {}", e.getMessage());
            return null;
        }
    }

    public boolean scheduleDelayedRetry(Map<String, Object> task, int nextRound, long delayMs, String error) {
        try {
            long retryAt = System.currentTimeMillis() + delayMs;
            Map<String, Object> copy = new LinkedHashMap<>(task);
            copy.put("round", nextRound);
            copy.put("retryAt", retryAt);
            copy.put("lastError", error);
            copy.put("scheduledAt", LocalDateTime.now().toString());

            String json = objectMapper.writeValueAsString(copy);
            Boolean added = redisTemplate.opsForZSet().add(TELEGRAM_RETRY_ZSET_KEY, json, (double) retryAt);
            logger.warn("Buffered Telegram task for chat [{}] into Redis Delayed Retry ZSET (round {}/3, delay {} ms)",
                    copy.get("chatId"), nextRound, delayMs);
            return Boolean.TRUE.equals(added);
        } catch (Exception e) {
            logger.error("Failed to enqueue Telegram delayed retry to Redis: {}", e.getMessage(), e);
            return false;
        }
    }

    @SuppressWarnings("unchecked")
    public List<Map<String, Object>> popDueRetries(int limit) {
        List<Map<String, Object>> result = new ArrayList<>();
        try {
            long now = System.currentTimeMillis();
            Set<String> dueItems = redisTemplate.opsForZSet().rangeByScore(TELEGRAM_RETRY_ZSET_KEY, 0, (double) now, 0, limit);
            if (dueItems == null || dueItems.isEmpty()) {
                return result;
            }
            for (String json : dueItems) {
                Long removed = redisTemplate.opsForZSet().remove(TELEGRAM_RETRY_ZSET_KEY, json);
                if (removed != null && removed > 0) {
                    try {
                        result.add(objectMapper.readValue(json, Map.class));
                    } catch (Exception parseEx) {
                        logger.error("Failed to parse Telegram retry item JSON: {}", parseEx.getMessage());
                    }
                }
            }
        } catch (Exception e) {
            logger.warn("Error polling due Telegram retries from Redis: {}", e.getMessage());
        }
        return result;
    }

    public void pushToDlq(Map<String, Object> task, String finalError) {
        try {
            Map<String, Object> copy = new LinkedHashMap<>(task);
            copy.put("failedPermanentlyAt", LocalDateTime.now().toString());
            copy.put("finalError", finalError);
            String json = objectMapper.writeValueAsString(copy);
            redisTemplate.opsForList().leftPush(TELEGRAM_DLQ_KEY, json);
            logger.error("Telegram task for chat [{}] pushed to DLQ [{}] after exhausting all delayed rounds",
                    copy.get("chatId"), TELEGRAM_DLQ_KEY);
        } catch (Exception e) {
            logger.error("Failed to push Telegram task to DLQ: {}", e.getMessage(), e);
        }
    }
}
