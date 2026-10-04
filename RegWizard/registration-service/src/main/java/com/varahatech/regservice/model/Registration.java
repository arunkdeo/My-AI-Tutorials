package com.varahatech.regservice.model;

import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import lombok.Data;

@Entity
@Data
@Table(name = "registration")
public class Registration {
    @Id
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

    private String status = "IN_PROGRESS";
}