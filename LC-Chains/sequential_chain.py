from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_ollama.chat_models import ChatOllama

model = ChatOllama(
    model="llama3.2:latest"
)

# 1st template 
template1 = PromptTemplate(
    template='Write a detailed topic on {topic}',
    input_variables=['topic']
)

# 2nd Template
template2 = PromptTemplate(
    template='Write a 5 line summary on the following given text \n {text}',
    input_variables=['text']
)

# Create a parser
text_output_parser = StrOutputParser()
# chain = PromptTemplate | LLM Model | Output Parser | Prompt Template | LLM Model | Output Parser | ......
chain = template1 | model | text_output_parser | template2 | model | text_output_parser

response = chain.invoke({"topic":"Machine Learnings"})

print(response)