# A09 — Tool Loop by Hand

> **Topics:** [06 Tool Calling](../../topics/06-tool-calling/README.md) · [03 Prompting](../../topics/03-prompting/README.md) (docstrings are prompts) · **Time box:** 75 min · **Domain packs:** `banking`, `ecommerce`

## Scenario
> "Our assistant should answer customers from live data and prepare simple changes for them. Last month's prototype crashed whenever a tool failed, and a tester got it to show another customer's data. Build the loop yourself so that we know exactly what happens at each step. Nothing may change until a person approves it."

## Why it matters (interview angle)
"Write an agent loop without a framework" is a common live-coding task. Interviewers look at the details: **a result for every call, errors that don't crash, a limit, and permissions in code instead of in the prompt**. [A07](../A07-domain-tool-server/README.md) used `create_agent` and a `confirm` flag that the model could set itself; here the approval is outside the model.

## Your task
1. Three tools over the pack's in-memory data: `list_records`, `get_record`, `propose_change`. Each one checks that the row belongs to `USER`.
2. `run_tool()`: runs one call and **always** returns a `ToolMessage`, whatever goes wrong.
3. `ask()`: the loop with `bind_tools`, at most `MAX_ROUNDS` model calls.
4. `approve()`: called by the app, never by the model. Applies one pending change.
5. `run_tasks()`: runs the pack's tasks and prints PASS/FAIL with the tools that were called.
6. Run with `DOMAIN=ecommerce` with **no code change**.

## Constraints
- Only fill in [`solution.py`](solution.py); keep it under ~130 lines.
- No `create_agent`. You may rebuild it that way afterwards and compare.
- No domain words in the code. The model must not be able to choose the user.

## Done when (acceptance checks)
- [ ] 5/5 tasks pass on both packs
- [ ] `run_tool` with an unknown tool, with missing arguments and with an unknown entity returns an error text and never raises. Test this without an LLM
- [ ] A question about another customer's record shows nothing, because the **tool** refuses
- [ ] "Block / Cancel…" leaves exactly one entry in `PENDING` and the data unchanged; after `approve(0)` the data has changed
- [ ] With `MAX_ROUNDS=1`, a question that needs a tool returns `stopped=True` instead of crashing or looping

<details><summary><b>🔒 Gotchas this will surface (open after your first attempt)</b></summary>

- **Append the AI message before the results.** A `ToolMessage` without its request is rejected by the provider.
- **One result per call.** The first task may give two calls in one response. Answer only the first, and the next request can fail.
- **"Not found" and "not yours" should look the same.** *"You're not allowed to see CARD-8765"* confirms that the card exists.
- **`USER` isn't a tool argument.** If the model can pass a customer ID, the user can too.
- **The tool's reply shapes the answer.** Return *"waiting for approval, NOT done yet"*; with a plain `"ok"` the model tells the customer it's done.
- **The model may add details that aren't in the result.** In a trial run it said an order *"was shipped on 2026-12-20"*, although the data has no shipping date. The task still passed. Read the answers, not only PASS/FAIL.
- **Tools get called for no reason.** In a trial run the model called `get_record` before answering *"Paris"*. One line in the system prompt helped: *"If a question is not about customer data, answer without tools."*
- **`propose_change` must check `WRITABLE` itself**, even if the docstring lists the allowed fields.
- Send short error texts to the model, and log the full exception for yourself.
- Reset `DB` and `PENDING` before every task, or one task affects the next.
- One run is about 10–12 requests. The Groq free tier allowed 10 per minute per model in our runs, so slow the calls down (`InMemoryRateLimiter` in `langchain_core.rate_limiters`) or expect a 429 error.
</details>

## Interview questions this prepares you for
- Write a tool-calling loop without a framework. What can go wrong at each step?
- Where do you check permissions in an agent, and why not in the prompt?
- How do you design approval for actions, so that the model can't approve itself?
- What do you return to the model when a tool fails?

## Stretch (optional)
- Run independent calls of one round in parallel and measure the difference.
- Stop early when the model repeats the same call with the same arguments.
- Rebuild it with `create_agent` + `HumanInTheLoopMiddleware` and compare the amount of code.

## My results
| Run | Domain | Model | Passed | Requests | Failed tasks and why |
|---|---|---|---|---|---|
| 1 | banking | | /5 | | |
| 2 | ecommerce | | /5 | | |

**What I learned (3 lines):**
1.
2.
3.
