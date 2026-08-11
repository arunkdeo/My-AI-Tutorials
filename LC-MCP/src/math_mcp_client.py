from mcp import StdioServerParameters, ClientSession
from mcp.client.stdio import stdio_client

from langchain_mcp_adapters.tools import load_mcp_tools
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
import asyncio
import os

API_KEY="<YOUR KEY>"
os.environ["GOOGLE_API_KEY"] = API_KEY

model = ChatGoogleGenerativeAI(
         model="gemini-3.5-flash-lite",
)

mcp_server_params = StdioServerParameters(
    command="python",
    args=["LC-MCP/src/mcps/maths_mcp.py"], # Replace with full absolute path
)

async def mcp_client():
    async with stdio_client(mcp_server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize();
            tools = await load_mcp_tools(session)

            agent = create_agent(model, tools)
            math_response = await agent.ainvoke({
                        "messages":[
                            {"role":"user", "content":"What's the mean for numbers [45,34,6,24,77,56,7]?"}
                        ]
                    })

            print(f"\n\nMath Mean response: {math_response['messages'][-1].content}")

asyncio.run(mcp_client())