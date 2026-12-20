# 3. Tricky & Important — MCP

[← Back to topic](README.md)

## ⚠️ Gotchas
| Gotcha | Why it bites | Fix / Rule of thumb |
|---|---|---|
| `httpx.ConnectError: All connection attempts failed` (class) | With `streamable-http` the server is a separate process; the client doesn't start it | Start the server first, in its own terminal. Or use `stdio`, where the client launches it |
| `await main()` works in Jupyter, `SyntaxError` in a `.py` | Jupyter runs an event loop for you; plain Python doesn't | `asyncio.run(main())` in scripts |
| All three class servers use port 8000 | Starting a second one fails: address already in use | One server at a time, or `FastMCP("name", port=8001)` and point the client at it |
| Calling MCP tools synchronously | Adapter tools are async; `.invoke()` instead of `await .ainvoke()` can fail | Stay async end to end: `await agent.ainvoke(...)` |
| Docstring = tool description | `"""Add two numbers."""` is what the model reads to choose a tool. Vague docstrings → wrong tool or no tool | Write docstrings as instructions to the model: what it does, when to use it, units/format of args |
| Type hint ≠ actual return | `divide_numbers` is typed `-> float` but returns a string on b == 0 | Keep returns consistent with hints, or raise an error the client turns into a tool error |
| Server exposes all tools; allow-list is client-side | The `allowed` set only hides tools from **this** agent. Any other client connecting to the server can call everything, including writes | Real access control belongs on the server: auth, separate read-only servers, per-tool permissions |
| Write tools (`insert_*`) given to an LLM | A misread question or prompt injection can insert/alter data | Expose read-only tools by default; put writes behind confirmation (human-in-the-loop) |
| Relative `SQLITE_DB = "company.db"` | A new empty DB is created in whichever folder you start the server from | Absolute path from `Path(__file__).parent`, or an env var |
| No auth on the HTTP server | Anyone who can reach the port can call the tools | Bind to `127.0.0.1` (default) for local; add auth/TLS before exposing it |
| `get_*_employees` returns **all** rows | Thousands of rows → huge tool result → context overflow and cost | Pagination / `limit` parameter; return only needed fields |
| Tool results are untrusted input | A GitHub description, news article or DB value can contain "ignore previous instructions…" | Treat tool output as data; keep sensitive actions behind confirmation |
| Error handling style | `return {"error": ...}` lets the model explain; an exception may surface as a tool error or break the run | Return clear error data for expected failures (not found, key missing); raise for bugs |

## ⭐ Must-know points
- MCP = **standard protocol** between apps (clients) and tool providers (servers). Write a tool once, use it from any MCP client.
- Three roles: **host** (the app with the LLM), **client** (one connection per server), **server** (exposes tools/resources/prompts).
- `@mcp.tool()`: function name → tool name, docstring → description, type hints → input schema.
- Two transports: **stdio** (local subprocess) and **streamable HTTP** (network URL, e.g. `/mcp`).
- `MultiServerMCPClient` turns MCP tools into normal LangChain tools, so `create_agent` doesn't know or care that they come from MCP.
- MCP doesn't remove API code, it **moves** it into a reusable server.
- Fewer tools = better tool choice and fewer tokens. Every tool schema is sent to the model on every call.

## Common mistakes
- ❌ Forgetting to start the server → ✅ server first, client second (HTTP), or use stdio
- ❌ Giving the agent every tool the server has → ✅ an allow-list with only what the task needs
- ❌ One-word docstrings → ✅ descriptions that say when to use the tool and what the args mean
- ❌ Returning the entire API response → ✅ return only the fields the model needs

## Performance / security notes
- Each tool call is a round trip: model → client → server → API → back. An agent with 3 tool calls makes 4 LLM calls (3 to decide + 1 to answer).
- Tool lists cost tokens on **every** model call; 50 tools can add thousands of tokens per request.
- Treat MCP servers you didn't write like third-party code: a malicious server can put instructions in tool descriptions ("tool poisoning") or return harmful data.
- Never put secrets in tool descriptions or results; keep keys server-side in env vars (as the class servers do).
