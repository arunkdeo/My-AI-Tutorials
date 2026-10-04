# A POC to Integrate React Web UI with **Spring Boot** and **LangGraph** Running on **FastAPI**

This project demonstrates a multi-step user registration workflow wizard. The workflow orchestration is managed by **LangGraph** and exposed through **FastAPI** in the `workflow-engine` module. The backend services are implemented with Spring Boot, while the user interface is built with React in the `urw-web` module.

## Overview

The application showcases how a multi-step registration flow can be split across different technology layers:

- `workflow-engine`: Handles the workflow orchestration using **LangGraph** and **FastAPI**.
- `registration-service`: Contains the Spring Boot-based backend services and business logic. Data is saved in H2Database.
- `urw-web`: Provides the React-based frontend user experience for the registration wizard.

## Architecture

The overall flow is designed as follows:

1. The user interacts with the React-based wizard in the web UI.
2. The frontend sends registration requests to the Spring Boot service layer.
3. The workflow engine, powered by LangGraph and FastAPI, coordinates the multi-step process.
4. The system validates and progresses the registration workflow across the required stages.

### Architecture Diagram

```mermaid
flowchart LR
    U[User] --> UI[React Web UI\nurw-web]
    UI --> SB[Spring Boot Services\nregistration-service]
    SB --> API[FastAPI Workflow API\nworkflow-engine]
    API --> LG[LangGraph Workflow Engine]
    LG --> A[account]
    A --> P[personal]
    P --> C[contact]
    C --> R[review]
    R --> AA[admin_approval]
    AA --> END[Registration Complete]

    Admin[Admin Approver] --> AA
```

### LangGraph Workflow Design

The workflow is modeled as a **state-based graph** using **LangGraph**. Each registration step updates the shared `RegState`, validates required fields, and advances to the next state when valid.

```mermaid
stateDiagram-v2
    [*] --> account
    account --> personal: valid email + password
    account --> account: validation errors
    personal --> contact: all personal fields valid
    personal --> personal: validation errors
    contact --> review: all contact fields valid
    contact --> contact: validation errors
    review --> admin_approval: pending admin approval
    admin_approval --> [*]: approved / completed
```

The graph implementation uses the following state structure:

- `step`: current workflow node or requested step
- `data`: partial or accumulated registration data
- `errors`: validation errors from the current step
- `status`: workflow state such as `in_progress` or `pending_admin_approval`

Workflow progression:

- `account`: validates email and password
- `personal`: validates prefix, first name, last name, DOB, and gender
- `contact`: validates address, city, state, ZIP, and phone
- `review`: prepares the user for approval
- `admin_approval`: pauses before final approval and resumes only when an admin approves

This design supports partial data updates, validation-driven transitions, and a controlled approval gate before final completion.

## Purpose

This project is a proof of concept for integrating modern workflow orchestration, backend services, and a responsive frontend into a single user registration experience.
