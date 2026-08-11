
import os
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
import asyncio

API_KEY="<Your Key>"
os.environ["GOOGLE_API_KEY"] = API_KEY

model = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
)

async def mcp_client():
    mcp_client = MultiServerMCPClient(
        {
            "MathMCPWizard":{
                "command":"python",
                "args":["/src/mcps/maths_mcp.py"], ## Replace with full absolute path
                "transport":"stdio"
            },
            "WeatherMCP":{
                "url":"http://localhost:8000/mcp",
                "transport":"streamable_http"
            }
        }
    )

    tools = await mcp_client.get_tools()

    agent = create_agent(
        model=model,
        tools=tools,
    )

    math_response = await agent.ainvoke(
        {
            "messages":[
                {"role":"user", "content":"What's (56 + 4) x 5?"}
            ]
        }
    )    

    print(f"Math response: {math_response['messages'][-1].content}")

    math_response = await agent.ainvoke(
        {
            "messages":[
                {"role":"user", "content":"What's the mean for numbers [45,34,6,24,77,56,7]?"}
            ]
        }
    )    

    print(f"\n\nMath Mean response: {math_response['messages'][-1].content}")

    weather_response =  await agent.ainvoke({
        "messages":[
            {"role":"user", "content":"How is the weather of Pune?"}
        ]
    })

    print(f"\n\nWeather Response: {weather_response['messages'][-1].content}")

asyncio.run(mcp_client())