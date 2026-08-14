# LC-RAG

LC-RAG is a local Retrieval-Augmented Generation service using Ollama, LangChain, and FAISS. It ingests local text and PDFs, creates embeddings, retrieves relevant chunks, and exposes the result through REST and GraphQL.

> This is production-oriented application scaffolding, not a complete security boundary. Deploy behind TLS, an API gateway, centralized rate limiting, and managed secrets before exposing it publicly.

## Architecture

```text
knowledge_base/{text,pdfs} -> chunking -> Ollama embeddings -> FAISS + metadata.json
web application -> FastAPI REST / GraphQL -> guarded RAG service -> Ollama LLM
```

The application creates one read-safe FAISS service during startup from the source **knowledge_base/{text,pdfs}**. Query data, retrieved context, prompts, and responses are local to each request. FAISS reads and index replacement are protected by a lock, preventing a request from observing a partially rebuilt index.

## Workflow Sequences - 

## Architecture Diagrams-
### Data Ingestion -
<p align="center">
  <img src="RAG-Data Ingestion Flow.png" alt="RAG-Data Ingestion Flow" width="600">
</p>

### RAG Processing
<p align="center">
  <img src="RAG - Query Response Flow.png" alt="RAG - Query Response Flow" width="600">
</p>

## Prerequisites

- Python 3.12+ (3.14 may not yet be supported by all FAISS binary distributions)
- A running [Ollama](https://ollama.com/) server
- The local models:

```bash
ollama pull nomic-embed-text
ollama pull llama3.2
```

## Install and run locally

From the project root:

```bash
python -m venv .venv
.venv\Scripts\activate                 # Windows PowerShell
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn --app-dir src api:app --host 127.0.0.1 --port 8000
```

The first startup builds `data/vector_store/faiss.index` and `metadata.json` from `knowledge_base/text` and `knowledge_base/pdfs`. Later startups load them. Delete that directory only when you deliberately want to rebuild after changing source files.

Set `LC_RAG_OLLAMA_BASE_URL=http://127.0.0.1:11434` when running the API directly on the host. Docker typically needs `http://host.docker.internal:11434`.

## API

`GET /healthz` returns the process health status.

### REST

```bash
curl -X POST http://127.0.0.1:8000/v1/query \
  -H "Content-Type: application/json" \
  -H "X-API-Key: replace-with-a-long-random-secret" \
  -d '{"query":"What is machine learning?", "top_k":3}'
```

The response contains `answer` and `sources` (filename, page, and FAISS distance). Absolute server paths are never returned.

### GraphQL

Open `http://127.0.0.1:8000/graphql/` for the built-in GraphQL console, or send:

```graphql
query {
  ask(query: "What is machine learning?", topK: 3) {
    answer
    sources { fileName page distance }
  }
}
```

When `LC_RAG_API_KEY` is configured, pass it as an `X-API-Key` HTTP header for either API. The index rebuild endpoint requires the separate `LC_RAG_ADMIN_API_KEY` / `X-Admin-API-Key` pair and remains disabled until it is configured.

The console is intentionally self-contained: it does not load JavaScript from a public CDN, so it works on restricted corporate networks. If you prefer the full GraphiQL IDE, host its static assets internally and point a reverse-proxy route at those assets.

## Incremental knowledge ingestion CLI

Install the project once in the active environment to make the command available:

```bash
pip install -e .
```

Add a supported file directly to the existing FAISS datastore without rebuilding the whole knowledge base:

```powershell
UpdateKnowledgeStore --file-type=PDF --file-location="E:\path\Input\Machine learning Interview Question.pdf"
UpdateKnowledgeStore --file-type=CSV --file-location="E:\path\Input\orders.csv"
UpdateKnowledgeStore --file-type=TXT --file-location="E:\path\Input\notes.txt"
```

The command validates that the location exists and matches the declared type, chunks and embeds the file, then atomically appends the resulting chunks to `LC_RAG_VECTOR_STORE_DIR`. An inter-process lock serializes CLI and API-triggered rebuilds. The API can continue reading the previous complete index while the command creates embeddings; it automatically reloads the new on-disk index on a subsequent query once the update completes. PDF and TXT ingest text content; CSV is ingested one row per document using LangChain's `CSVLoader`.

The CLI requires Ollama to be running and reachable at `LC_RAG_OLLAMA_BASE_URL` (default: `http://127.0.0.1:11434`) with the configured embedding model installed. If it reports a connection failure, run `ollama serve`, then confirm availability with `ollama list` before retrying.

## Security controls included

- Request-size and `top_k` bounds.
- Basic prompt-injection pattern rejection before retrieval.
- A structured prompt that treats both query and retrieved documents as untrusted data, refuses prompt disclosure, and requires answers grounded in context.
- A context-size limit to contain model input and cost/latency.
- Optional API-key verification and opt-in CORS origins (no wildcard CORS default).
- Process-local per-client rate limiting and request IDs.
- JSON metadata rather than unsafe `pickle` loading.
- Atomic vector-store writes and metadata/index consistency validation.

For a scaled deployment, replace the in-memory limiter with an API-gateway or Redis-backed limit, use OAuth/JWT or a secrets-managed key provider, place Ollama on a private network, restrict outbound network access, and send logs/metrics to centralized observability. Do not place secrets in `.env` in a production image.

## Configuration

All settings are environment variables prefixed with `LC_RAG_`. See `.env.example`. Important values include `DATA_DIR`, `VECTOR_STORE_DIR`, model names, `MAX_QUERY_CHARS`, `MAX_CONTEXT_CHARS`, `API_KEY`, and `ALLOWED_ORIGINS`.

## Test

```bash
pytest -q
```

The tests cover the guardrail behavior without requiring Ollama. Integration testing requires a live Ollama service and the selected models. Use `POST /v1/admin/reindex` (authenticated) after intentionally changing the knowledge base; active requests continue using the previous complete index until the new one is ready.

## Container

```bash
docker build -t lc-rag .
docker run --rm -p 8000:8000 --env-file .env lc-rag
```

Mount `knowledge_base` and `data/vector_store` as volumes for persistent documents and indexes in a real deployment.