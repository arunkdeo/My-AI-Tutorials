import json
import logging
import os
import threading
from pathlib import Path
from typing import Any

import faiss
import numpy as np
from langchain_ollama import OllamaEmbeddings

from utils.embedings import EmbeddingPipeline


class FaissKnowledgeStoreManager:
    """Thread-safe FAISS store. Readers never share per-request state."""

    def __init__(self, datastore_location: str | Path, embedding_model: str, base_url: str,
                 chunk_size: int = 1000, chunk_overlap: int = 100):
        self.datastore_location = Path(datastore_location)
        self.datastore_location.mkdir(parents=True, exist_ok=True)
        self.embedding_model = embedding_model
        self.base_url = base_url
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.model = OllamaEmbeddings(base_url=base_url, model=embedding_model)
        self.index: faiss.Index | None = None
        self.metadata: list[dict[str, Any]] = []
        self._disk_signature: tuple[int, int, int, int] | None = None
        self._lock = threading.RLock()
        self.logger = logging.getLogger(__name__)

    @property
    def index_path(self) -> Path:
        return self.datastore_location / "faiss.index"

    @property
    def metadata_path(self) -> Path:
        return self.datastore_location / "metadata.json"

    def exists(self) -> bool:
        return self.index_path.exists() and self.metadata_path.exists()

    def _current_disk_signature(self) -> tuple[int, int, int, int] | None:
        if not self.exists():
            return None
        index_stat, metadata_stat = self.index_path.stat(), self.metadata_path.stat()
        return (index_stat.st_mtime_ns, index_stat.st_size, metadata_stat.st_mtime_ns, metadata_stat.st_size)

    def build_embedding_from_docs(self, documents: list[Any]) -> None:
        if not documents:
            raise ValueError("No documents were loaded; refusing to create an empty vector store.")
        pipeline = EmbeddingPipeline(self.embedding_model, self.base_url, self.chunk_size, self.chunk_overlap)
        chunks = pipeline.chunk_knowledge_document(documents)
        embeddings = pipeline.embed_chunks(chunks)
        metadata = [
            {"text": chunk.page_content, "source": chunk.metadata.get("source", ""),
             "file_name": chunk.metadata.get("file_name", ""), "page": chunk.metadata.get("page")}
            for chunk in chunks
        ]
        new_index = faiss.IndexFlatL2(embeddings.shape[1]); new_index.add(embeddings)
        # Swap a complete new index under the lock, so active API calls see a consistent snapshot.
        with self._lock:
            self._persist(new_index, metadata)
            self.index, self.metadata = new_index, metadata
            self._disk_signature = self._current_disk_signature()
        self.logger.info("Built vector store with %d chunks", len(metadata))

    def add_documents(self, documents: list[Any]) -> int:
        """Atomically append documents without interrupting concurrent reads."""
        if not documents:
            raise ValueError("No documents were loaded from the supplied file.")
        self.logger.info(f'Config checks:\nEmbedding Model:{self.embedding_model}\n Ollama Base URL:{self.base_url}\n Chunk Size:{self.chunk_size} \n Chunk Overlap:{self.chunk_overlap}')
        pipeline = EmbeddingPipeline(self.embedding_model, self.base_url, self.chunk_size, self.chunk_overlap)
        chunks = pipeline.chunk_knowledge_document(documents)
        embeddings = pipeline.embed_chunks(chunks)
        additions = [
            {"text": chunk.page_content, "source": chunk.metadata.get("source", ""),
             "file_name": chunk.metadata.get("file_name", ""), "page": chunk.metadata.get("page")}
            for chunk in chunks
        ]
        with self._lock:
            if self.index is None:
                raise RuntimeError("Vector store has not been initialized.")
            if embeddings.shape[1] != self.index.d:
                raise ValueError("Embedding dimension does not match the existing FAISS index.")
            new_index = faiss.clone_index(self.index)
            new_index.add(embeddings)
            new_metadata = [*self.metadata, *additions]
            self._persist(new_index, new_metadata)
            self.index, self.metadata = new_index, new_metadata
            self._disk_signature = self._current_disk_signature()
        self.logger.info("Added %d chunks; vector store now contains %d chunks", len(additions), len(new_metadata))
        return len(additions)

    def _persist(self, index: faiss.Index, metadata: list[dict[str, Any]]) -> None:
        self.logger.debug("Persisting vector store vectors=%d metadata=%d", index.ntotal, len(metadata))
        index_temp = self.index_path.with_suffix(".index.tmp")
        metadata_temp = self.metadata_path.with_suffix(".json.tmp")
        faiss.write_index(index, str(index_temp))
        metadata_temp.write_text(json.dumps(metadata, ensure_ascii=False), encoding="utf-8")
        os.replace(index_temp, self.index_path)
        os.replace(metadata_temp, self.metadata_path)
        self.logger.debug("Vector-store persistence complete location=%s", self.datastore_location)

    def _load_locked(self) -> None:
        index = faiss.read_index(str(self.index_path))
        metadata = json.loads(self.metadata_path.read_text(encoding="utf-8"))
        if index.ntotal != len(metadata):
            raise ValueError("FAISS index and metadata counts do not match.")
        self.index, self.metadata = index, metadata
        self._disk_signature = self._current_disk_signature()

    def load(self) -> None:
        with self._lock:
            self._load_locked()
        self.logger.info("Loaded vector store with %d chunks", len(self.metadata))

    def refresh_from_disk_if_changed(self) -> None:
        """Adopt a complete index created by a separate ingestion CLI process."""
        with self._lock:
            signature = self._current_disk_signature()
            if signature is None or signature == self._disk_signature:
                return
            try:
                self._load_locked()
                self.logger.info("Reloaded vector store updated by another process")
            except (OSError, ValueError, json.JSONDecodeError):
                # The CLI may be between its two file replacements. Keep the last good in-memory index.
                self.logger.warning("Detected an incomplete external vector-store update; retaining current index")

    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> list[dict[str, Any]]:
        with self._lock:
            if self.index is None:
                raise RuntimeError("Vector store has not been initialized.")
            limit = min(top_k, self.index.ntotal)
            if limit == 0:
                self.logger.info("Vector-store search skipped because index is empty")
                return []
            distances, indices = self.index.search(query_embedding, limit)
            results = [
                {"index": int(idx), "distance": float(distance), "metadata": self.metadata[int(idx)]}
                for idx, distance in zip(indices[0], distances[0]) if idx >= 0
            ]
            self.logger.info("Vector-store search complete requested_top_k=%d returned=%d", top_k, len(results))
            return results

    def query(self, query_text: str, top_k: int = 5) -> list[dict[str, Any]]:
        self.refresh_from_disk_if_changed()
        self.logger.debug("Creating embedding for retrieval query (query_chars=%d)", len(query_text))
        query_embedding = np.asarray([self.model.embed_query(query_text)], dtype=np.float32)
        return self.search(query_embedding, top_k=top_k)
