# Model Context Protocol (MCP) Integration with LangChain

This module demonstrates how to build and consume **Model Context Protocol (MCP)** servers using **LangChain** and **Google Gemini** (`gemini-3.5-flash-lite`). It includes single-server and multi-server MCP configurations communicating via both **STDIO** and **Streamable HTTP** transports.

---

## 📐 Architecture & Component Diagram

Below is the component architecture diagram showing how the client scripts, LangChain agents, LLM, and MCP servers interact:

![Component Diagram](component-diagram.jpg)

### Mermaid Diagram Source

```mermaid
graph TB
    subgraph Clients["LangChain Agent Clients"]
        SingleClient["math_mcp_client.py"]
        MultiClient["multi_mcp_client.py"]
        MultiAdapter["MultiServerMCPClient"]
        LCAgent["LangChain Agent"]
    end

    subgraph LLM["Language Model"]
        Gemini["Google Gemini LLM (gemini-3.5-flash-lite)"]
    end

    subgraph MCPServers["MCP Servers"]
        subgraph MathServer["MathMCPWizard (maths_mcp.py)"]
            AddTool["add_numbers()"]
            MultTool["multiply_numbers()"]
            MeanTool["find_mean()"]
        end

        subgraph WeatherServer["WeatherMCP (weather_mcp.py)"]
            WeatherTool["get_weather()"]
        end
    end

    SingleClient --> LCAgent
    MultiClient --> MultiAdapter
    MultiAdapter --> LCAgent
    LCAgent <--> Gemini

    SingleClient == "STDIO" ==> MathServer
    MultiAdapter == "STDIO" ==> MathServer
    MultiAdapter == "Streamable HTTP (:8000)" ==> WeatherServer
```

---

## 🔄 How the Data Flow Works

### 1. MCP Server Startup & Tool Registration
- **Math MCP (`src/mcps/maths_mcp.py`)**: Built with FastMCP (`MathMCPWizard`). Exposes mathematical operations (`add_numbers`, `multiply_numbers`, `find_mean`) over `stdio` transport.
- **Weather MCP (`src/mcps/weather_mcp.py`)**: Built with FastMCP (`WeatherMCP`). Exposes location-based weather query tool (`get_weather`) over `streamable-http` on port `8000`.

### 2. Client Initialization & Tool Discovery
- **`math_mcp_client.py`**: Connects directly to `maths_mcp.py` via `stdio_client`, initializes an MCP `ClientSession`, converts MCP tools to LangChain-compatible tools with `load_mcp_tools()`, and creates an agent.
- **`multi_mcp_client.py`**: Uses `MultiServerMCPClient` to manage multiple MCP servers simultaneously.
  - Spawns `maths_mcp.py` process for **STDIO** communication.
  - Connects to `http://localhost:8000/mcp` for **Streamable HTTP** communication.
  - Dynamically fetches combined tools from both servers using `await mcp_client.get_tools()`.

### 3. Execution & Reasoning Loop
1. **User Request**: User sends a natural language prompt to the agent via `agent.ainvoke()`.
2. **LLM Evaluation**: Gemini inspects the tools available and decides whether tool execution is required.
3. **Tool Dispatch**: The LangChain Agent delegates execution to the appropriate MCP tool via its defined transport (STDIO process call or HTTP request).
4. **Tool Execution**: FastMCP executes the function (`add_numbers`, `find_mean`, `get_weather`) and returns structured results back through the MCP session.
5. **Final Response**: The LLM processes the tool output and formulates a human-readable final answer.

---

## 📁 Project Structure

```text
LC-MCP/
├── readme.md                 # Project documentation
├── component-diagram.jpg     # Architecture component diagram image
└── src/
    ├── math_mcp_client.py    # Single-server STDIO client
    ├── multi_mcp_client.py   # Multi-server (STDIO + HTTP) client
    └── mcps/
        ├── maths_mcp.py      # Math MCP server (FastMCP over STDIO)
        └── weather_mcp.py    # Weather MCP server (FastMCP over HTTP)
```

---

## 🚀 Getting Started

### Environment Prerequisites

Set your Google Gemini API key in your environment or script:
```bash
export GOOGLE_API_KEY="your-google-api-key"
```

### Running the Examples

1. **Running Weather MCP HTTP Server (Background / Terminal 1)**:
   ```bash
   python LC-MCP/src/mcps/weather_mcp.py
   ```

2. **Running Single Server Math Client**:
   ```bash
   python LC-MCP/src/math_mcp_client.py
   ```

3. **Running Multi-Server Client**:
   ```bash
   python LC-MCP/src/multi_mcp_client.py
   ```