---
name: spec-reader
description: "This skill reads and extracts relevant information from specification documents."
argument-hint: "<FILE-PATH> or inline specification text"
---

# Spec Reader

## Purpose
The Spec Reader skill is designed to read and extract relevant information from specification documents. It can handle both file paths and inline specification text, allowing for flexible usage in various contexts. This skill is **read-only** and does not modify the specification documents in any way.

## When to use

- An agent needs a specification document to understand the requirements and constraints of a project.
- The user provides a file path to a spec instead of inline text, and the agent needs to read the file to extract information.
- Validating that a spec file is accessible and readable before a multistep process begins.

## Inputs

| Input | Description |
|-------|-------------|
| `<FILE-PATH>` | The file path to the specification document.|
| Inline specification text | The specification text provided directly in the input. |


## Procedure

### Step-1 - Determine Input Type
- IF the input looks like a file path (contains `/`,`\` or ends with a known extension like `.md`, `.txt`, '.yaml', etc.), THEN treat it as a **file path** and proceed to Step-2.
- If the input does not look like a file path, THEN treat it as **inline specification text**, return it immediately -no file reading is needed.

### Step-2 - Read the specification file
Run the spec reader script:

```bash
python .github/src/spec-reader/spec_reader_skill.py --file <FILE-PATH>
```

- On **exit code 0**, the script will output the extracted information from the specification file. Return this output as the result of the skill.
- On **exit code 1**, (File not found / unreadable), proceed to step-3.


### Step-3 - Handle File Not Found / Unreadable
- If script exits with code 1, present the user with exactly below promots:
> **Specification file could not be located. Do you want to give another try or exit the process?**
> - Reply **try again** to provide a new file path.
> - Reply **exit** to terminate the process.

- **Try again**: Ask the user to provide a new `<FILE-PATH>` and return to Step-2.
- **Exit**: Terminate the process and return message: "User has chosen to exit the process. No specification information was extracted."

### Step-4 - Return Extracted Specification Information
- Once the specification information is successfully extracted, return it as the output of the skill. The output should be in a structured format (e.g., JSON, YAML) if possible, to facilitate further processing by the agent.
- Return the full specification information extracted from the document, including all relevant sections, headings, and details. Do **NOT** truncate or summarize the information unless explicitly requested by the user.

## Constraints
- **Read-only**: Never pass `--write`, `--modify`, redirect output, or call any editing tool on the specification file.
- **No guessing**: Do **NOT** assume or hallucinate file paths. Always use the provided input as-is.
- **Encoding**: The script reads files as UTF-8, Alert the user if grabled output suggest a different encoding.
- **NO ENCRIPTION**: **DO NOT** apply any encryption on the output at your own.

## Script Reference
[spec_reader_skill.py] (.github/src/spec-reader/spec_reader_skill.py) - CLI tool that reads and prints a specification file. Speficication file details are passed from user.

```
Usage: python .github/src/spec-reader/spec_reader_skill.py --file <FILE-PATH>
Exit 0: Content on stdout
Exit 1: error on stderr (File not found, not a fie, permission denied)
```