# LC-RAG: Local RAG Pipeline with LangChain, Ollama & FAISS

`LC-RAG` is a Python-based Retrieval-Augmented Generation (RAG) system designed to run locally. It extracts knowledge from local **PDF** and **text documents**, splits and embeds them using Ollama's `nomic-embed-text` model, indexes vectors in a local FAISS database, and uses Ollama's `llama3.2` LLM to provide context-aware responses and summaries to user queries.

---

## 🌟 Key Features

- **Multi-Format Knowledge Ingestion**: Automatically loads raw text (`.txt`) and PDF (`.pdf`) documents.
- **Text Chunking Pipeline**: Uses `RecursiveCharacterTextSplitter` for semantic document chunking.
- **Local Vector Embeddings**: Uses Ollama's `nomic-embed-text` embedding model for fast, local vector generation.
- **FAISS Vector Store Manager**: Indexes embeddings in a FAISS (`IndexFlatL2`) store with automatic disk persistence (`faiss.index` & `metadata.pkl`).
- **Local LLM Summarization**: Generates query responses using Ollama (`llama3.2`).
- **Interactive CLI Interface**: Real-time terminal interface for questioning the RAG system.
- **Configurable Logging**: YAML-configured structured logging using Python's `logging.config.dictConfig` with rotating file logs (`../logs/app.log`).

---

## 🏗️ System Architecture

### Component Diagram

The component diagram below shows how modules, local storage, and external local LLM services interact:

```mermaid
graph TD
    subgraph UI ["User Interface"]
        CLI["CLI Interface\n(rag_main.py)"]
    end

    subgraph Core ["RAG Core Modules"]
        RAG["RAGRetriever\n(rag_main.py)"]
        KB["Knowledge Builder\n(knowledge/builder/knowledge_builder.py)"]
        EP["Embedding Pipeline\n(utils/embedings.py)"]
        FKM["Faiss Knowledge Store Manager\n(knowledge/knowledge_store.py)"]
    end

    subgraph Storage ["Local Storage & Knowledge Base"]
        KBase["Knowledge Base Files\n(knowledge_base/text, knowledge_base/pdfs)"]
        FAISS["FAISS Index & Metadata\n(faiss-database/faiss.index & metadata.pkl)"]
        Logs["Rotating Log Files\n(../logs/app.log)"]
    end

    subgraph External ["Local Ollama Service"]
        OllamaEmb["Ollama Embeddings\n(nomic-embed-text)"]
        OllamaLLM["ChatOllama LLM\n(llama3.2)"]
    end

    CLI --> RAG
    RAG --> KB
    RAG --> FKM
    RAG --> OllamaLLM
    KB --> KBase
    FKM --> EP
    FKM --> FAISS
    EP --> OllamaEmb
    RAG --> Logs
```

---

## 🔄 Execution Workflow

### Data Ingestion Flow -
<p align="center">
  <img src="RAG-Data Ingestion Flow.png" alt="RAG-Data Ingestion Flow.png" width="400">
</p>

### Query Response - Retrieval and Augmented Response Generation Flow
<p align="center">
  <img src="RAG - Query Response Flow.png" alt="RAG - Query Response Flow.png" width="400">
</p>

### End-to-End Workflow Diagram

The sequence diagram illustrates initialization, index building/loading, and query processing flow:

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Main as rag_main.py (RAGRetriever)
    participant KB as Knowledge Builder
    participant Store as Faiss Knowledge Store
    participant Pipe as Embedding Pipeline
    participant Ollama as Ollama Service
    participant FAISS as FAISS Index File

    rect rgb(240, 248, 255)
        note over Main, FAISS: Application Initialization & Vector Store Setup
        Main->>Main: setup_logging() (load logging_config.yaml)
        Main->>Store: Initialize FaissKnowledgeStoreManager
        alt Index files exist (faiss.index & metadata.pkl)
            Store->>FAISS: Load index & metadata from disk
        else Index files missing
            Main->>KB: load_text_knowledge() & load_pdf_knowledge()
            KB-->>Main: Return loaded raw documents
            Main->>Store: build_embedding_from_docs(documents)
            Store->>Pipe: chunk_knowledge_document(documents)
            Pipe-->>Store: Return document chunks
            Store->>Pipe: embed_chunks(chunks)
            Pipe->>Ollama: Generate embeddings via OllamaEmbeddings
            Ollama-->>Pipe: Return numerical vector embeddings
            Pipe-->>Store: Return NumPy float32 array
            Store->>FAISS: Add vectors & metadata, save to disk
        end
    end

    rect rgb(255, 250, 240)
        note over User, Ollama: Interactive Search & Summarization Loop
        loop Interactive CLI
            User->>Main: Enter query
            Main->>Store: query(user_query, top_k=3)
            Store->>Ollama: embed_query(user_query)
            Ollama-->>Store: Query vector
            Store->>FAISS: L2 Similarity Search
            FAISS-->>Store: Top-K matching chunks & metadata
            Store-->>Main: Return search results
            Main->>Main: Construct summary prompt with context
            Main->>Ollama: Invoke ChatOllama (llama3.2)
            Ollama-->>Main: Generated summary response
            Main-->>User: Display summary response in console
        end
    end
```

---

## 📁 Directory Structure

```text
LC-RAG/
├── config/
│   └── logging_config.yaml         # YAML logging configuration
├── knowledge_base/
│   ├── pdfs/                       # Directory for PDF files
│   └── text/                       # Directory for text files (.txt)
│       └── machin-learning.txt
├── src/
│   ├── rag_main.py                 # RAGRetriever & main CLI execution entry point
│   ├── knowledge/
│   │   ├── __init__.py
│   │   ├── knowledge_store.py      # FAISS Vector Store Manager
│   │   └── builder/
│   │       ├── __init__.py
│   │       └── knowledge_builder.py# Loaders for text and PDF documents
│   └── utils/
│       ├── __init__.py
│       └── embedings.py            # Text splitter & Embedding pipeline
└── readme.md                       # Documentation
```

---

## 🛠️ Components Overview

### 1. `src/rag_main.py`
- Entry point for the RAG application.
- Configures rotating logging (`../logs/app.log`).
- Instantiates `RAGRetriever`, which loads documents, triggers vector embedding generation, and handles query requests.
- Contains the interactive CLI query loop.

### 2. `src/knowledge/builder/knowledge_builder.py`
- `load_pdf_knowledge(pdf_dir)`: Loads all `.pdf` files recursively using LangChain's `PyPDFLoader`.
- `load_text_knowledge(knowledge_path)`: Loads all `.txt` files recursively using LangChain's `TextLoader`.

### 3. `src/utils/embedings.py`
- `EmbeddingPipeline`:
  - `chunk_knowledge_document()`: Splits documents into chunks using `RecursiveCharacterTextSplitter` (chunk size: 1000, overlap: 100).
  - `embed_chunks()`: Generates embedding vectors via Ollama (`nomic-embed-text`).

### 4. `src/knowledge/knowledge_store.py`
- `FaissKnowledgeStoreManager`:
  - Builds and maintains the FAISS L2 index (`faiss.IndexFlatL2`).
  - `save()` / `load()`: Handles index persistence (`faiss.index`) and metadata storage (`metadata.pkl`).
  - `query()`: Executes vector distance search and retrieves top-k relevant context chunks.

---

## 📋 Prerequisites & Setup

### 1. Ollama Installation & Model Setup
Ensure [Ollama](https://ollama.com/) is installed and running locally (`http://127.0.0.1:11434`), then pull the required models:

```bash
ollama pull nomic-embed-text
ollama pull llama3.2
```

### 2. Python Environment & Dependencies
Install required Python packages:

```bash
pip install langchain langchain-ollama langchain-community faiss-cpu pypdf pyyaml numpy
```

---

## 🚀 How to Run

1. Place your knowledge base files in `LC-RAG/knowledge_base/text/` or `LC-RAG/knowledge_base/pdfs/`.
2. Run the application from the root project folder:

```bash
python LC-RAG/src/rag_main.py
```

3. Type your query in the terminal prompt.
4. Type `exit` or `bye` to terminate the application.

### Future enhancements 
- Adding knowledge buildign capability from **CSV**, **JSON**, **Database**, **WEB Search**, **Confluence** is possible.
- Security Guradrails likes - Prompt ingection or Jail break are missing, those can be added.

### Not Production Ready.
- Current version of implementaion is not a production ready, it is just for learning and demo purpose.