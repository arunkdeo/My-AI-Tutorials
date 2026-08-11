import os
from typing import List, Dict, Any
import pandas as pd

from langchain_core.documents import Document

print("Setup complete. Ready to load documents.")

# Document Structure in Langchain:
# A Document is a simple data structure that contains page_content and metadata.
doc = Document(
    page_content="This is the content of the document.",
    metadata={
        "source": "example.txt",
        "author": "Arun Deo",
        "date": "2026-08-04",
        "page": 1,
        "total_pages": 1,
        "tags": ["example", "test"],}
)

print("Document structure created:\n")
print(f'DocType:{type(doc)}')
print(f'Content: {doc.page_content}')
print(f'Metadata: {doc.metadata}')