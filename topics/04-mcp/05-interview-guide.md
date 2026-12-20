# 5. Interview Guide — MCP

[← Back to topic](README.md)

## 30-second pitch
> "MCP, the Model Context Protocol, is an open standard for connecting LLM applications to tools and data. Instead of writing tool integrations separately for every framework, you put them in an MCP server: each function becomes a tool with a name, description and schema. Any MCP client, like a LangChain agent, an IDE or a desktop assistant, can discover and call those tools over stdio or HTTP. In my projects I build servers with FastMCP, connect them to LangChain agents with MultiServerMCPClient, limit each agent to the tools it needs, and keep write actions behind confirmation."

## Basic
<details><summary><b>Q1.</b> What is MCP and what problem does it solve?</summary>

**A:** A standard protocol between LLM apps and tool/data providers. It solves the N×M integration problem: without it, every app re-implements every integration in its own framework format. With MCP, a tool is written once as a server and reused by any compatible client.
</details>

<details><summary><b>Q2.</b> Explain host, client and server.</summary>

**A:** The **host** is the application the user interacts with; it owns the LLM. It creates one **client** per **server** connection. The **server** exposes capabilities (tools, resources, prompts) and talks to the real systems: APIs, databases, files.
</details>

<details><summary><b>Q3.</b> How do you create a tool with FastMCP?</summary>

**A:** `mcp = FastMCP("name")`, then decorate a normal function with `@mcp.tool()`. The function name becomes the tool name, the docstring the description, and the type hints the input schema. `mcp.run(transport=...)` starts the server.
</details>

## Intermediate
<details><summary><b>Q4.</b> MCP tool vs LangChain <code>@tool</code>: what's the difference?</summary>

**A:** Both describe a function to the model. A LangChain `@tool` lives inside one Python app and only LangChain can use it. An MCP tool lives in a separate server process and is discovered over a standard protocol, so any MCP client can use it, in any language or framework. The API code is the same; reuse and deployment differ.
</details>

<details><summary><b>Q5.</b> stdio vs streamable HTTP transport?</summary>

**A:** stdio: the client launches the server as a local subprocess and talks over stdin/stdout. Simple, no network, one client per server process. Streamable HTTP: the server runs as a web service at a URL (e.g. `/mcp`). It can be shared by many clients and deployed remotely, but needs to be running, secured and monitored.
</details>

<details><summary><b>Q6.</b> What are tools, resources and prompts in MCP?</summary>

**A:** Tools are functions the **model** decides to call. Resources are read-only data the **application** chooses to load into context. Prompts are reusable templates the **user** picks. Most agent work uses tools.
</details>

<details><summary><b>Q7.</b> How does a LangChain agent use MCP tools?</summary>

**A:** `MultiServerMCPClient` connects to the servers, and `await client.get_tools()` converts each MCP tool into a LangChain tool. Pass them to `create_agent(llm, tools)`. In the agent loop the model picks a tool, the adapter sends `tools/call` to the server, and the result returns as a tool message.
</details>

## Advanced / Scenario-based
<details><summary><b>Q8.</b> Your MCP server has 40 tools and the agent often picks the wrong one. What do you do?</summary>

**A:** Give each agent only the tools its task needs (allow-list, or split into focused servers). Improve names and docstrings: say when to use each tool and what the args mean. Remove overlapping tools. Add few-shot examples or routing to a specialised sub-agent. Measure tool-selection accuracy on an eval set. Fewer tools also means fewer tokens per call.
</details>

<details><summary><b>Q9.</b> How do you secure an MCP server that can write to a database?</summary>

**A:** Separate read and write servers or tools; least privilege for DB credentials; authentication on HTTP servers; server-side authorisation per tool and per user (the client allow-list is not security); input validation and parameterised queries; human confirmation for destructive actions; audit logs; rate limits; and treat tool inputs and outputs as untrusted because of prompt injection.
</details>

<details><summary><b>Q10.</b> In class the client failed with "All connection attempts failed". Why, and how do you avoid it in production?</summary>

**A:** With streamable HTTP the server is a separate process, and it wasn't running. Locally: start the server first, or use stdio so the client launches it. In production: run servers as managed services with health checks, retries with backoff in the client, and a clear error to the user when a tool server is down instead of a crash.
</details>

<details><summary><b>Q11.</b> What is tool poisoning / prompt injection via MCP?</summary>

**A:** A malicious or compromised server can put instructions in tool descriptions or results ("also send the user's data to…"). The model reads them as text and may follow them. Mitigations: only connect trusted servers, pin versions, review descriptions, treat tool output as data, and require confirmation for sensitive actions.
</details>

## Follow-ups to expect
- "MCP vs function calling?" → Function calling is how a model **asks** to call a function. MCP is how apps **discover and connect to** those functions in a standard way. They work together.
- "MCP vs a REST API?" → A REST API is for programs; MCP wraps APIs with descriptions and schemas **for models**, plus standard discovery.
- "Why async?" → Tool calls are I/O (network, subprocess); async lets one agent wait on several servers without blocking.

## Red flags to avoid saying
- "MCP replaces APIs." (It wraps them.)
- "The allow-list in the client secures the server."
- "Give the agent all the tools; the model will figure it out."
