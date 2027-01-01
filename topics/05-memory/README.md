# Memory

| Field | Value |
|---|---|
| Topic ID | `05-memory` |
| Class date(s) | 2026-12-21 |
| Module / Week | Gen AI — Tools & Agents |
| Code (self-contained) | [`code/`](code/): short-term and long-term memory notebooks + `.py` copies · [`requirements.txt`](code/requirements.txt) |
| Original source | [Memories](https://github.com/CloudTechDevOps/GEN-AI/tree/main/Memories) @ `26749e8`. *Reference only; may become private. Everything needed is copied here.* |
| Status | 🟢 Complete |
| Tags | #memory #chat-history #session_id #sqlite #create_agent #langgraph |

## TL;DR
> LLMs are **stateless**: each call sees only the messages you send. "Memory" is your app **saving messages and sending them again**.
> In class: an agent with no memory forgets the name; `InMemoryChatMessageHistory` remembers it until the program stops; `SQLChatMessageHistory` keeps it in SQLite under a `session_id`, so it survives a restart.
> Use short-term memory for the current chat and long-term memory for what must last. Never send the full history forever: trim or summarise it.

## Sections
1. [Concepts](01-concepts.md) — what was covered, explained short & precise
2. [Code](02-code.md) — class code walkthrough ([`code/`](code/))
3. [Tricky & Important](03-tricky-and-important.md) — gotchas, edge cases, must-knows
4. [Real-World Use](04-real-world-use.md) — banking, e-commerce, other domains
5. [Interview Guide](05-interview-guide.md) — expected questions & crisp answers
6. [Technical Flow](06-technical-flow.md) — detailed end-to-end flow

## 🛠️ Hands-on
- [A08 — Customer Memory](../../assignments/A08-customer-memory/README.md): memory that survives a restart, keeps customers apart, masks card numbers and can be deleted
- [A04 — Guarded Support Chat](../../assignments/A04-guarded-support-chat/README.md): the simpler version, a message window kept in a dict

## Related topics
- [07 — RAG](../07-rag/README.md) — same idea with shared documents instead of the user's history
- [01 — LLM Calling](../01-llm-calling/README.md) — tokens and the context window, which is why history can't grow forever
- [03 — Prompting](../03-prompting/README.md) — message roles, `MessagesPlaceholder` for chat history
- [04 — MCP](../04-mcp/README.md) — `create_agent`, the agent that gets memory here
