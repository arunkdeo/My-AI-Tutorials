from langchain_google_genai import GoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import (
    RunnablePassthrough, 
    RunnableParallel,
    RunnableLambda
    )
from langchain_core.output_parsers import StrOutputParser
from store.faiss_store import vectore_store_retriever
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

prompt = PromptTemplate(
    template="You are a helpful assistant. " \
    "Answer ONLY from the provided transcript context. " \
    "If the context is insufficient, just say you don't know.\n\n{context}\nQuestion: {question}",
    input_variables=["context", "question"],
)

model = GoogleGenerativeAI(model="gemini-3.7-flash",)

def build_context_with_retieved_docs(documents):
    context_text = "\n\n".join([doc.page_content for doc in documents])
    return context_text

def build_chain(video_id: str):
    retriever = vectore_store_retriever(video_id)
    parallel_chain = RunnableParallel({
            'context' : retriever | RunnableLambda(build_context_with_retieved_docs),
            'question': RunnablePassthrough()
        })
    main_chain = parallel_chain | prompt | model | StrOutputParser()
    return main_chain


def fetch_answer(video_id: str, question: str) -> str:
    chain = build_chain(video_id)
    response = chain.invoke(question)
    # Generate answer using the model and prompt
    print("Answer:", response)
    return response
"""
if __name__ == "__main__":
    video_id = "O61gbmYZJmE"  # Replace with the actual YouTube video ID
    chain = build_chain(video_id)
    response = chain.invoke('Can you summarize the video')
    # Generate answer using the model and prompt
    print("Answer:", response)

"""
