import os
import sys
from pathlib import Path
import logging.config
import yaml
from langchain_ollama.chat_models import ChatOllama
from knowledge.knowledge_store import FaissKnowledgeStoreManager
from knowledge.builder.knowledge_builder import (
    load_text_knowledge,
    load_pdf_knowledge,    
)
from utils.embedings import EmbeddingPipeline


# Adds the 'src' directory to the system path
# sys.path.append(str(Path(__file__).resolve().parent / "src"))


def setup_logging():
    config_path = Path("LC-RAG/config/logging_config.yaml").resolve()
    print(f"looger: {config_path}")
    # Ensure log directory exists so RotatingFileHandler doesn't fail
    os.makedirs("../logs", exist_ok=True)

    if os.path.exists(config_path):
        with open(config_path, "r") as f:
            config = yaml.safe_load(f)
        logging.config.dictConfig(config)
    else:
        logging.basicConfig(level=logging.INFO)
        logging.warning(f"Config file '{config_path}' not found. Fallback to basicConfig.")

# Call once at application entry point
setup_logging()

class RAGRetriever:
    def __init__(self, datastore_location: str, embedding_model: str= 'nomic-embed-text:latest', llm_model: str='llama3.2:latest'):
        self.faiss_store = FaissKnowledgeStoreManager(datastore_location=datastore_location, embedding_model=embedding_model)
        self.logger = logging.getLogger('RAGRetriever')
        # Load or build vectorstore
        faiss_path = os.path.join(datastore_location, "faiss.index")
        meta_path = os.path.join(datastore_location, "metadata.pkl")
        
        if not (os.path.exists(faiss_path) and os.path.exists(meta_path)):
            documents = []
            docs = load_text_knowledge("LC-RAG/knowledge_base/text") # Make sure text docs are present at this location and reachable
            documents.extend(docs)
            docs = load_pdf_knowledge("LC-RAG/knowledge_base/pdfs") # Make sure PDF docs are present at this location and reachable
            documents.extend(docs)
            # Other type of File or Database based Knowledge base can be added here.
            self.faiss_store.build_embedding_from_docs(documents)            
        else:
            self.faiss_store.load()
        
        self.llm = ChatOllama(model=llm_model)
        self.logger.info(f"Ollama LLM initialized: {llm_model}")

    def retrieve_and_summarize(self, user_query:str, top_k: int=5):
        results = self.faiss_store.query(user_query, top_k=top_k);
        texts = [r["metadata"].get("text", "") for r in results if r["metadata"]]
        context = "\n\n".join(texts)
        if not context:
            return "No relevant documents found. Please check if file knowledge base path is correctly configured."
        prompt = f"""Summarize the following context for the query: '{user_query}'\n\nContext:\n{context}\n\nSummary:"""
        response = self.llm.invoke([prompt])
        return response.content

if __name__ == "__main__":
    # RUN THIS APP FROM >python LC-RAG\src\rag_main.py
    rag_search = RAGRetriever("faiss-database")
        
    while True:
        query = input("\n\nType your query here (Type Exit/bye to quite):")
        if query.lower() in ['exit', 'bye']:
            break;
        summary = rag_search.retrieve_and_summarize(query, top_k=3)
        print("\n\nSummary:", summary)
