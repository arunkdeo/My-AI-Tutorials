# LangChain Weather Examples

This folder contains multiple ways to build a simple weather assistant using LangChain and Ollama. All examples aim to answer questions such as "What is the weather in Pune?" by combining a language model with a custom Python function.

## Approaches Used

### 1. Agent-based approach
Files:
- weather_agent.py
- weather_agent.ipynb

This approach uses LangChain's high-level agent abstraction via create_agent.

How it works:
- A weather tool function is created in Python.
- The agent is provided with that tool and a system prompt.
- The model decides when to use the tool to answer the user's question.

Why use it:
- Simplest way to get started with tool-using agents.
- Good for rapid prototyping and smaller applications.

### 2. Tool-calling chain approach
Files:
- weather_chain.py
- weather_chain.ipynb

This approach shows the underlying tool-calling pattern explicitly.

How it works:
- The model is bound to a tool using bind_tools.
- The first model call returns a tool call request instead of a final answer.
- The Python code then executes the tool locally and passes the result back to the model.

Why use it:
- Best for understanding how tool calling works step by step.
- Useful when you want full control over the orchestration flow.

Note:
- In this pattern, response.content may be empty initially because the model is asking for a tool execution rather than directly giving a final answer.

### 3. LCEL (LangChain Expression Language) approach
Files:
- weather_lcel.py
- weather_lcel.ipynb

This approach uses LCEL to build a declarative chain.

How it works:
- A function prepares the weather context.
- The input question is passed through a prompt template.
- The prompt is sent to the LLM.
- The output is parsed into a final string response.

Why use it:
- Clean and composable structure.
- Good for building reusable pipelines with less manual code.

## Common Setup

These examples use Ollama locally.

Prerequisites:
- Ollama installed and running
- A compatible model available locally, such as llama3.2

Typical base URL:
- http://localhost:11434

## How to Run

From the LC-Agents/src folder, run any of the scripts:

```bash
python weather_agent.py
python weather_chain.py
python weather_lcel.py
```

You can also open the corresponding notebooks for the same examples in an interactive environment.

## Summary

- Agent approach: easiest and most abstract
- Tool-calling approach: most explicit and educational
- LCEL approach: most structured and pipeline-oriented

Together, these files demonstrate the main ways LangChain can be used to connect an LLM with custom tools and business logic.