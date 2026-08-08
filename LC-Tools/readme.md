## Tools In Langchain Example
https://docs.langchain.com/oss/python/langchain/tools
Tools extend what agents can do—letting them fetch real-time data, execute code, query external databases, and take actions in the world.
Under the hood, tools are callable functions with well-defined inputs and outputs that get passed to a chat model. 
The model decides when to invoke a tool based on the conversation context, and what input arguments to provide.
https://docs.langchain.com/oss/python/langchain/models#tool-calling

## Tool calling
Models can request to call tools that perform tasks such as fetching data from a database, searching the web, or running code. Tools are pairings of:
A schema, including the name of the tool, a description, and/or argument definitions (often a JSON schema)
A function or coroutine to execute.
To make tools that you have defined available for use by a model, you must bind them using bind_tools. In subsequent invocations, the model can choose to call any of the bound tools as needed.
Some model providers offer built-in tools that can be enabled via model or invocation parameters (e.g. ChatOpenAI, ChatAnthropic). Check the respective provider reference for details.
"""

## LC-Tools Workflow

1. `products.csv` <br/>
       ↓
2. Load CSV into dictionary via `LC-Tools/src/data/databases.py`<br/>
       ↓
3. Define `@tool` `product_search` in `LC-Tools/src/tooldef/tooldefs/dbsearchtools.py`<br/>
       ↓
4. Create `ChatOllama` model in `LC-Tools/src/search_tool_agent.py`<br/>
       ↓
5. `create_agent(..., tools=[product_search])`<br/>
       ↓
6. Ask natural-language questions<br/>
       ↓
7. The agent decides whether to call the tool<br/>
       ↓
8. `product_search` returns matching available products<br/>
       ↓
9. The LLM produces the final response<br/>

## Actual implementation details

- `LC-Tools/src/data/databases.py`
  - defines `PRODUCTS_DB = {}`
  - loads `products.csv` into memory with `load_products(file_name)`
  - `init_product_store()` lazily initializes the in-memory product store

- `LC-Tools/src/tooldef/tooldefs/dbsearchtools.py`
  - defines the `product_search(query: str) -> str` tool
  - calls `init_product_store()` to ensure data is loaded
  - searches `product_id`, `name`, and `category`
  - returns only available products or the fallback message:
    - `"No Such Product or Category available in store."`

- `LC-Tools/src/search_tool_agent.py`
  - creates a LangChain agent using `create_agent(...)`
  - binds the tool: `tools=[mytools.product_search]`
  - uses `ChatOllama(model='llama3.2', temperature=0.3)`
  - provides a `SYSTEM_PROMPT` that instructs the model to:
    - use the tool for product availability questions
    - not invent product information
    - not expose internal implementation details

## Example usage

- Run `LC-Tools/src/search_tool_agent.py`
- Ask questions like:
  - `Do you have iPhone 15?`
  - `What mobile phones are available?`
  - `Do you have Laptop?`
  - `Do you have "Harley Davidson Ghost" Bike?`
- The assistant uses the custom tool result to answer the user.
