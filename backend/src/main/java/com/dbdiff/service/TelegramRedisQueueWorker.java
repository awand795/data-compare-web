package com.dbdiff.service;

import com.dbdiff.model.TelegramLog;
import com.dbdiff.repository.TelegramLogRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Map;

@Component
public class TelegramRedisQueueWorker {

    private static final Logger logger = LoggerFactory.getLogger(TelegramRedisQueueWorker.class);
    private static final long[] DELAYED_RETRY_MS = {60_000L, 180_000L, 300_000L}; // 1m, 3m, 5m

    @Value("${app.scheduling.enabled:true}")
    private boolean schedulingEnabled;

    @Autowired
    private TelegramRedisQueueService queueService;

    @Autowired
    private TelegramSenderService senderService;

    @Autowired
    private TelegramLogRepository logRepository;

    @Scheduled(fixedDelay = 250)
    public void drainTelegramQueue() {
        if (!schedulingEnabled) return;
        if (!queueService.isRedisAvailable()) return;

        int processed = 0;
        while (processed < 50) {
            Map<String, Object> task = queueService.popMessageTask();
            if (task == null) break;
            processed++;
            processSingleTask(task, 5, false);
        }
    }

    @Scheduled(fixedDelay = 10000)
    public void drainDelayedRetries() {
        if (!schedulingEnabled) return;
        if (!queueService.isRedisAvailable()) return;

        List<Map<String, Object>> due = queueService.popDueRetries(20);
        for (Map<String, Object> task : due) {
            processSingleTask(task, 3, true);
        }
    }

    private void processSingleTask(Map<String, Object> task, int maxAttempts, boolean isDelayedRound) {
        String botToken = str(task.get("botToken"));
        String chatId = str(task.get("chatId"));
        String message = str(task.get("message"));
        int currentRound = task.get("round") instanceof Number n ? n.intValue() : 0;

        TelegramSenderService.SendOutcome outcome = senderService.sendTelegramMessageWithOutcome(
                botToken, chatId, message, maxAttempts
        );

        if (outcome == TelegramSenderService.SendOutcome.SENT) {
            String detail = isDelayedRound
                    ? "Terkirim ke Telegram via Redis Delayed Retry round " + currentRound + "/3 (chat_id: " + chatId + ")"
                    : "Terkirim ke Telegram via Redis Queue (chat_id: " + chatId + ")";
            saveLog(task, true, detail);
            return;
        }

        if (outcome == TelegramSenderService.SendOutcome.RETRYABLE_FAILURE) {
            int nextRound = currentRound + 1;
            if (nextRound <= DELAYED_RETRY_MS.length) {
                long delayMs = DELAYED_RETRY_MS[nextRound - 1];
                queueService.scheduleDelayedRetry(task, nextRound, delayMs, "Rate limited / transient error");
                return;
            }
            queueService.pushToDlq(task, "Exhausted all 3 delayed retry rounds");
            saveLog(task, false, "Gagal kirim ke Telegram setelah semua ronde retry Redis habis (chat_id: " + chatId + ")");
            return;
        }

        saveLog(task, false, "Gagal permanen kirim ke Telegram API (chat_id: " + chatId + ")");
    }

    private void saveLog(Map<String, Object> task, boolean success, String details) {
        try {
            if (task.get("scheduleId") == null) return;
            TelegramLog logEntry = new TelegramLog();
            logEntry.setExecutionId(str(task.get("executionId")));
            logEntry.setScheduleId(str(task.get("scheduleId")));
            logEntry.setScheduleName(str(task.get("scheduleName")));
            logEntry.setBotId(str(task.get("botId")));
            logEntry.setBotName(str(task.get("botName")));
            logEntry.setTriggerType(str(task.get("triggerType")));
            String rName = str(task.get("recipientName"));
            String rPhone = str(task.get("recipientPhone"));
            logEntry.setRecipientName(!rName.isEmpty() ? rName : "-");
            logEntry.setRecipientPhone(!rPhone.isEmpty() ? rPhone : "-");
            logEntry.setMessageText(str(task.get("message")));
            logEntry.setMessagesSent(success ? 1 : 0);
            logEntry.setMessagesFailed(success ? 0 : 1);
            logEntry.setTotalRows(1);
            logEntry.setStatus(success ? "BERHASIL" : "GAGAL");
            logEntry.setDetails(details);
            logRepository.save(logEntry);
        } catch (Exception ex) {
            logger.warn("Failed to save Redis Telegram log: {}", ex.getMessage());
        }
    }

    private String str(Object o) {
        return o != null ? o.toString() : "";
    }
}
