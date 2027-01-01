# Tool Calling

| Field | Value |
|---|---|
| Topic ID | `06-tool-calling` |
| Class date(s) | 2026-12-15 → 12-18 |
| Module / Week | Gen AI — Tools & Agents |
| Code (self-contained) | [`code/`](code/): three notebooks + `.py` copies · [`requirements.txt`](code/requirements.txt) |
| Original source | [Tools](https://github.com/CloudTechDevOps/GEN-AI/tree/main/Tools) @ `26749e8`. *Reference only; may become private. Everything needed is copied here.* |
| Status | 🟢 Complete |
| Tags | #tools #function-calling #bind_tools #ToolMessage #create_agent #agent-loop |

## TL;DR
> A tool is a function the LLM can **ask for**. The model never runs it: it returns a name and arguments, **your code** runs the function and sends the result back, and the model writes the answer.
> In class: `@tool` + `bind_tools()` with the steps written by hand, then a loop for several tools, then `create_agent`, which runs the same loop for you.
> Use tools for live data, exact calculations and actions. Check every argument in code, because the model chose it.

## Sections
1. [Concepts](01-concepts.md) — what was covered, explained short & precise
2. [Code](02-code.md) — class code walkthrough ([`code/`](code/))
3. [Tricky & Important](03-tricky-and-important.md) — gotchas, edge cases, must-knows
4. [Real-World Use](04-real-world-use.md) — banking, e-commerce, other domains
5. [Interview Guide](05-interview-guide.md) — expected questions & crisp answers
6. [Technical Flow](06-technical-flow.md) — detailed end-to-end flow

## 🛠️ Hands-on
- [A09 — Tool Loop by Hand](../../assignments/A09-tool-loop/README.md): write the agent loop yourself, with errors, limits and a write gate
- [A07 — Safe Domain Tool Server](../../assignments/A07-domain-tool-server/README.md): the same tools, served over MCP

## Related topics
- [02 — LangChain](../02-langchain/README.md) — `init_chat_model`, `AIMessage`
- [04 — MCP](../04-mcp/README.md) — sharing tools between apps through a standard protocol (taught after this topic)
- [05 — Memory](../05-memory/README.md) — giving the agent memory between questions
