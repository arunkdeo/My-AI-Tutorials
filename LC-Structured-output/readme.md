# Structured Output Demos with LangChain

This folder contains small Python examples that demonstrate how to get structured output from LLMs using LangChain. The scripts show different ways to constrain model responses into predictable formats such as Pydantic models, JSON schemas, TypedDicts, and dataclasses.

## What these examples show

These demos cover the core patterns for structured output:

- Using Pydantic models for strongly typed responses
- Using JSON Schema dictionaries for schema-driven extraction
- Using TypedDict for dictionary-style structured data
- Using dataclasses with an agent response format
- Handling nested objects inside a structured schema

## Folder contents

- [src/structured_output.py](src/structured_output.py) - Demonstrates structured output with a Pydantic model using `with_structured_output`
- [src/json_structured_output.py](src/json_structured_output.py) - Demonstrates structured output using a JSON schema definition
- [src/dataclass_structured_output.py](src/dataclass_structured_output.py) - Demonstrates structured output using a dataclass with an agent
- [src/typedict_structured_output.py](src/typedict_structured_output.py) - Demonstrates structured output using a TypedDict schema
- [src/nested_structured_output.py](src/nested_structured_output.py) - Demonstrates nested structured output with a list of cast members
- [src/schema/pydantic_schema.py](src/schema/pydantic_schema.py) - Pydantic schema definitions used by the examples
- [src/schema/typedict_schema.py](src/schema/typedict_schema.py) - TypedDict schema definitions used by the examples

## Prerequisites

Install the required packages:

```bash
pip install langchain langchain-google-genai langchain-ollama pydantic
```

### Provider setup

- For Gemini-based examples, set your Google API key:

```bash
set GOOGLE_API_KEY=your_api_key_here
```

- For Ollama-based examples, make sure Ollama is installed and running locally, and that the model name matches the one used in the script (for example, `llama3.2`).

## How to run the examples

From the project root:

```bash
cd LC-Structured-output
python src/structured_output.py
python src/json_structured_output.py
python src/dataclass_structured_output.py
python src/typedict_structured_output.py
python src/nested_structured_output.py
```

## Notes

- Structured output helps make LLM responses easier to consume in applications.
- Pydantic models provide runtime validation and cleaner object access.
- JSON schema and TypedDict approaches are useful when you want a schema-driven contract without full model validation.
- These examples are meant as simple demos, so they use hardcoded prompts and minimal setup.
