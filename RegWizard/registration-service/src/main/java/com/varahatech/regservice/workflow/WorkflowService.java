package com.varahatech.regservice.workflow;

import com.varahatech.regservice.dto.RegistrationDTO;
import org.springframework.http.ResponseEntity;

import java.util.Map;

public interface WorkflowService {

    ResponseEntity<Map<String, Object>> nextStep(Map<String, Object> payload);
    ResponseEntity<?> processStep(Map<String, Object> payload);
    ResponseEntity<?> approveUser(String threadId);
    ResponseEntity<?> getRegistrationDetails(String threadId);
}
