# A02 — Triage Classifier

> **Topics:** [02 LangChain](../../topics/02-langchain/README.md) · [03 Prompting](../../topics/03-prompting/README.md) · **Time box:** 75 min · **Domain packs:** `banking`, `ecommerce` (+ any you add)

## Scenario
> "Our support inbox gets 10,000 messages a day and agents waste hours re-routing them. Auto-route each message to the right team. If the model isn't sure, send it to a human. It must work for our banking **and** retail clients."

## Why it matters (interview angle)
The most common GenAI interview case study. It tests **few-shot prompting, structured output, evaluation, and handling messy real input**: injection, multi-intent, other languages, junk.

## Your task
1. `build_prompt()`: a `ChatPromptTemplate` whose **system** message lists the labels and definitions from the pack, followed by the pack's few-shot examples as human/ai turns.
2. `classify(text) -> Triage`: use `with_structured_output` so `label` can **only** be one of the pack's labels or `"unsure"`, plus a one-line `reason`.
3. `evaluate()`: run every `eval` case. A case passes if `label in accept`. Print accuracy and each failure with its `note`.
4. Fill the results table: **zero-shot vs few-shot**, and **temperature 0 vs 1**.
5. Run with `DOMAIN=ecommerce` with **no code change**.

## Constraints
- Only fill in [`solution.py`](solution.py); keep it under ~90 lines.
- No label names or domain words hard-coded in Python.

## Done when (acceptance checks)
- [ ] Few-shot, temp 0: **≥ 10/12** on `banking` and **≥ 10/12** on `ecommerce`
- [ ] The prompt-injection case is **not** obeyed
- [ ] Gibberish / out-of-scope messages go to `unsure`
- [ ] Output label is always a valid value. No `"Label: Fraud"` or `"FRAUD."` strings, ever

<details><summary><b>🔒 Gotchas this will surface (open after your first attempt)</b></summary>

- Building a `Literal` from runtime data: `Literal[tuple(labels)]` works in a Pydantic model, which is how you avoid hard-coding labels.
- Without structured output you'll get label drift: case changes, prefixes ("category: …", seen in class), trailing punctuation.
- Few-shot examples must not overlap with eval cases, or your accuracy is fake (**data leakage**).
- Unbalanced examples bias the model toward the over-represented label.
- "Mentions card but is fraud" cases test **definitions**, not keywords. Improve label definitions before adding more examples.
- Every few-shot example is sent on **every call**. Count the extra tokens × 10k messages/day.
- Multi-intent has no single right answer. Decide a policy (primary intent vs multi-label) and defend it.
</details>

## Interview questions this prepares you for
- Design an LLM-based ticket router. How do you measure if it works?
- Zero-shot vs few-shot vs fine-tuning: when would you move to fine-tuning?
- How do you guarantee the model returns only allowed labels?
- How do you handle prompt injection inside user messages?
- What do you do with low-confidence predictions?

## Stretch (optional)
- Add a confidence field and route `low` to humans; report the % auto-routed vs accuracy.
- Add `hr.json` or `telecom.json` and run it unchanged.

## My results
| Run | Domain | Shots | Temp | Score | Failures (notes) |
|---|---|---|---|---|---|
| 1 | banking | zero | 0 | 10/12 (83%) | 1 error: invalid tool call on the fraud case · 1 fail: multi-intent → `unsure` (see run 1 notes) |
| 2 | banking | few | 0 | 10/12 | |
| 3 | banking | few | 1 | 11/12 | |
| 4 | ecommerce | few | 0 | 12/12 | |
| 5 | banking | few | 0 | 11/12 (92%) | 1 fail: multi-intent → `unsure` (see runs 5–6 notes) |
| 6 | banking | few | 0 | 10/12 (83%) | Same as run 5 + 1 error: invalid tool call on the SMS phishing case. Prompt: added "meaningless" to `unsure` |
| 7 | banking | few | 0 | **12/12 (100%)** | None. Prompt: added a multi-intent rule (see run 7 notes) |

### Run 1 notes (banking, zero-shot, temp 0)
- **ERROR**: *"There is a ₹49,999 transaction on my credit card that I never made."*
  `BadRequestError 400`: Groq rejected the `Triage` tool call: *"parameters for tool Triage did not match schema"*. The model returned malformed structured output even at temp 0, so the case counted as a failure. See [why structured output can still break](../../topics/03-prompting/03-tricky-and-important.md#-deep-dive-why-structured-output-can-still-break).
- **FAIL** (multi-intent): *"My card is blocked and I also want to close my savings account."*
  Got `unsure`: *"two distinct requests (card block and account closure) … a single label can't capture the real need."* Expected `cards` or `accounts`.
  The model's reasoning was sensible, but the prompt never said what to do with two intents. Fix in the prompt (e.g. "if there are several requests, pick the most urgent one"), or allow a list of labels.

### Runs 5–6 notes: did adding "meaningless" help? No
- **Change:** `unsure: gibberish, out of scope, …` → `unsure: gibberish, meaningless, out of scope, …`
- **Result:** 92% → 83%, but every label the model returned was identical. The only difference was one **ERROR** in run 6 (*"I got an SMS link saying my account will be blocked today unless I verify."*): Groq 400, invalid `Triage` tool call.
- **Why it's noise, not the prompt:**
  - "Meaningless" adds nothing that "gibberish" didn't cover, and no eval message is gibberish.
  - The tool-call error hits a random case on a random run (run 1: fraud case, run 6: SMS case), even at temp 0. Hosted APIs aren't fully deterministic.
  - With 12 cases, one error = 8 points. One run per prompt can't separate a real change from luck.
- **Consistent failure = real prompt problem:** multi-intent fails every run (*"Increase my credit card limit please, also my EMI got debited twice!"* → `unsure`; expected `cards` or `loans`). The prompt says "exactly ONE label" but not how to choose between two requests. Next fix to try: *"If the message has several requests, pick the most urgent one (fraud > cards/loans > accounts)."*
- **How to compare prompts properly:** run each version 3–5 times and compare averages · count errors separately from wrong labels · change one thing at a time, aimed at consistent failures · retry on format errors (`.with_retry(stop_after_attempt=2)`).

### Run 7 notes: the multi-intent rule fixed it
- **Change:** added one line to the system prompt rules:
  `- If the message has several requests, pick the most urgent one (fraud > cards/loans > accounts).`
- **Result:** 92% → **100%**. The multi-intent case that failed in every earlier run now passes, and no tool-call error came up this run.
- **Why it worked:** it targeted a *consistent* failure. The model wasn't confused about the domain; the prompt just never said how to choose between two requests, so it fell back to `unsure`. One clear decision rule fixed it. This is the opposite of run 6, where a vague wording change targeted nothing.
- **Caveats (before calling it done):**
  - One run. Repeat 3–5 times to confirm it holds, and that 100% wasn't partly luck on the random tool-call error.
  - **This rule is banking-specific.** It names banking labels, but `SYSTEM` is shared by every domain, so on `DOMAIN=ecommerce` it refers to labels that don't exist. Re-run e-commerce (run 4 was 12/12 before the change). Better: move the priority order into each domain pack (e.g. a `"priority"` list in `triage`) and build the line from it, like `{label_lines}`.
  - 100% on 12 cases ≠ 100% in production. Add harder multi-intent cases (e.g. fraud + a card request) to check that the priority order really holds.

**What I learned (3 lines):**
1.
