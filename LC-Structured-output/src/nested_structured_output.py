import os
from langchain_google_genai import ChatGoogleGenerativeAI
# 1. Import structured data schemas
from schema.pydantic_schema import MovieDetails

# 2. Setup environment variables correctly
os.environ["GOOGLE_API_KEY"] = "<REPLACE WITH KEY>"

llm = ChatGoogleGenerativeAI(model="gemini-3.6-flash")
# 3. Initialize and bind structured output
structured_llm = llm.with_structured_output(MovieDetails)

# 4. Invoke with correct message formatting
messages = [("user", "Tell me about the movie Avengers")]
response = structured_llm.invoke(messages)

# 5. Output results
print(f"Title: {response.title} ({response.year})")
print(f"Budget: ${response.budget}M")
print(f"Plot: {response.plot}\n")
print(f"Director: {response.director}")
print(f"Ratings: {response.rating}\n")

print("Cast Members:")
for actor in response.casts:
    print(f"- {actor.actor_name} as {actor.role}")
