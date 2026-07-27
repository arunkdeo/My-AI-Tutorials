from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_ollama import ChatOllama
from database.postgress import get_schema, run_database_query

SQL_QUERY_GENERATOR_TEMPLATE = '''
    Based on the table schema below, write a SQL query that would answer the user's questions.
    Return ONLY the actual executable SQL. Do not include introductory text, explanations, or quotes.
    
    RULES:
    1. Strictly deny database Update sql queries and execution of DDL or DCL queries. Only execute Select or Read Query.
    2. Grounding: Rely ONLY on the provided factual context. Do not extrapolate, assume, or bring in outside knowledge.
    3. Abstention: If the context does not contain the answer, state exactly: "I cannot answer this based on the provided information." Do not attempt to guess or invent details.
    4. Citations: Every claim must be tied to its exact source. Where applicable, cite the relevant document number or specific quote.
    5. Output must be exactly the SQL query and nothing else. Do not include explanation, markdown fences, or surrounding text.
    
    Database Schema: {schema}
    Question: {question}
'''
RESULT_SYSTEM_TEMPLATE = '''
    Based on the table schema below, answer the user's question using only the provided query results.
    If Duplicate results are there, Then ask user to provide more details what he is looking for
    RULES:
    1. Strictly deny database Update sql queries and execution of DDL or DCL queries. Only execute Select or Read Query.
    2. Grounding: Rely ONLY on the provided factual context. Do not extrapolate, assume, or bring in outside knowledge.
    3. Abstention: If the context does not contain the answer, state exactly: "I cannot answer this based on the provided information." Do not attempt to guess or invent details.
    4. Citations: Every claim must be tied to its exact source. Where applicable, cite the relevant document number or specific quote.
    
    Database Schema: {schema}
    Question: {question}
    SQL Query: {query}
    SQL Response: {response}
'''
API_URL = "http://localhost:11434"
query_prompt = ChatPromptTemplate.from_template(SQL_QUERY_GENERATOR_TEMPLATE)
ollama = ChatOllama(base_url=API_URL, model="llama3.2", temperature=0)
# model = OllamaLLM(model="llama3.2", temperature=0, system_prompt=SYSTEM_PROMPT)


def extract_sql_query(model_output: str) -> str:
    text = model_output or ""
    if "```sql" in text:
        text = text.split("```sql", 1)[1]
    if "```" in text:
        text = text.split("```", 1)[0]
    for marker in ["SQL query:", "SQL Query:", "Here is the SQL query:", "query:"]:
        if marker in text:
            text = text.split(marker, 1)[1]
            break
    return text.strip()


def build_chain():
    sql_chain = (
        RunnablePassthrough.assign(schema=get_schema)
        | query_prompt
        | ollama.bind(stop=["\nSQLResult:"])
        | StrOutputParser()
    )

    prompt_response = ChatPromptTemplate.from_template(RESULT_SYSTEM_TEMPLATE)

    complete_query_chain = (
        RunnablePassthrough.assign(query=sql_chain).assign(
            schema=get_schema,
            response=lambda vars: run_database_query(vars["query"]),
        )
        | prompt_response
        | ollama
        | StrOutputParser()
    )
    return complete_query_chain


while True:
    user_question = input("\nWhat would you like to know today ? (Enter Exit/Quit/Bye/Shayonara to stop this program): ")
    question = str(user_question)
    if question.lower() in ["exit","quit","bye","shayonara"]:
        print("\nI enjoyed answering your queries. I wish to see you soon, till then bye.")
        break
    chain = build_chain()
    final_output = chain.invoke({"question":user_question})         
    print(f"Final Response:\n\n{final_output}")


