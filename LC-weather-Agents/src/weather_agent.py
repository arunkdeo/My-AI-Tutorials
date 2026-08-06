import os
from langchain.agents import create_agent
from langchain_ollama import ChatOllama

CHAT_MODEL = "llama3.2:latest"

def get_city_weather(city: str) -> str:   
    """Get the current weather for a given city."""
    return f"The current weather in {city} is sunny with a temperature of 25°C."


ollama_model = ChatOllama(
            base_url="http://localhost:11434",
            model=CHAT_MODEL, 
            temperature=0.3) 

agent = create_agent(
    model=ollama_model,    
    tools=[get_city_weather],
    system_prompt="You are a weather information agent that provide weather details of a given {city}"
)

response = agent.invoke({"messages": [{"role": "user", "content": "What is the weather in Pune?"}]})
answer = response['messages'][-1].content
print(answer)
