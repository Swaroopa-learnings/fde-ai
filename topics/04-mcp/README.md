# MCP

| Field | Value |
|---|---|
| Topic ID | `04-mcp` |
| Class date(s) | 2026-12-19 |
| Module / Week | Gen AI — Tools & Agents |
| Code (self-contained) | [`code/`](code/): 3 server + client examples (basic, external APIs, SQL + MongoDB) · [`requirements.txt`](code/requirements.txt) |
| Original source | [MCP](https://github.com/CloudTechDevOps/GEN-AI/tree/main/MCP) @ `4775ac8`. *Reference only; may become private. Everything needed is copied here.* |
| Status | 🟢 Complete |
| Tags | #mcp #FastMCP #tools #agents #langchain-mcp-adapters #create_agent |

## TL;DR
> **MCP (Model Context Protocol)** is a standard way for LLM apps to discover and call tools: write a tool once in an **MCP server** (`@mcp.tool()` with FastMCP), and any **MCP client** can use it.
> In class: three servers (math, external APIs, SQL + MongoDB) used by a LangChain agent via `MultiServerMCPClient` + `create_agent`, with a tool allow-list.
> Use it when tools should be shared across apps or teams; keep write tools behind confirmation.

## Sections
1. [Concepts](01-concepts.md) — what was covered, explained short & precise
2. [Code](02-code.md) — class code walkthrough ([`code/`](code/))
3. [Tricky & Important](03-tricky-and-important.md) — gotchas, edge cases, must-knows
4. [Real-World Use](04-real-world-use.md) — banking, e-commerce, other domains
5. [Interview Guide](05-interview-guide.md) — expected questions & crisp answers
6. [Technical Flow](06-technical-flow.md) — detailed end-to-end flow

## 🛠️ Hands-on
- [A07 — Safe Domain Tool Server](../../assignments/A07-domain-tool-server/README.md): FastMCP server over domain data, stdio client, allow-lists, confirmation for writes, injection in tool results

## Related topics
- [06 — Tool Calling](../06-tool-calling/README.md) — how the model asks for a tool; taught just before MCP
- [02 — LangChain](../02-langchain/README.md) — `init_chat_model`, Runnables
- [03 — Prompting](../03-prompting/README.md) — docstrings and tool descriptions are prompts too; structured output uses the same tool-calling mechanism
