from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import (
ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
)
from langchain_community.vectorstores import FAISS
from youtube.transcripts import fetch_youtube_video_transcript


def split_text_into_documents(transcript: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> list:
    """
    Splits the input text into chunks of specified size with overlap.

    Args:
        transcript (str): The input transcript to be split.
        chunk_size (int): The maximum size of each chunk.
        chunk_overlap (int): The number of overlapping characters between chunks.

    Returns:
        list: A list of text chunks.
    """
    print(f'Splitting transcript into chunked Docs with chunk_size: {chunk_size} and chunk_overlap: {chunk_overlap}')
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len
    )
    return text_splitter.create_documents([transcript])

def create_faiss_index_from_docs(documents: list) :
    """
    Creates a FAISS index from the provided documents using Google Generative AI embeddings.

    Returns:
        FAISS: A FAISS index containing the embeddings of the documents.
    """    
    print('Initializing Embeddings....')
    # Initialize the Google Generative AI embeddings
    embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-2"
    )
    print(f'Creating FAISS index from {len(documents)} documents')
    # Create a FAISS index from the documents
    faiss_index_store = FAISS.from_documents(documents, embeddings)
    
    return faiss_index_store


def vectore_store_retriever(video_id: str):
    # Fetch the video transcript
    transcript = fetch_youtube_video_transcript(video_id)
    
    # Split the transcript into documents
    documents = split_text_into_documents(transcript)
    print(f'Splitted docs size {len(documents)}')

    # Create a FAISS index from the documents
    faiss_index = create_faiss_index_from_docs(documents)

    print(f'Building retriever from FAISS index for video_id: {video_id}')

    retriever =faiss_index.as_retriever(
        search_type="mmr",
        search_kwargs={"k": 3, "fetch_k": 20, "lambda_mult": 0.5}
    )
    return retriever

"""
if __name__ == "__main__":
    video_id = "O61gbmYZJmE"  # Replace with the actual YouTube video ID
    transcript = fetch_youtube_video_transcript(video_id)
    print(transcript)
    chunks = split_text_into_documents(transcript)
    print(f'Splitted docs size {len(chunks)}')"
"""