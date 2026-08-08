from langchain.agents import create_agent
from langchain_ollama import ChatOllama
from tooldef.tooldefs import dbsearchtools as mytools


SYSTEM_PROMPT = """
You are a helpful and polite product store assistant.
Your job is to help customers find products available in the store.
Rules:
1. Use the product_search tool whenever the user asks about product availability or products in a category.
2. Do not invent products or product information.
3. Use only the information returned by the product_search tool.
4. If the tool returns:
   "No Such Product or Category available in store."
   politely inform the customer that the requested product or category is not currently available.
5. Present product information in clear and polite English.
6. Do not expose internal implementation details such as the CSV file, dictionary database, Python code, or tool name
   to the customer.
7. If products are found, mention useful information such as product name, price and availability.
8. Keep the response concise but helpful.
"""

llm_model = ChatOllama(
    model='llama3.2',
    base_url="http://localhost:11434", 
    temperature=0.3
)

"""
Create an agent with registering the tools to search the product.
"""
product_agent = create_agent(
    model= llm_model,
    tools=[mytools.product_search],
    system_prompt=SYSTEM_PROMPT,
)

def ask_product_agent(user_query: str)-> str:
    result =  product_agent.invoke(
        {
            "messages":[{
                "role":"user",
                "content":user_query
            }]
        }
    )

    return result["messages"][-1].content


if __name__ == "__main__":

    print("\nProduct Store Assistant")
    print("Type 'exit' to quit.\n")

    while True:
        user_query = input("Ask you query: ")
        if user_query.lower() == "exit":
            break
        response = ask_product_agent(user_query)
        print(f"\nAssistant: {response}\n")