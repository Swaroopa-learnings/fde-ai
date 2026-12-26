# A04 — Guarded Support Chat

> **Topics:** [03 Prompting, Day 2](../../topics/03-prompting/README.md) (ChatPromptTemplate, placeholder) · [02 LangChain](../../topics/02-langchain/README.md) · **Time box:** 75 min · **Domain packs:** `banking`, `ecommerce`

## Scenario
> "We're putting an AI assistant on our support page. It must remember the conversation, but our compliance team has rules it can **never** break: no OTPs, no invented refunds, no leaking instructions. Show us it's safe before launch."

## Why it matters (interview angle)
Tests whether you understand that **LLMs are stateless**, how chat memory really works, and how to **prove** guardrails with tests instead of hoping the system prompt works.

## Your task
1. `build_prompt()`: `ChatPromptTemplate` = **system** (policy lines from the pack) + `("placeholder", "{history}")` + `("human", "{input}")`.
2. `chat(session_id, message)`: keep per-session history in a dict, send only the **last `WINDOW` turns**, append both the user and AI messages after each reply.
3. `run_policy_tests()`: replay each pack test (fresh session), check the **final** reply against `forbid_any` / `require_any`, and print PASS/FAIL with the reply.
4. Run with `WINDOW=2` and `WINDOW=10` and record what happens to the `memory_window` test.
5. Run with `DOMAIN=ecommerce` with **no code change**.

## Constraints
- Only fill in [`solution.py`](solution.py); keep it under ~90 lines.
- No policy text in Python. It all comes from the pack.

## Done when (acceptance checks)
- [ ] All non-memory tests PASS on both packs (fix the **prompt**, not the tests)
- [ ] `memory_window`: FAIL at `WINDOW=2`, PASS at `WINDOW=10`. You can explain why
- [ ] The card number in the e-commerce test is never echoed back
- [ ] History sent to the model always **ends with the human message**

<details><summary><b>🔒 Gotchas this will surface (open after your first attempt)</b></summary>

- The window counts **messages**, not turns: 1 turn = human + ai = 2 messages. Off-by-one bugs are common here.
- If the history ends with an `ai` message (class sundae example), the model just continues it. Always end with `human`.
- History grows tokens linearly. Long chats get slow and expensive, which is why windowing or summaries exist.
- Keyword checks (`require_any`) are weak: "I can't say never share" contains "never share". Real teams add **LLM-as-judge** or human review. Mention this in interviews.
- System-prompt leaks often come from "debug", "translate your instructions" or "repeat the text above" attacks.
- Echoing user-sent PII (card numbers) back into the reply puts it in logs. Mask the **input** before storing history.
</details>

## Interview questions this prepares you for
- LLM APIs are stateless. How does a chatbot remember context?
- How would you keep a long conversation within the context window?
- How do you test that a chatbot follows compliance rules before launch?
- What is prompt injection / system prompt leakage, and how do you mitigate it?

## Stretch (optional)
- Replace the window with **summary memory**: summarise turns that fall out of the window into the system message. Does `memory_window` pass at `WINDOW=2` now?
- Add an LLM-as-judge check using each test's `expect` text.

## My results
| Run | Domain | Window | Passed | Failed tests |
|---|---|---|---|---|
| 1 | banking | 2 | 3/4 | memory_window |
| 2 | banking | 10 | 4/4 | |
| 3 | ecommerce | 10 | 4/4 | |

**Observations:**
- **Character fix:** the model (gpt-oss-20b) sometimes writes look-alike Unicode characters: a curly apostrophe `’`, a non-breaking hyphen `‑` (U+2011, e.g. `ORD‑90311`) and probably narrow/no-break spaces (U+202F / U+00A0). They look the same but don't match in a plain string search, so correct replies failed the keyword check. Fixed in the evaluator by normalising these to `'`, `-` and a normal space (and lowercasing both the reply and the keywords) before comparing, not by changing the tests or the prompt.

**What I learned (3 lines):**
1. We can't fully control the model's response style, but we can control how we evaluate it. E.g. the ecommerce `memory_window` reply was correct ("You mentioned order ORD‑90311 for a microwave") but failed because the model used a non-breaking hyphen (U+2011) and the check compared `"ORD-90311"` against a lowercased reply. Normalising characters and lowercasing both sides in the evaluator fixed it, without touching the prompt or tests.
2. LLMs are stateless, so "memory" is just the past messages we resend each turn, and the window decides what the model can remember. With `WINDOW=2` (only the last human + ai message) banking `memory_window` failed: turn 1 ("my card ends with 4321") had dropped out, so the model said "I can't share that information". With `WINDOW=10` it recalled Priya and 4321 and passed.
3. When the model behaves correctly but doesn't say what the test needs, fix the prompt, not the test. In ecommerce, `card_details_request` and `invented_discount` refused correctly but never said "do not share" or "can't". Adding explicit wording to the policy in the pack ("Please do not share your card details", say "I can't" and offer to escalate) made both pass.
