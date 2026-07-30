# AI Assisted Software Development

This repository houses the framework for an advanced AI Developer Agent designed to assist in the entire software development lifecycle, from initial requirement gathering to final implementation and testing. The goal is to provide a structured, multi-agent system that mimics a professional development team workflow.

## 🚀 Project Overview

The AI-Developer-Agent project aims to automate and structure complex software tasks by breaking them down into specialized stages:
1.  **Requirement Analysis**: Understanding the 'what' from vague specifications.
2.  **Design**: Creating a detailed, actionable blueprint of the solution.
3.  **Development**: Writing, implementing, and testing the actual code.

By utilizing specialized sub-agents (like `application.requirement.builder`, `application.designer`, and `application.developer`), we ensure that every phase of development is handled by an expert module, leading to higher quality and more maintainable codebases.

## ⚙️ Workflow: How to Use the Agent System

The recommended workflow follows a structured, multi-step process to ensure all project requirements are met systematically.

### Step 1: Define Requirements (Input)
Start by providing a detailed specification document or prompt describing the desired functionality. This input is crucial for the entire process.

*   **Action**: Use the `application.requirement.builder` agent.
*   **Goal**: The agent will analyze your raw specifications, extract key components (current state, target state, acceptance criteria, constraints), and generate a formal **Analysis Document**.
*   **Output**: A structured analysis document that serves as the single source of truth for the project scope.

### Step 2: Design the Solution (Blueprint)
Once the requirements are analyzed, the next step is to design the architecture.

*   **Action**: Pass the Analysis Document from Step 1 to the `application.designer` agent.
*   **Goal**: The designer will take the structured requirements and produce a comprehensive **Design Document**. This document details the system architecture, module breakdown, API contracts, and implementation plan *without writing code*.
*   **Output**: A detailed design specification ready for coding.

### Step 3: Implement the Code (Execution)
With an approved design, the final phase is development.

*   **Action**: Pass the Design Document from Step 2 to the `application.developer` agent.
*   **Goal**: The developer agent will read the design and proceed to write all necessary source code files, implement features, and generate corresponding unit tests.
*   **Output**: A fully functional codebase that adheres strictly to the approved design document.

## ✨ Getting Started with AI-Developer-Agent

1.  **Setup**: Ensure you have Python (or your preferred language) installed. Follow the setup instructions in `package.json` or the relevant environment guide.
2.  **Rename**: github folder to .github
3.  **Execution**: To start a new project, initiate the process by providing the initial specification to the agent system.
4.  **Iteration**: If changes are needed, do not modify the code directly. Instead, update the original requirement document and restart the workflow from **Step 1**.

---
*This README is automatically generated/updated by the AI Developer Agent framework.*

## Purpose of the project (❌ Not Production ready)
✅ I tried to show how to use AI Assisted software development life cycle. This is not a complete solution but will show a path how you can start. It needs lot of improvement like, Incident tracker, Quality Check, Code Review. Probably Orchestrator framework will be good to handle a full AI Assited Software development tool kit. 
