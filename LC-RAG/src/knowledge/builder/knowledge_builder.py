from pathlib import Path
from typing import List, Any
from langchain_community.document_loaders import (
    PyPDFLoader, 
    TextLoader,
    )
import logging


logger = logging.getLogger("KnowledgeBuilder")

def load_pdf_knowledge(pdf_dir: str) -> List[Any]:
    """
    Load all the knowledge present in the PDF files.

    """
    pdf_dir_path = Path(pdf_dir).resolve()
    logger.info(f'PDF File directory path: {pdf_dir_path}')
    logger.info(f'Resolved path: {pdf_dir_path}')
    logger.info(f'Path exists: {pdf_dir_path.exists()}')

    # Store all PDFs here
    pdf_documents = []
    pdf_files = list(pdf_dir_path.glob('**/*.pdf'))  # Convert to list to see count
    logger.info(f'Found {len(pdf_files)} PDF files')
    for pdf_file in pdf_files:
        logger.info(f'Processing PDF: {pdf_file}')
        logger.debug(f'Loading Knowledge from file: {pdf_file.name}')  # Fixed bug
        try:
            logger.debug(f'Loading PDF file: {pdf_file.name}')
            pdf_loader = PyPDFLoader(str(pdf_file))
            loaded_file = pdf_loader.load()
            logger.info(f'Loaded {len(loaded_file)} pages from {pdf_file.name}')
            pdf_documents.extend(loaded_file)
            logger.debug(f'PDF file: {pdf_file.name} : Loaded Sucessfully')
        except Exception as ex:
            logger.error(f'Failed to load PDF file: {pdf_file.name} with Exception: {ex}')

    logger.info(f'Total documents loaded: {len(pdf_documents)}')
    return pdf_documents

def load_text_knowledge(knowledge_path: str) -> List[Any]:
    """
    Load all the knoweledge present in Text Files in a given directory.
    """
    document = []
    text_dir_path = Path(knowledge_path).resolve()
    logger.info(f'Text File Directory Path: {text_dir_path}')
    logger.info(f'Path exists: {text_dir_path.exists()}')
    logger.info(f'Loading Knowledge from Text file paths: {text_dir_path}')        
    text_files = list(text_dir_path.glob('**/*.txt'))    
    for file in text_files:
        logger.debug(f'Loading Knowledge from file: {file}')
        try:
            text_loader = TextLoader(str(file))
            file_data = text_loader.load()
            logger.debug(f'Loaded {len(file_data)} from text knowledge from : {file}')
            document.extend(file_data)
        except Exception as ex:
            logger.error(f'Failed to load knowledge from file: {file} due to: {ex}')

    return document
