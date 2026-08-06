"""
Langchain example with Langchain Expression Language
"""
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_ollama import ChatOllama

# Create a Chat Prompt Template
prompt = ChatPromptTemplate.from_template(
    "Context: {weather_data}\nQuestion: {question}\nAnswer:"
)
# Create a Chat LLM 
ollama = ChatOllama(base_url="http://localhost:11434", model="llama3.2")

def get_weather_update(city: str)-> str:
    """Get the current weather for a given city."""
    return f"The current weather in {city} with 25*C."

def get_weather(inputs: dict) -> str:
    # Extracts the question/city and runs your python function directly
    return get_weather_update(city="Pune") 

chain = (
    {"weather_data": get_weather, "question": RunnablePassthrough()}
    | prompt
    | ollama
    | StrOutputParser()
)

print(chain.invoke("How is the weather of Pune?"))