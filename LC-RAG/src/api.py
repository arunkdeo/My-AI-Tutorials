import asyncio
import logging
import time
import uuid
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from typing import Annotated

import graphene
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from starlette.responses import HTMLResponse
from starlette_graphene3 import GraphQLApp

from config import Settings
from logging_setup import setup_logging
from rag_main import RAGResponse, RAGRetriever
from security import GuardrailViolation

setup_logging()
logger = logging.getLogger(__name__)
settings = Settings()


class QueryRequest(BaseModel):
    query: str = Field(min_length=1)
    top_k: int | None = Field(default=None, ge=1, le=10)


class Source(BaseModel):
    file_name: str
    page: int | None
    distance: float


class QueryResult(BaseModel):
    answer: str
    sources: list[Source]


class FixedWindowRateLimiter:
    """Process-local guard; use an API gateway/Redis limiter when horizontally scaled."""
    def __init__(self, limit: int):
        self.limit = limit
        self.requests: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        bucket = self.requests[key]
        while bucket and bucket[0] <= now - 60:
            bucket.popleft()
        if len(bucket) >= self.limit:
            return False
        bucket.append(now)
        return True


limiter = FixedWindowRateLimiter(settings.max_requests_per_minute)


def service_from_request(request: Request) -> RAGRetriever:
    return request.app.state.rag_service


async def authorize(
    request: Request,
    x_api_key: Annotated[str | None, Header()] = None,
) -> None:
    if settings.api_key and x_api_key != settings.api_key:
        logger.warning("Rejected REST request: invalid API key")
        raise HTTPException(status_code=401, detail="Invalid API key.")
    client = request.client.host if request.client else "unknown"
    if not limiter.allow(client):
        logger.warning("Rejected REST request: rate limit exceeded for client=%s", client)
        raise HTTPException(status_code=429, detail="Rate limit exceeded.")


async def authorize_admin(x_admin_api_key: Annotated[str | None, Header()] = None) -> None:
    if not settings.admin_api_key or x_admin_api_key != settings.admin_api_key:
        logger.warning("Rejected admin request: missing or invalid admin key")
        raise HTTPException(status_code=403, detail="Admin endpoint is disabled or unauthorized.")


def execute_query(service: RAGRetriever, query: str, top_k: int | None) -> RAGResponse:
    try:
        logger.info("Executing RAG query (query_chars=%d, top_k=%s)", len(query), top_k)
        return service.retrieve_and_summarize(query, top_k)
    except GuardrailViolation as exc:
        logger.warning("Rejected RAG query by guardrail: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except HTTPException:
        raise
    except Exception:
        logger.exception("RAG request failed")
        raise HTTPException(status_code=503, detail="RAG service is temporarily unavailable.")


class GraphQLSource(graphene.ObjectType):
    file_name = graphene.String(required=True)
    page = graphene.Int()
    distance = graphene.Float(required=True)


class GraphQLQueryResult(graphene.ObjectType):
    answer = graphene.String(required=True)
    sources = graphene.List(graphene.NonNull(GraphQLSource), required=True)


class Query(graphene.ObjectType):
    ask = graphene.Field(GraphQLQueryResult, query=graphene.String(required=True), top_k=graphene.Int())

    @staticmethod
    async def resolve_ask(_root, info, query: str, top_k: int | None = None):
        request: Request = info.context["request"]
        if settings.api_key and request.headers.get("x-api-key") != settings.api_key:
            logger.warning("Rejected GraphQL request: invalid API key")
            raise Exception("Unauthorized")
        client = request.client.host if request.client else "unknown"
        if not limiter.allow(client):
            logger.warning("Rejected GraphQL request: rate limit exceeded for client=%s", client)
            raise Exception("Rate limit exceeded")
        if top_k is not None and not 1 <= top_k <= 10:
            raise Exception("top_k must be between 1 and 10")
        logger.info("Executing GraphQL RAG query (query_chars=%d, top_k=%s)", len(query), top_k)
        result = await asyncio.to_thread(execute_query, request.app.state.rag_service, query, top_k)
        return GraphQLQueryResult(answer=result.answer, sources=[GraphQLSource(**source) for source in result.sources])


schema = graphene.Schema(query=Query)


async def graphql_console(_request: Request) -> HTMLResponse:
    """A dependency-free browser console; unlike GraphiQL it needs no CDN access."""
    return HTMLResponse("""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>LC-RAG GraphQL Console</title><style>
body{font:16px system-ui,sans-serif;max-width:900px;margin:2rem auto;padding:0 1rem;color:#172033}
textarea,input{box-sizing:border-box;width:100%;font:14px ui-monospace,monospace;padding:.7rem;margin:.35rem 0 1rem}
textarea{height:260px}button{background:#1769aa;border:0;border-radius:4px;color:white;padding:.65rem 1rem;font-weight:600;cursor:pointer}
pre{white-space:pre-wrap;background:#f3f5f7;padding:1rem;border-radius:4px;min-height:3rem}</style></head><body>
<h1>LC-RAG GraphQL Console</h1><p>Submit a GraphQL query to this server. Add an API key only when your deployment requires it.</p>
<label>API key (optional)<input id="apiKey" type="password" autocomplete="off"></label>
<label>Query<textarea id="query">query {
  ask(query: "What is machine learning?", topK: 3) {
    answer
    sources { fileName page distance }
  }
}</textarea></label><button id="run">Run query</button><pre id="result">Ready.</pre>
<script>
document.getElementById('run').onclick=async()=>{const out=document.getElementById('result');out.textContent='Loading...';
const headers={'Content-Type':'application/json'};const key=document.getElementById('apiKey').value;if(key)headers['X-API-Key']=key;
try{const r=await fetch(window.location.pathname,{method:'POST',headers,body:JSON.stringify({query:document.getElementById('query').value})});
out.textContent=JSON.stringify(await r.json(),null,2)}catch(e){out.textContent='Request failed: '+e.message}};
</script></body></html>""")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Construct once. The service holds no request-specific mutable state.
    logger.info("Starting LC-RAG API; vector_store=%s", settings.vector_store_dir)
    app.state.rag_service = await asyncio.to_thread(RAGRetriever, settings)
    logger.info("LC-RAG API startup complete")
    yield
    logger.info("LC-RAG API shutdown complete")


app = FastAPI(title="LC-RAG API", version="1.0.0", lifespan=lifespan)
if settings.cors_origins:
    app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=False,
                       allow_methods=["POST", "GET"], allow_headers=["Content-Type", "X-API-Key"])


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    started = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    logger.info("HTTP request complete method=%s path=%s status=%d duration_ms=%.1f request_id=%s",
                request.method, request.url.path, response.status_code,
                (time.perf_counter() - started) * 1000, request_id)
    return response


@app.get("/healthz", tags=["operations"])
async def health() -> dict[str, str]:
    logger.debug("Health check requested")
    return {"status": "ok"}


@app.post("/v1/query", response_model=QueryResult, dependencies=[Depends(authorize)], tags=["rag"])
async def query_rag(payload: QueryRequest, service: RAGRetriever = Depends(service_from_request)) -> QueryResult:
    result = await asyncio.to_thread(execute_query, service, payload.query, payload.top_k)
    logger.info("REST RAG query complete sources=%d", len(result.sources))
    return QueryResult(answer=result.answer, sources=[Source(**source) for source in result.sources])


@app.post("/v1/admin/reindex", dependencies=[Depends(authorize_admin)], tags=["operations"])
async def reindex(service: RAGRetriever = Depends(service_from_request)) -> dict[str, str]:
    logger.info("Admin reindex requested")
    await asyncio.to_thread(service.rebuild_index)
    logger.info("Admin reindex complete")
    return {"status": "reindexed"}


app.mount("/graphql", GraphQLApp(schema=schema, on_get=graphql_console))
