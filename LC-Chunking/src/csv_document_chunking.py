import os
from langchain_core import documents
from langchain_core import documents
import pandas as pd
from langchain_core.documents import Document

from langchain_text_splitters import (
    CharacterTextSplitter,    
)
from langchain_community.document_loaders import CSVLoader
from typing import List

csv_data = pd.read_csv("my_csv.csv")  # Load the CSV file into a DataFrame
print(csv_data.head())  # Print the first few rows of the DataFrame

csv_loader = CSVLoader(file_path="my_csv.csv",
                       encoding="utf-8",
                       csv_args={"delimiter": ",", "quotechar": '"'},
                       )
csv_documents = csv_loader.load()

for i, doc in enumerate(csv_documents):
    text = doc.page_content
    # Use CharacterTextSplitter to split the text into chunks
    text_splitter = CharacterTextSplitter(
        separator="\n",  # Use newline as the separator for splitting
        chunk_size=500,  # Set the desired chunk size
        chunk_overlap=50,  # Set the desired overlap between chunks
        length_function=len,  # Use the built-in len function to measure text length
    )
    chunks = text_splitter.split_text(text)
    print(f'Document {i} - Length of chunks: {len(chunks)}')

    for j, chunk in enumerate(chunks):
        print(f'Document {i} - Chunk {j}: {chunk[:100]}...')  # Print the first 100 characters of each chunk

# Custom Chunking of CSV data 

def process_csv_data(file_path: str)-> List[Document]:

    csv_data = pd.read_csv(file_path)  # Load the CSV file into a DataFrame
    documents = []
    for index, row in csv_data.iterrows():
        page_content = f""" Product Information: 
        Product Name: {row['product_name']}
        Category: {row['category']}
        Price: {row['price']}
        """
        doc = Document(page_content=page_content, 
                        metadata={
                        "source": file_path,
                        "row_index": index,
                        "product_name": row['product_name'],
                        "category": row['category']
                        }
                    )
        # Create a Document object for each row
        documents.append( doc)
    return documents

if __name__ == "__main__":
    file_path = "products.csv"
    documents = process_csv_data(file_path)
    for i, doc in enumerate(documents):
        print(f'Document {i} - Content: {doc.page_content[:100]}...')  # Print the first 100 characters of each document
        print(f'Document {i} - Metadata: {doc.metadata}')