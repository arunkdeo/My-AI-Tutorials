from typing import Any
import logging
import numpy as np
from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


class EmbeddingPipeline:
    def __init__(self, model_name: str, base_url: str, chunk_size: int, chunk_overlap: int):
        self.model = OllamaEmbeddings(base_url=base_url, model=model_name)
        self.model_name = model_name
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.logger = logging.getLogger(__name__)

    def chunk_knowledge_document(self, documents: list[Any]) -> list[Any]:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""],
        )
        chunks = splitter.split_documents(documents)
        self.logger.info("Split %d documents into %d chunks", len(documents), len(chunks))
        return chunks

    def embed_chunks(self, chunks: list[Any]) -> np.ndarray:
        if not chunks:
            raise ValueError("Cannot embed an empty document collection.")
        self.logger.info("Generating embeddings for %d chunks using model=%s", len(chunks), self.model_name)
        embeddings = self.model.embed_documents([chunk.page_content for chunk in chunks])
        result = np.asarray(embeddings, dtype=np.float32)
        self.logger.info("Embedding generation complete vectors=%d dimensions=%d", result.shape[0], result.shape[1])
        return result
