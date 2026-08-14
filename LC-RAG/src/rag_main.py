"""RAG service and optional local CLI."""
import logging
import threading
from dataclasses import dataclass
from typing import Any

from langchain_ollama import ChatOllama
from filelock import FileLock

from config import Settings
from logging_setup import setup_logging
from knowledge.builder.knowledge_builder import (
    load_knowledge_file, 
    load_pdf_knowledge, 
    load_text_knowledge
    )
from knowledge.knowledge_store import FaissKnowledgeStoreManager
from security import InputGuard, build_rag_prompt


@dataclass(frozen=True)
class RAGResponse:
    answer: str
    sources: list[dict[str, Any]]


class RAGRetriever:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.logger = logging.getLogger(__name__)
        self.guard = InputGuard(settings.max_query_chars)
        self._rebuild_lock = threading.Lock()
        self.faiss_store = FaissKnowledgeStoreManager(
            settings.vector_store_dir, settings.embedding_model, settings.ollama_base_url,
            settings.chunk_size, settings.chunk_overlap,
        )
        self._process_ingestion_lock = FileLock(str(settings.vector_store_dir / "ingestion.lock"), timeout=300)
        if self.faiss_store.exists():
            self.logger.info("Existing vector store found; loading from %s", settings.vector_store_dir)
            self.faiss_store.load()
        else:
            self.logger.info("No vector store found; building initial index")
            self.rebuild_index()
        self.llm = ChatOllama(base_url=settings.ollama_base_url, model=settings.llm_model)
        self.logger.info("RAG service initialized embedding_model=%s llm_model=%s", settings.embedding_model, settings.llm_model)

    def rebuild_index(self) -> None:
        # Avoid wasteful simultaneous rebuilds. Queries continue against the prior complete index.
        with self._rebuild_lock, self._process_ingestion_lock:
            self.logger.info("Starting full knowledge-base index rebuild")
            documents = load_text_knowledge(self.settings.text_dir)
            documents.extend(load_pdf_knowledge(self.settings.pdf_dir))
            self.faiss_store.build_embedding_from_docs(documents)
            self.logger.info("Full knowledge-base index rebuild complete documents=%d", len(documents))

    def add_knowledge_file(self, file_type: str, file_location: str) -> int:
        """Add an explicitly requested file to the active vector store."""
        with self._rebuild_lock, self._process_ingestion_lock:
            self.logger.info("Starting incremental ingestion file_type=%s", file_type.upper())
            documents = load_knowledge_file(file_location, file_type)
            self.logger.info(f'Received : {len(documents)} to ingest into dataset.')
            chunks_added = self.faiss_store.add_documents(documents)
            self.logger.info("Incremental ingestion complete documents=%d chunks=%d", len(documents), chunks_added)
            return chunks_added

    def retrieve_and_summarize(self, user_query: str, top_k: int | None = None) -> RAGResponse:
        query = self.guard.validate(user_query)
        self.logger.info("Retrieving context for guarded query (query_chars=%d)", len(query))
        results = self.faiss_store.query(query, top_k=top_k or self.settings.default_top_k)
        if not results:
            self.logger.info("No retrieval results found")
            return RAGResponse("I don't know based on the provided knowledge base.", [])
        context_parts: list[str] = []
        used_sources: list[dict[str, Any]] = []
        remaining = self.settings.max_context_chars
        for result in results:
            text = result["metadata"]["text"][:remaining]
            if not text:
                break
            context_parts.append(text)
            remaining -= len(text)
            metadata = result["metadata"]
            # Do not expose absolute server filesystem paths through the public API.
            used_sources.append({"file_name": metadata.get("file_name", ""), "page": metadata.get("page"),
                                 "distance": result["distance"]})
            if remaining <= 0:
                break
        response = self.llm.invoke(build_rag_prompt(query, "\n\n---\n\n".join(context_parts)))
        self.logger.info("Generated grounded response sources=%d context_chars=%d", len(used_sources),
                         self.settings.max_context_chars - remaining)
        return RAGResponse(str(response.content), used_sources)


if __name__ == "__main__":
    setup_logging()
    service = RAGRetriever(Settings())
    while (query := input("Query (or 'exit'): ").strip()).lower() not in {"exit", "bye"}:
        try:
            print("\n", service.retrieve_and_summarize(query).answer)
        except Exception as exc:
            print(f"Request failed: {exc}")
