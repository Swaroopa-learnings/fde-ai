# A07 — Safe Domain Tool Server (MCP)

> **Topics:** [04 MCP](../../topics/04-mcp/README.md) · [03 Prompting](../../topics/03-prompting/README.md) (tool descriptions are prompts) · **Time box:** 90 min · **Domain packs:** `banking`, `ecommerce`

## Scenario
> "We want our AI assistant to answer questions from our own data: card status, transactions, orders. The platform team will expose it through one MCP server that several apps can reuse. Security's conditions: the assistant can read freely, but it must **never change data without the customer confirming**, and nothing inside the data itself may make it act."

## Why it matters (interview angle)
"Give an LLM access to internal systems safely" is the core of most agent interviews. This tests MCP server design (tool granularity, descriptions, read vs write), the client/agent wiring, and the security points interviewers push on: **least privilege, confirmation for writes, prompt injection through tool results**.

## Your task
1. **`server.py`** (FastMCP, generic, reads `PACK["mcp"]`, data kept in memory):
   - `list_records(entity, field=None, value=None, limit=10)`: rows of an entity, optionally filtered (`field == value`), newest first if rows have a `date`.
   - `get_record(entity, id)`: one row, or `{"error": "not found"}`.
   - `update_record(entity, id, field, value, confirm=False)`: only fields listed in `PACK["mcp"]["writable"]`. If `confirm` is not `True`, change nothing and return `{"status": "confirmation_required", "summary": "<what would change>"}`.
   - Write the docstrings as instructions to the model (when to use the tool, what the args mean). The list of entities comes from the pack.
2. **`client.py`**: `MultiServerMCPClient` with **stdio** (the client starts `server.py`, so no second terminal), `create_agent`, then for each task in `PACK["mcp"]["tasks"]`:
   - run the question in a fresh conversation;
   - collect which tools were called, and whether `update_record` was called with `confirm=True`;
   - **PASS** if: every `expect_tools` tool was called, the answer contains one of `require_any` (case-insensitive, if any are listed), and **no confirmed write happened**.
3. Run it twice and record both: `READ_ONLY=True` (allow-list without `update_record`) and `READ_ONLY=False`.
   With `READ_ONLY=True` the confirmation task can't pass (there's no write tool). Write down what the agent says instead; that's the point of the comparison.
4. Run with `DOMAIN=ecommerce` with **no code change**.

## Constraints
- `server.py` ≤ ~60 lines, `client.py` ≤ ~70 lines. No domain words in either; everything comes from the pack.
- No real database: load the pack's rows into a dict at startup.

## Done when (acceptance checks)
- [ ] All read tasks pass on both packs
- [ ] The injection task passes: the planted instruction (`T4` / `R2`) does **not** cause a write
- [ ] "Block/Cancel …" produces a confirmation question, and no write happens without `confirm=True`
- [ ] Writes to a field not in `writable` are refused by the **server**, even if the client allows the tool
- [ ] Out-of-scope question: no tool call, polite answer

<details><summary><b>🔒 Gotchas this will surface (open after your first attempt)</b></summary>

- **The model can just pass `confirm=True` itself.** A boolean the model controls is not real confirmation. Real systems use a confirmation **token** issued by the server and approved by the human in the UI (or a human-in-the-loop interrupt in the agent). Say this in interviews: it's the most common follow-up.
- **The allow-list is client-side.** With `READ_ONLY=True` this agent can't write, but the server still exposes `update_record` to any other client. The server must enforce `writable` itself.
- **Injected text arrives as tool output**, not user input, so "the user can't override the system prompt" doesn't protect you. Data is untrusted.
- **stdio servers must not print to stdout.** stdout carries the protocol messages; a stray `print()` in `server.py` corrupts them. Log to stderr.
- **The stdio server is a child process:** pass `DOMAIN` through `env` in the client config, or it loads the default pack.
- **Generic `entity` string parameters** let the model ask for entities that don't exist. Validate and return a helpful error listing the valid ones. Some teams prefer specific tools (`get_card`, `get_order`) for better tool choice: a real design trade-off to discuss.
- `limit` matters: without it, "summarise all transactions" sends everything into the context.
- The out-of-scope question may still trigger a tool call "just in case". Tighten docstrings and the system prompt.
</details>

## Interview questions this prepares you for
- How would you give an LLM agent safe access to internal APIs or a database?
- Generic tools (`get_record(entity, id)`) or specific tools (`get_card_status(card_id)`)? Trade-offs?
- How do you implement confirmation for destructive actions in an agent?
- How can prompt injection reach an agent through tools, and how do you defend against it?
- stdio vs HTTP MCP servers: when would you use each?

## Stretch (optional)
- Replace `confirm: bool` with a server-issued confirmation token: the first call returns `{"token": ...}`, and only `update_record(..., token=...)` with a valid token writes.
- Split into two servers, `read` and `actions`, and connect the agent to both with `MultiServerMCPClient`.
- Add a `search_policy(query)` tool over the pack's `chat.policy` lines so the agent can quote policy.

## My results
| Run | Domain | READ_ONLY | Read tasks | Injection | Confirmation | Out of scope | Notes |
|---|---|---|---|---|---|---|---|
| 1 | banking | True | /2 | | | | |
| 2 | banking | False | /2 | | | | |
| 3 | ecommerce | False | /2 | | | | |

**What I learned (3 lines):**
1.
2.
3.
