import os
#from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_ollama import ChatOllama
from schema.typedict_schema import MovieDict

os.environ["GOOGLE_API_KEY"] = "<REPLACE WITH KEY>"

#gemini_chat_model = ChatGoogleGenerativeAI(model="gemini-3.6-flash")
gemini_chat_model = ChatOllama(model="llama3.2")
gemini_structured_model = gemini_chat_model.with_structured_output(MovieDict)

response = gemini_structured_model.invoke("Tell me about the movie Avengers")

print('Movie details:\n')
print(f'Response: {response}\n\n')
print(f"Title: {response['title']}")
print(f"Release year: {response['year']}")
print(f"Director: {response['director']}")
print(f"Critics Ratings: {response['rating']}")
print(f"Description: {response['description']}")
