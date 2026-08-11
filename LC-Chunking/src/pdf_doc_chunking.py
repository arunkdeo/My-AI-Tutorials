import os
from typing import List, Dict, Any
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
)
# PDF Loader library
from langchain_community.document_loaders import(
    PyPDFLoader,
    PyMuPDFLoader,
    UnstructuredPDFLoader,
)

# PyPDFLoader is a document loader that uses the PyPDF2 library to load PDF documents. It can extract text from PDF files and create Document objects for further processing.
print("PyPDFLoader Example:")

try:
    pdf_loader = PyPDFLoader("machine-learning.pdf")  # Load the PDF document
    pdf_documents = pdf_loader.load()  # Load the document into a list of Document objects
    print(f'Number of documents loaded: {len(pdf_documents)}')
    print(f'First document content: {pdf_documents[0].page_content[:500]}')  # Print the first 500 characters of the first document
    print(f'First document metadata: {pdf_documents[0].metadata}')  # Print the metadata of the first document
except Exception as e:
    print(f'Error loading PDF document: {e}')

# PyMuPDFLoader is a document loader that uses the PyMuPDF library to load PDF documents. It can extract text and images from PDF files and create Document objects for further processing.

print("\n\n\nPyMuPDFLoader Example:")
print("--------------------------------------------------------")

try:
    pdf_loader = PyMuPDFLoader("machine-learning.pdf")  # Load the PDF document
    pdf_documents = pdf_loader.load()  # Load the document into a list of Document objects
    print(f'Number of documents loaded: {len(pdf_documents)}')
    print(f'First document content: {pdf_documents[0].page_content[:500]}')  # Print the first 500 characters of the first document
    print(f'First document metadata: {pdf_documents[0].metadata}')  # Print the metadata of the first document
except Exception as e:
    print(f'Error loading PDF document: {e}')
