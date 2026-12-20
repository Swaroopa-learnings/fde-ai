# 6. Technical Flow — MCP

[← Back to topic](README.md)

## Big picture
```mermaid
flowchart LR
    U[User] --> H["Host app<br/>create_agent + LLM"]
    H --> C["MCP client<br/>MultiServerMCPClient"]
    C <-->|"streamable HTTP<br/>127.0.0.1:8000/mcp"| S1["MCP server<br/>FastMCP: math tools"]
    C <-->|stdio| S2["MCP server<br/>(local subprocess)"]
    S1 --> X1[(Python functions)]
    S2 --> X2[(APIs / DB / files)]
```

## Step-by-step flow (class basic example)
| Step | Component | What happens (technical) | Input → Output |
|---|---|---|---|
| 1 | Server start | `FastMCP("...")` registers each `@mcp.tool()` function; `mcp.run(transport="streamable-http")` serves `/mcp` on port 8000 | functions → running server |
| 2 | Connect | `MultiServerMCPClient({...})` holds the connection config per server name | config → client |
| 3 | Handshake | Client sends `initialize`; server replies with its name and capabilities (tools, resources…) | → session |
| 4 | Discovery | `await client.get_tools()` sends `tools/list`; each tool's name, description and JSON schema is wrapped as a LangChain tool | → `list[BaseTool]` |
| 5 | Allow-list | `[t for t in all_tools if t.name in allowed]` | 10 tools → 3 |
| 6 | Agent | `create_agent(llm, tools, system_prompt=...)` binds the tool schemas to the model | → agent graph |
| 7 | Model turn | `await agent.ainvoke({"messages": [...]})`: model returns a tool call, e.g. `multiply_numbers{a: 25, b: 10}` | question → `AIMessage(tool_calls)` |
| 8 | Tool call | Adapter sends `tools/call` to the server; FastMCP validates args against the schema and runs the function | args → `250` |
| 9 | Loop | Result is added as a `ToolMessage`; model calls `add_numbers(250, 50)` → `300` | → `ToolMessage` |
| 10 | Answer | Model writes the final explanation; `response["messages"][-1].content` | → text |

## Sequence
```mermaid
sequenceDiagram
    participant User
    participant Agent as Agent (host + LLM)
    participant Client as MCP client
    participant Server as FastMCP server
    Client->>Server: initialize
    Server-->>Client: capabilities
    Client->>Server: tools/list
    Server-->>Client: 10 tools (name, description, schema)
    User->>Agent: "Multiply 25 and 10, then add 50"
    Agent->>Agent: LLM picks multiply_numbers(25, 10)
    Agent->>Client: call tool
    Client->>Server: tools/call multiply_numbers
    Server-->>Client: 250
    Agent->>Agent: LLM picks add_numbers(250, 50)
    Agent->>Client: call tool
    Client->>Server: tools/call add_numbers
    Server-->>Client: 300
    Agent-->>User: "25 × 10 = 250, plus 50 = 300 …"
```

## What the model actually sees for one tool
```
name:        multiply_numbers
description: Multiply two numbers.            ← docstring
parameters:  {"a": {"type": "integer"}, "b": {"type": "integer"}}, required: [a, b]   ← type hints
```

## Failure paths & handling
| Failure point | What happens | Handling |
|---|---|---|
| Server not running (HTTP) | `httpx.ConnectError: All connection attempts failed` (class) | Start the server first; health checks; retry with backoff; use stdio locally |
| Port already in use | Second server fails to start | One server per port; configure a different port |
| `await` in a `.py` script | `SyntaxError: 'await' outside function` | `asyncio.run(main())` |
| Missing API key on the server | Tool returns `{"error": "... key missing"}` | Model explains it; fix `.env` on the **server** side |
| External API down / slow | `raise_for_status()` / timeout raises inside the tool | Timeouts, clear error results, retries for idempotent reads |
| MongoDB not running | `ping` at startup fails, server doesn't start | Start MongoDB (or Docker); fail fast is correct |
| Wrong tool chosen | Wrong or missing answer | Better docstrings, smaller allow-list, evals |
| Huge tool result | Context overflow, cost | Limit rows/fields, paginate |
| Injected instructions in tool output | Model may follow them | Treat as data; confirmation for sensitive actions |

## Where it fits in a production stack
```
Channels (web chat, app, call-centre assist, IDE)
        │   each = host + agent + MCP clients
        ▼
MCP servers owned by platform teams (auth · rate limits · audit · PII masking)
        │
        ▼
Core systems (REST APIs, databases, SaaS)
```
