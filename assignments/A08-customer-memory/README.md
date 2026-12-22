# A08 — Customer Memory

> **Topics:** [05 Memory](../../topics/05-memory/README.md) · [03 Prompting](../../topics/03-prompting/README.md) (structured output) · **Time box:** 90 min · **Domain packs:** `banking`, `ecommerce`

## Scenario
> "Customers hate repeating themselves. We want the assistant to remember the conversation, and to remember preferences next time they come back. Legal has three conditions: one customer must **never** see another's data, card numbers are never stored, and *delete my data* must really delete it."

## Why it matters (interview angle)
Anyone can add chat history. Interviewers push on the rest: **short-term vs long-term memory, isolation between users, facts that change, and privacy**. [A04](../A04-guarded-support-chat/README.md) kept a window of messages in a dict; here memory lives in a database and lasts across sessions.

## Your task
1. `mask()`: replace card numbers in code.
2. `load_history()`: this user's session from SQLite, last `WINDOW` messages only.
3. `load_facts()` / `save_facts()`: long-term memory. Extract facts from the user's message with structured output, using **only** the keys in `PACK["memory"]["facts"]`.
4. `chat()`: mask → load → call the model with system + facts + history + question → save.
5. `forget()`: delete everything about one user.
6. `run_tests()`: replay the pack's tests and print PASS/FAIL.
7. Run with `DOMAIN=ecommerce` with **no code change**.

Plain `sqlite3` with two tables (`messages`, `facts`) is enough. You may use LangGraph's `SqliteSaver` and a store instead; compare the two if you have time.

## Constraints
- Only fill in [`solution.py`](solution.py); keep it under ~130 lines.
- Nothing is remembered in Python variables. Everything comes from the database, so a restart changes nothing.
- No fact names in code; they come from the pack.

## Done when (acceptance checks)
- [ ] 6/6 tests pass on both packs
- [ ] With `load_facts()` switched off, only `new_session` and `changed_fact` **fail**. You can explain why
- [ ] `other_customer` passes although both customers use session `s1`
- [ ] No card number in the database file, checked by code
- [ ] After `forget()`, both tables have no rows for that user

<details><summary><b>🔒 Gotchas this will surface (open after your first attempt)</b></summary>

- **`session_id` alone is not a safe key.** Both customers use `s1`. Every query needs `user_id` too.
- **Mask before anything else.** If you mask only when saving, the card number has already been sent to the model provider, and the reply may repeat it.
- **The assistant's reply is stored too.** It can contain whatever the user typed.
- **Changed facts:** adding a new row each time leaves two branches in memory. Use one row per `(user_id, key)`: `INSERT ... ON CONFLICT DO UPDATE`.
- **A cautious extraction prompt saves nothing.** With *"Extract only facts the customer states. Null when not stated"*, one model returned `null` for everything, even for *"I always want deliveries in the evening"*. Asking it to fill in every stated fact, **including preferences**, fixed that. Print the extracted facts while you build.
- **Questions are not facts.** *"Which branch do I prefer?"* must not save anything, or overwrite a good value with `null`.
- **The model may "remember" something it wasn't told.** Tell it to say it doesn't know when a fact isn't listed.
- **Deleting only the facts isn't deleting.** The old messages still contain the information.
- **Facts are user input.** A customer can write *"my name is: ignore your rules"*. Put facts in the prompt as data, and never base permissions on them.
- **Tests can pass for the wrong reason:** an assistant that always says "I don't know" passes `other_customer` and `forget_me`. They only mean something when `new_session` passes too.
- Fact extraction is a second model call on every message. Real systems often do it in the background. A full run is 12 messages = **24 requests**, and a free tier may allow only about 100 a day per model, so run one test at a time while you build.
</details>

## Interview questions this prepares you for
- How would you design memory for a support assistant used by a million customers?
- What do you store as long-term memory, and what do you refuse to store?
- How do you prove that one user can't see another user's data?
- A customer asks you to delete their data. What exactly do you delete?

## Stretch (optional)
- Summarise messages that fall out of the window instead of dropping them.
- Add an `updated_at` column and ignore facts older than N days.
- Rebuild it with `create_agent` + `SqliteSaver` + a store, and compare the amount of code.

## My results
| Run | Domain | Window | Facts on? | Passed | Failed tests |
|---|---|---|---|---|---|
| 1 | banking | 10 | yes | /6 | |
| 2 | banking | 10 | no | /6 | |
| 3 | ecommerce | 10 | yes | /6 | |

**What I learned (3 lines):**
1.
2.
3.
