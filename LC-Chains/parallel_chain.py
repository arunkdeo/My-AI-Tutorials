from langchain_google_genai.chat_models import ChatGoogleGenerativeAI
from langchain_ollama.chat_models import ChatOllama
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableParallel
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

load_dotenv()

ollama_model = ChatOllama(
    model='llama3.2:latest'
)
gemini_model = ChatGoogleGenerativeAI(
     model='gemini-3.6-flash',
)

notes_template = PromptTemplate(
    template='Write a 15 lines of scientefic details about topic: {topic}',
    input_variables=['topic']
)

quiz_template = PromptTemplate(
    template='Generate 5 short questions answer for topic: {topic}',
    input_variables=['topic']
)

merge_template = PromptTemplate(
    template='Merge the provided notes and quiz into a single document \n Notes : {notes} and Quiz: {quiz}',
    input_variables=['notes', 'quiz']
)

parser = StrOutputParser()

parallel_chain = RunnableParallel({
    'notes': notes_template | gemini_model | parser,
    'quiz': quiz_template | ollama_model | parser
})

merge_chain = merge_template | ollama_model | parser

final_chain = parallel_chain | merge_chain | parser

response = final_chain.invoke({'topic':'Machine Learning'})

print(f'\nResponse: {response}')
