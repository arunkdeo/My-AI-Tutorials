package com.varahatech.regservice.workflow;

import com.varahatech.regservice.model.Registration;
import com.varahatech.regservice.repository.RegistrationRepository;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpMethod;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.util.List;
import java.util.Map;

@Slf4j
@Service
public class WorkflowServiceImpl implements WorkflowService {

    private final RegistrationRepository repository;
    private final RestTemplate restTemplate = new RestTemplate();
    @Value("${workflow.api.base.url}")
    private String apiBaseUrl;

    public WorkflowServiceImpl(RegistrationRepository repository) {
        this.repository = repository;
    }

    @Override
    public ResponseEntity<Map<String, Object>> nextStep(Map<String, Object> payload) {
        HttpEntity<Map<String, Object>> requestEntity = new HttpEntity<>(payload);

        return restTemplate.exchange(
                apiBaseUrl + "/step",
                HttpMethod.POST,
                requestEntity,
                new ParameterizedTypeReference<Map<String, Object>>() {
                }
        );
    }

    @Override
    public ResponseEntity<?> processStep(Map<String, Object> payload) {
        String threadId = (String) payload.get("threadId");
        Map<String, Object> result = nextStep(payload).getBody();

        if (result != null && ((List<?>) result.get("errors")).isEmpty()) {
            String workflowStep = result.get("step").toString();
            String payloadStep = payload.get("step").toString();

            log.info("Registration Workflow at PayloadStep: {}, WorkflowStep: {}", payloadStep, workflowStep);
            Map<String, String> data = (Map<String, String>) payload.get("data");
            Registration registration = repository.findById(threadId).orElse(new Registration());
            registration.setThreadId(threadId);

            if (data.containsKey("emailId")) registration.setEmailId(data.get("emailId"));
            if (data.containsKey("password")) registration.setPassword(data.get("password"));
            if (data.containsKey("prefix")) registration.setPrefix(data.get("prefix"));
            if (data.containsKey("firstName")) registration.setFirstName(data.get("firstName"));
            if (data.containsKey("lastName")) registration.setLastName(data.get("lastName"));
            if (data.containsKey("dob")) registration.setDob(data.get("dob"));
            if (data.containsKey("gender")) registration.setGender(data.get("gender"));
            if (data.containsKey("address1")) registration.setAddress1(data.get("address1"));
            if (data.containsKey("city")) registration.setCity(data.get("city"));
            if (data.containsKey("state")) registration.setState(data.get("state"));
            if (data.containsKey("zip")) registration.setZip(data.get("zip"));
            if (data.containsKey("phone")) registration.setPhone(data.get("phone"));

            if (result.get("status") != null) {
                registration.setStatus((String) result.get("status"));
            }
            repository.save(registration);
        }

        return ResponseEntity.ok(result);
    }

    @Override
    public ResponseEntity<?> approveUser(String threadId) {
        log.info("Approving Registration for User with emailId: {}", threadId);
        ResponseEntity<Map> response = restTemplate.postForEntity(
                apiBaseUrl + "/approve/" + threadId, null, Map.class);

        repository.findById(threadId).ifPresent(registration -> {
            registration.setStatus("APPROVED");
            repository.save(registration);
        });

        return ResponseEntity.ok(response.getBody());
    }

    @Override
    public ResponseEntity<?> getRegistrationDetails(String threadId) {
        log.info("Get Registration Details for EmailId: {}", threadId);
        return repository.findById(threadId)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

}
