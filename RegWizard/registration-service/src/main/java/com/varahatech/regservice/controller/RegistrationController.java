package com.varahatech.regservice.controller;

import com.varahatech.regservice.workflow.WorkflowService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.time.Instant;
import java.util.Map;

@RestController
@RequestMapping("/api/registration")
@CrossOrigin(origins = "*")
public class RegistrationController {

    private final WorkflowService workflowService;

    public RegistrationController(WorkflowService workflowService) {
        this.workflowService = workflowService;
    }

    @GetMapping("/")
    public ResponseEntity<?> home(){
        return ResponseEntity.ok().body("Registration API is Up and running: " + Instant.now());
    }

    @PostMapping("/step")
    public ResponseEntity<?> processStep(@RequestBody Map<String, Object> payload) {
        return workflowService.processStep(payload);
    }

    @PostMapping("/approve/{threadId}")
    public ResponseEntity<?> approveUser(@PathVariable String threadId) {
        return workflowService.approveUser(threadId);
    }

    @GetMapping("/{threadId}")
    public ResponseEntity<?> getRegistrationDetails(@PathVariable String threadId) {
        return workflowService.getRegistrationDetails(threadId);
    }
}