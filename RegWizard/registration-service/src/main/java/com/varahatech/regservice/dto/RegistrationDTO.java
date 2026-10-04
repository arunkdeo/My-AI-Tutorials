package com.varahatech.regservice.dto;

import lombok.Builder;
import lombok.Getter;
import lombok.Setter;

@Getter
@Setter
@Builder
public class RegistrationDTO {
    private String threadId; // Using threadId as PK for simplicity

    // Account
    private String emailId;
    private String password;

    // Personal
    private String prefix;
    private String firstName;
    private String middleName;
    private String lastName;
    private String dob;
    private String gender;
    private String birthMark;

    // Contact
    private String address1;
    private String address2;
    private String city;
    private String state;
    private String zip;
    private String phone;

    private String status;
}
