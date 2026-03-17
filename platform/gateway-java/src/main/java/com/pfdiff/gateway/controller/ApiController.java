package com.pfdiff.gateway.controller;

import com.pfdiff.gateway.service.PythonEngineClient;
import jakarta.validation.constraints.NotBlank;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api")
@Validated
public class ApiController {

    private final PythonEngineClient pythonEngineClient;

    public ApiController(PythonEngineClient pythonEngineClient) {
        this.pythonEngineClient = pythonEngineClient;
    }

    @GetMapping("/algorithms")
    public Map<String, Object> algorithms() {
        return pythonEngineClient.listAlgorithms();
    }

    @PostMapping("/tasks")
    public Map<String, Object> createTask(@RequestBody Map<String, Object> body) {
        return pythonEngineClient.runTask(body);
    }

    @GetMapping("/tasks/{taskId}/result")
    public Map<String, Object> taskResult(@PathVariable @NotBlank String taskId) {
        return pythonEngineClient.getResult(taskId);
    }
}
