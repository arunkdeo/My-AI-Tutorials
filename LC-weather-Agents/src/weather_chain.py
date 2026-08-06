from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import tool
from langchain_ollama import ChatOllama

@tool
def get_weather_update(city: str) -> str:
    """Get the current weather for a given city."""
    return f"The current weather in {city} is 25°C."

ollama = ChatOllama(base_url="http://localhost:11434", model="llama3.2", temperature=0.3)
llm_with_tools = ollama.bind_tools([get_weather_update])

# Step 1: Initial user query
user_query = "How is the weather of Pune?"
first_response = llm_with_tools.invoke(user_query)

# Step 2: Execute tool locally
tool_call = first_response.tool_calls[0]
tool_result = get_weather_update.invoke(tool_call["args"])

# Step 3: Second call to feed results back into LLM
messages = [
    ("user", user_query),
    first_response,
    ToolMessage(content=str(tool_result), tool_call_id=tool_call["id"])
]

final_response = llm_with_tools.invoke(messages)
print(final_response.content)