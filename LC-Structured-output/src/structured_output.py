import os
from langchain_google_genai import ChatGoogleGenerativeAI
from schema.pydantic_schema import MoveInfo

os.environ["GOOGLE_API_KEY"] = "<REPLACE WITH KEY>"
gemini_chat_model = ChatGoogleGenerativeAI(model="gemini-3.6-flash")
gemini_structured_model = gemini_chat_model.with_structured_output(MoveInfo)

messages = [("user", "Tell me about movie Mughal-E-Azam")]
response = gemini_structured_model.invoke(messages)

print(f"Title: {response.title} ({response.year})")
print(f"Movie Details: ${response.details}\n")
print(f"Plot: {response.plot}\n")
print(f"Director: {response.director}")
print(f"Ratings: {response.rating}")
print(f'Released Year: {response.year}')
print(f'Earning: {response.earning} M')

"""
Method parameter: Some providers support different methods for structured output:
'json_schema': Uses dedicated structured output features offered by the provider.
'function_calling': Derives structured output by forcing a tool call that follows the given schema.
'json_mode': A precursor to 'json_schema' offered by some providers. Generates valid JSON, but the schema must be described in the prompt.
Include raw: Set include_raw=True to get both the parsed output and the raw AI message.
Validation: Pydantic models provide automatic validation. TypedDict and JSON Schema require manual validation.
"""