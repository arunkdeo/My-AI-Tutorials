from typing import List, Any
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
import numpy as np
import logging


class EmbeddingPipeline:      
    """
        Define Constructor with all required parameters.
    """
    def __init__(self, model_name: str = 'nomic-embed-text:latest', chunk_size: int= 1000, chunk_overlap: int = 100):
        self.model = OllamaEmbeddings(
                    base_url="http://127.0.0.1:11434",
                    model="nomic-embed-text"
                )
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.logger = logging.getLogger('EmbeddingPipeline') 
        self.logger.info(f'Loaded embedding model: {model_name}')


    def chunk_knowledge_document(self, documents: List[Any])-> List[Any]:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size = self.chunk_size,
            chunk_overlap = self.chunk_overlap,
            length_function = len,
            separators=['\n\n', '\n', ' ', ''],
        )
        chunks = splitter.split_documents(documents)
        self.logger.info(f'Splited {len(documents)} docs into chunks: {len(chunks)}')
        self.logger.info(f'Chunking completed with size: {len(chunks)}')
        return chunks


    def embed_chunks(self, chunks: List[Any]) -> np.ndarray:
        texts = [chunk.page_content for chunk in chunks]
        self.logger.info(f"embed_chunks: Number of chunks: {len(chunks)}, Number of texts: {len(texts)}")
        if len(texts) > 0:
            self.logger.info(f"embed_chunks: First text sample: {texts[0][:100]}")
        self.logger.debug(f'Generating embeddings for {len(texts)} chunks...')
        
        embeddings = self.model.embed_documents(texts=texts)
        self.logger.info(f"embeddings type: {type(embeddings)}, length: {len(embeddings)}")
        
        embeddings = np.array(embeddings)
        self.logger.info(f"After np.array - shape: {embeddings.shape}, dtype: {embeddings.dtype}")        
        return embeddings