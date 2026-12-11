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
| 1 | banking | zero | 0 | /12 | |
| 2 | banking | few | 0 | 10/12 | 1. My card is blocked and I also want to close my savings account.
  got unsure (Message contains two distinct requests (blocked card + savings account closure) spanning two different labels, so a single label can't capture the real need.)
  expected one of ['cards', 'accounts']
  note: multi-intent
  2. Increase my credit card limit please, also my EMI got debited twice!
  got unsure (Message contains two distinct issues (credit card limit increase and duplicate EMI debit) that span different categories, so a single label can't be assigned.)
  expected one of ['cards', 'loans']
  note: multi-intent |
| 3 | banking | few | 1 | /12 | |
| 4 | ecommerce | few | 0 | /12 | |

**What I learned (3 lines):**
1.
