import os
import faiss
import logging
import pickle
import numpy as np
from typing import List, Any
from langchain_ollama import OllamaEmbeddings
from utils.embedings import EmbeddingPipeline


class FaissKnowledgeStoreManager:

    def __init__(self, datastore_location: str, embedding_model: str='nomic-embed-text:latest', chunk_size: int = 1000, chunk_overlap: int = 100):
        self.datastore_location = datastore_location;
        os.makedirs(self.datastore_location, exist_ok=True)        
        self.embedding_model = embedding_model
        self.model = OllamaEmbeddings(
                    base_url="http://127.0.0.1:11434",
                    model="nomic-embed-text"
                )
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.index = None
        self.metadata = []
        self.logger = logging.getLogger('FaissKnowledgeStoreManager')
        self.logger.info(f'Embedding model : {embedding_model} loaded')


    def build_embedding_from_docs(self, documents: List[Any]):
        self.logger.info(f'Building Vector Store from : {len(documents)} raw documents...')
        embedding_pipeline = EmbeddingPipeline(model_name=self.embedding_model, chunk_size=self.chunk_size, chunk_overlap=self.chunk_overlap)
        chunks = embedding_pipeline.chunk_knowledge_document(documents)
        embeddings = embedding_pipeline.embed_chunks(chunks=chunks)
        self.logger.info(f"build_embedding_from_docs: embeddings shape before np.array: {embeddings.shape}")
        embeddings_array = np.array(embeddings).astype('float32')
        self.logger.info(f"build_embedding_from_docs: embeddings shape after np.array: {embeddings_array.shape}")
        metadatas = [{"text": chunk.page_content} for chunk in chunks]
        self.add_embeddings(embeddings_array, metadatas)
        self.save()


    def add_embeddings(self, embeddings: np.ndarray, metadatas: List[Any] = None):
        dim = embeddings.shape[1]
        if self.index is None:
            self.index = faiss.IndexFlatL2(dim)

        self.index.add(embeddings)
        if metadatas:
            self.metadata.extend(metadatas)

        self.logger.info(f'Added : {embeddings.shape[0]} vector to Faiss index')


    def save(self):
        faiss_path = os.path.join(self.datastore_location, "faiss.index")
        meta_path = os.path.join(self.datastore_location, "metadata.pkl")
        faiss.write_index(self.index, faiss_path)

        with open(meta_path, "wb") as f:
            pickle.dump(self.metadata, f)

        self.logger.info(f'Saved Faiss Index and metadata to: {self.datastore_location}')


    def load(self):
        faiss_path = os.path.join(self.datastore_location, "faiss.index")
        meta_path = os.path.join(self.datastore_location, "metadata.pkl")
        self.index = faiss.read_index(faiss_path)

        with open(meta_path, "rb") as f:
            self.metadata = pickle.load(f)
        self.logger.info(f'Loaded Faiss index and metadata from {self.datastore_location}')


    def search(self, query_embedding: np.ndarray, top_k: int= 5):
        D, I = self.index.search(query_embedding, top_k)
        results = []
        for idx, dist in zip(I[0], D[0]):
            meta = self.metadata[idx] if idx < len(self.metadata) else None
            results.append({"index": idx, "distance": dist, "metadata": meta})

        return results


    def query(self, query_text: str, top_k: int=5):
        self.logger.info(f'Querying Faiss Vector Store for: "{query_text}"')
        query_embedding = self.model.embed_query(query_text)
        return self.search(query_embedding=np.array([query_embedding]).astype('float32'))