import os
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
    CharacterTextSplitter,
)

from langchain_core.documents import Document
from langchain_community.document_loaders import DirectoryLoader, TextLoader

# Chunking is the process of breaking down large documents into smaller, manageable pieces for easier processing and analysis. 
# In Langchain, chunking can be performed using various text splitters, such as RecursiveCharacterTextSplitter, CharacterTextSplitter, and TokenTextSplitter.
# It is required to support LLM context window limitations and improve the efficiency of information retrieval and processing.

doc_dir = os.getcwd()  # Get the current working directory
# Read all the text files from directory

directory_loader = DirectoryLoader(
    doc_dir, 
    glob="**/*.txt", 
    loader_cls=TextLoader, 
    loader_kwargs={"encoding": "utf-8"},
    show_progress=True,    
)

documents = directory_loader.load()
print(documents)
for doc in documents:
    text = doc.page_content
    # Use CharacterTextSplitter to split the text into chunks
    text_splitter = CharacterTextSplitter(
        separator="\n",  # Use newline as the separator for splitting
        chunk_size=500,  # Set the desired chunk size
        chunk_overlap=50,  # Set the desired overlap between chunks
        length_function=len,  # Use the built-in len function to measure text length
    )
    chunks = text_splitter.split_text(text)
    print(f'Length of chunks: {len(chunks)}')


# RecursiveCharacterTextSplitter is a more advanced text splitter that recursively splits the text into smaller chunks based on the specified chunk size and overlap. 
# It can handle complex text structures and is useful for processing large documents with nested content.
for doc in documents:
    text = doc.page_content
    recursive_splitter = RecursiveCharacterTextSplitter(       
        chunk_size=1000,  # Set the desired chunk size
        chunk_overlap=100,  # Set the desired overlap between chunks
        separators=["\n", " ", ""],  # Specify the separators for splitting
        length_function=len,  # Use the built-in len function to measure text length
    )
    recursive_chunks = recursive_splitter.split_text(text)
    print(f'Length of recursive chunks: {len(recursive_chunks)}')    