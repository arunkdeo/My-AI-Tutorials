import json
from langchain_ollama import ChatOllama

json_schema = {
    "title": "Movie",
    "description": "A movie with details",
    "type": "object",
    "properties": {
        "title": {
            "type": "string",
            "description": "The title of the movie"
        },
        "year": {
            "type": "integer",
            "description": "The year the movie was released"
        },
        "director": {
            "type": "string",
            "description": "The director of the movie"
        },
        "rating": {
            "type": "number",
            "description": "The movie's rating out of 10"
        },
        "details": {
            "type": "string",
            "description": "Some details about the movie in one paragraph."
        },        
        "gener": {
            "type": "string",
            "description": "What category or gener of the movie."
        }
    },
    "required": ["title", "year", "director", "rating", "details","gener"]
}

model = ChatOllama(model="llama3.2", temperature=0.3)
model_with_structure = model.with_structured_output(json_schema, method="json_schema")

response = model_with_structure.invoke("Tell me about the movie Avengers")

print(f'Raw JSON Output: {response}')
json_string = json.dumps(response)
parsed_data = json.loads(json_string)

print(f'Title: {parsed_data["title"]}')  
print(f'Release year: {parsed_data["year"]}')
print(f'Director: {parsed_data["director"]}')
print(f'Description: {parsed_data["details"]}')
print(f'Rating: {parsed_data["rating"]}')
print(f'Gener: {parsed_data["gener"]}')
