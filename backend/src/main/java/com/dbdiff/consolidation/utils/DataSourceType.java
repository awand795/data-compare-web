package com.dbdiff.consolidation.utils;

import java.io.UnsupportedEncodingException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.Iterator;
import java.util.logging.Level;
import java.util.logging.Logger;

import org.apache.hc.client5.http.classic.methods.HttpPost;
import org.apache.hc.client5.http.impl.classic.CloseableHttpClient;
import org.apache.hc.client5.http.impl.classic.HttpClients;
import org.apache.hc.core5.http.ContentType;
import org.apache.hc.core5.http.io.entity.EntityUtils;
import org.apache.hc.core5.http.io.entity.StringEntity;
import org.json.JSONArray;
import org.json.JSONObject;

public class DataSourceType {

    private static String buildLegacyFormBody(JSONObject payload) throws UnsupportedEncodingException {
        Iterator<String> keys = payload.keys();
        StringBuilder encoded = new StringBuilder();
        while (keys.hasNext()) {
            String key = keys.next();
            Object val = payload.get(key);
            if (val instanceof String) {
                encoded.append(key).append("=").append(val.toString());
            } else {
                encoded.append(key).append("=").append(URLEncoder.encode(val.toString(), "utf-8"));
            }
            if (keys.hasNext()) {
                encoded.append("&");
            }
        }
        return encoded.toString();
    }

    public static JSONObject dataSourceERP(String url, JSONObject authParam, JSONObject reqParam)
            throws UnsupportedEncodingException {
        JSONObject result = new JSONObject();

        try (CloseableHttpClient client = HttpClients.createDefault()) {
            HttpPost httpPost = new HttpPost(url);

            String authUser = authParam.has("user_auth") ? authParam.getString("user_auth") : "";
            String authPassword = authParam.has("pass_auth") ? authParam.getString("pass_auth") : "";
            String contentType = authParam.has("content_type")
                    ? authParam.getString("content_type")
                    : "application/x-www-form-urlencoded";

            httpPost.setHeader("Content-Type", contentType);
            httpPost.setHeader("Authorization", TransCode.encodeBasicAuth(authUser, authPassword));
            httpPost.setEntity(new StringEntity(buildLegacyFormBody(reqParam), ContentType.APPLICATION_FORM_URLENCODED));

            result = client.execute(httpPost, response -> {
                String resStr = response.getEntity() != null
                        ? EntityUtils.toString(response.getEntity(), StandardCharsets.UTF_8)
                        : "{}";
                return new JSONObject(resStr);
            });
        } catch (Exception e) {
            Logger.getLogger(DataSourceType.class.getName()).log(Level.SEVERE, e.getMessage(), e);
        }

        return result;
    }

    public static JSONArray dataSourceERPExtern(String url, JSONObject reqParam) throws UnsupportedEncodingException {
        JSONArray result = new JSONArray();

        try (CloseableHttpClient client = HttpClients.createDefault()) {
            HttpPost httpPost = new HttpPost(url);
            httpPost.setHeader("Content-Type", "application/x-www-form-urlencoded");
            httpPost.setEntity(new StringEntity(buildLegacyFormBody(reqParam), ContentType.APPLICATION_FORM_URLENCODED));

            result = client.execute(httpPost, response -> {
                String resStr = response.getEntity() != null
                        ? EntityUtils.toString(response.getEntity(), StandardCharsets.UTF_8)
                        : "[]";
                return new JSONArray(resStr);
            });
        } catch (Exception e) {
            Logger.getLogger(DataSourceType.class.getName()).log(Level.SEVERE, e.getMessage(), e);
        }

        return result;
    }
}
