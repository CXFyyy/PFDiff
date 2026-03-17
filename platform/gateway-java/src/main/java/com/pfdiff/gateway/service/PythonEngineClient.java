package com.pfdiff.gateway.service;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.util.Map;

@Service
public class PythonEngineClient {

    private final RestTemplate restTemplate = new RestTemplate();

    @Value("${engine.base-url:http://127.0.0.1:8001}")
    private String engineBaseUrl;

    public Map<String, Object> listAlgorithms() {
        return restTemplate.getForObject(engineBaseUrl + "/algorithms", Map.class);
    }

    public Map<String, Object> runTask(Map<String, Object> body) {
        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        HttpEntity<Map<String, Object>> requestEntity = new HttpEntity<>(body, headers);
        return restTemplate.postForObject(engineBaseUrl + "/run", requestEntity, Map.class);
    }

    public Map<String, Object> getResult(String taskId) {
        return restTemplate.getForObject(engineBaseUrl + "/tasks/" + taskId + "/result", Map.class);
    }
}
