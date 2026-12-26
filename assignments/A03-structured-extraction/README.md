# A03 — Structured Extraction

> **Topics:** [03 Prompting](../../topics/03-prompting/README.md) (structured + constraint prompting) · [02 LangChain](../../topics/02-langchain/README.md) · **Time box:** 75 min · **Domain packs:** `banking`, `ecommerce`

## Scenario
> "Our ops team reads customer emails and manually types fields into the case system: 4 minutes per email, with typos. Extract the fields automatically. Wrong data is worse than missing data, and we must never store full card numbers."

## Why it matters (interview angle)
Document and email → structured record is the **#1 enterprise GenAI use case** (KYC, invoices, claims, returns). Interviewers look for **"don't trust the LLM": validation, nulls over guesses, and rules enforced in code**.

## Your task
1. `build_schema()`: create a Pydantic model **dynamically** from `PACK["extraction"]["fields"]` (types, enums, descriptions). Every field is nullable at extraction time.
2. `extract(text, reference_date)`: structured output into that schema. Pass `reference_date` so "yesterday" / "3rd Dec" resolve correctly.
3. `apply_rules(record)`: enforce the pack's `rules` **in Python** (e.g. card_last4 = 4 digits only; amount > 0; return-window flag) and list **missing required fields** as `needs_info`.
4. On a validation error, retry **once**, feeding the error back to the model.
5. `evaluate()`: field-level accuracy over `docs` (e.g. 22/24 fields correct) and print every mismatch.

## Constraints
- Only fill in [`solution.py`](solution.py); keep it under ~110 lines.
- Field names come only from the pack. No hard-coded `"amount"`, `"order_id"`…

## Done when (acceptance checks)
- [ ] Banking doc 2: `card_last4 = "1234"`, the full card number appears **nowhere** in output or logs
- [ ] Banking doc 4: missing fields are `null` (not invented) and listed in `needs_info`
- [ ] Relative date ("yesterday") resolved against `reference_date`
- [ ] E-commerce runs unchanged: `ord-77001` normalised to `ORD-77001`; doc 3 flagged outside the 30-day window
- [ ] Field accuracy ≥ 90% on both packs

<details><summary><b>🔒 Gotchas this will surface (open after your first attempt)</b></summary>

- `pydantic.create_model()` builds models from runtime field specs. Enums → `Literal[tuple(values)]`, and `Optional[...] = None` for everything.
- **Required in the business ≠ required in the schema.** If the schema forces a value, the LLM *will* invent one. Make it nullable, then check completeness in code.
- Indian number formats (`Rs. 12,499`, `₹2,500`) and currency inference (Rs/₹ → INR) trip up naive parsing.
- Doc 3 (banking) has the same amount twice. The model must pick the **disputed** one: instruction precision matters.
- PII masking must happen **in code** (regex) even if you told the model to mask. Never rely on the prompt alone for compliance.
- Date logic (return window, "not in the future") belongs in Python, not the prompt; LLMs are bad at date arithmetic.
- Field descriptions in the schema are sent to the model, so good descriptions are prompt engineering.
</details>

## Interview questions this prepares you for
- How do you get reliable structured data out of an LLM?
- The model invents a value for a missing field. How do you prevent it?
- Where do you enforce business rules and PII masking, and why not in the prompt?
- How do you evaluate an extraction system before go-live?

## Stretch (optional)
- Add a `confidence` per field and route low-confidence records to human review.
- Batch all docs with `.batch()` and compare total latency vs a sequential loop.

## My results
Model `qwen/qwen3.8-27b` on Groq, temp 0, reference date 2026-12-10. One run per pack.

| Run | Domain | Field accuracy | Retries used | Mismatches |
|---|---|---|---|---|
| 1 | banking | 24/24 (100%) | not counted (no errors) | none |
| 2 | ecommerce | 23/24 (96%) | not counted (no errors) | doc 3 `item`: got "running shoes size 9", expected "running shoes" |

**Acceptance checks:** all 5 pass.
- Banking doc 2: `card_last4 = "1234"`; the full card number is not in the output.
- Banking doc 4: `needs_info = [amount, currency, transaction_date]`, all three `null`.
- "yesterday" → `2026-12-09`.
- E-commerce: `ord-77001` → `ORD-77001`; doc 3 `outside_return_window = True` (56 days > 30).

**What I learned (3 lines):**
1. Every field is nullable in the schema; "required" is checked in code (`needs_info`), so the model leaves missing values as `null` instead of inventing them.
2. Rules (card masking, amount > 0, date not in the future, order-ID format, return window) run in Python, driven by the pack's rule text, so the same code works for both domains.
3. The one miss is a span-boundary problem ("size 9" kept in `item`). A better field description fixes it more reliably than a stricter prompt.

**Fixed after the first run:** FAIL/ERROR lines printed the whole email, so a failure on banking doc 2 would have logged the full card number. They now print only the doc number.

**Still to fix:** Docs that raise an error are not counted in the accuracy total.
