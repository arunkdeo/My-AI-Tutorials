from dataclasses import dataclass
from langchain_ollama import ChatOllama
from langchain.agents import create_agent

@dataclass
class ContactInfo :
    name: str
    email: str
    phone: str

model = ChatOllama(model='llama3.2', temperature=0.3)

ollama_agent = create_agent(
    model= model,
    response_format=ContactInfo,
)

# Pass a dictionary mapping to your GraphState key
message = (
    {"messages": [("user", "Parse contact Radheshyam, radheshyam@email.com, +91-(1111) 343 434")]}
)
response = ollama_agent.invoke(message)
print(f'Raw Output: {response}\n')
contact = response['structured_response']
print(f'Parsed Output\n')
print(f"Name: {contact.name}")
print(f"Email: {contact.email}")
print(f"Phone: {contact.phone}")
