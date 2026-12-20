# 1. Concepts — MCP

[← Back to topic](README.md)

## Topics covered
| # | Concept | One-line definition |
|---|---|---|
| 1 | MCP (Model Context Protocol) | An open **standard protocol** for connecting LLM apps to tools and data. Write a tool once; any MCP-compatible client can use it |
| 2 | MCP server | A process that **exposes** tools (and optionally resources and prompts) over MCP |
| 3 | MCP client | The component inside your app that **connects** to servers, lists their tools and calls them |
| 4 | Host | The app the user talks to (your agent, Claude Desktop, an IDE). It runs one client per server |
| 5 | `FastMCP` | The MCP Python SDK's quick way to build a server: `@mcp.tool()` on a normal function |
| 6 | Transport | How client and server talk: `stdio` (local subprocess) or `streamable-http` (network) |
| 7 | `MultiServerMCPClient` | `langchain-mcp-adapters` class: connects to one or more MCP servers and returns their tools **as LangChain tools** |
| 8 | `create_agent` | LangChain 1.x agent: an LLM + tools in a loop (think → call tool → read result → answer) |
| 9 | Tool allow-list | The client picks which server tools the agent may use (`allowed = {...}` in every class example) |
| 10 | async / `await` | MCP client calls are asynchronous: `await client.get_tools()`, `await agent.ainvoke(...)` |

## Explanations

### The problem MCP solves
Before MCP, every framework had its own way of defining tools (`@tool` in LangChain, function schemas in the OpenAI SDK, plugins elsewhere). A tool written for one app had to be rewritten for the next.
MCP separates **who provides a tool** (server) from **who uses it** (client), with one standard protocol between them. It's often called "USB-C for AI tools".

### Without MCP vs with MCP (class comparison)
| Feature | Without MCP | With MCP |
|---|---|---|
| API integration code | Python | Python (still needed) |
| Tool definition | `@tool` | `@mcp.tool()` |
| Tool discovery | LangChain-specific | Standard MCP protocol (`tools/list`) |
| Tool communication | In-process function call | MCP client ↔ server |
| Reusability | Only inside that app/framework | Any MCP-compatible client (LangChain agent, Claude Desktop, IDEs…) |

> MCP doesn't remove the API code. It changes **where it lives** (in a server) and **how it's found and called** (a standard protocol).

### The three roles
```
Host (your app / agent)  ──  MCP client  ⇄  MCP server  ──  real system (API, DB, files)
```
- **Server:** wraps real systems and describes each tool with a name, description (the docstring) and input schema (from type hints).
- **Client:** connects, asks the server which tools exist, and forwards tool calls.
- **Host:** owns the LLM. Shows the tool list to the model and runs the agent loop.

### What a server can expose
| Primitive | What it is | Who decides to use it | Class? |
|---|---|---|---|
| **Tools** | Functions the model can call (`get_weather`, `insert_sql_employee`) | The **model** | ✅ all examples |
| **Resources** | Read-only data the app can load (files, records) | The **app** | — |
| **Prompts** | Reusable prompt templates offered by the server | The **user** | — |

### Transports
| Transport | How | Use when |
|---|---|---|
| `stdio` | Client starts the server as a **subprocess** and talks over stdin/stdout | Local tools on the same machine; no port, no network |
| `streamable-http` | Server runs as a **web service**; client connects to a URL (class: `http://127.0.0.1:8000/mcp`) | Shared or remote servers; one server for many clients |

### The agent loop (`create_agent`)
1. The model sees the user question + the tool list (names, descriptions, schemas).
2. It decides to call a tool, e.g. `multiply_numbers(a=25, b=10)`.
3. The client sends the call to the MCP server; the result comes back as a **tool message**.
4. The model reads it and either calls another tool (`add_numbers(250, 50)`) or writes the final answer.
5. `response["messages"]` holds every step; `[-1]` is the final answer.

### Why async
Talking to a server is network/process I/O. The client API is `async`, so the program can wait for several servers without blocking. Jupyter allows `await main()` at the top level; a normal `.py` script needs `asyncio.run(main())`.

## Key terms
- **Tool schema** — name + description + JSON schema of parameters; generated from the function name, docstring and type hints.
- **Tool discovery** — the client asking a server which tools it has (`tools/list`), at runtime.
- **JSON-RPC** — the message format MCP uses under the hood (`initialize`, `tools/list`, `tools/call`).
- **Agent** — an LLM that chooses tools in a loop until it can answer.
- **Allow-list** — the explicit set of tools an agent may use; everything else is hidden from the model.
