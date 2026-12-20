# A06 — Ticket Enrichment Fan-out

> **Topics:** [03 Prompting, Day 4](../../topics/03-prompting/README.md) (output parsers, LCEL, `RunnableParallel`) · [02 LangChain](../../topics/02-langchain/README.md) · **Time box:** 60 min · **Domain packs:** `banking`, `ecommerce` (reuses the `triage.eval` messages, no new data)

## Scenario
> "When a ticket arrives, agents want everything at a glance: a one-line summary, a few tags, the customer's sentiment and how urgent it is. Doing four LLM calls one after another is too slow, and last week one bad JSON answer crashed the whole enrichment job."

## Why it matters (interview angle)
Every support, CRM or claims tool does this "fan-out" enrichment. It tests whether you know **which parser fits which output**, that **parsers don't control the model** (format instructions do), how **`RunnableParallel` fails**, and how to compare free-text parsing with structured output using numbers, not opinions.

## Your task
1. `build_enricher()`: return a `RunnableParallel` with these branches, all reading `{text}`:
   - `summary`: one sentence → `StrOutputParser`
   - `tags`: 3–5 short topic tags → `CommaSeparatedListOutputParser`, **with** its format instructions in the prompt
   - `signals`: `{"sentiment": "positive|neutral|negative", "urgency": "low|medium|high"}` → `JsonOutputParser`, with format instructions
   - `text`: the original message, unchanged (`RunnablePassthrough` or a lambda)
2. `safe(branch)`: wrap a branch so a failure returns `None` instead of crashing the whole result.
3. `run()`: enrich every message in `PACK["triage"]["eval"]` with `batch`, then report:
   - per-branch **failure count** (`None`) and **invalid values** (e.g. tags not a list, urgency not one of the 3 values);
   - total time for the parallel enricher vs calling the 3 branches one after another for the same messages.
4. Experiments (flip a flag, rerun, record):
   - `FORMAT_INSTRUCTIONS = False`: remove format instructions from `tags` and `signals`. What happens to the counts?
   - `STRUCTURED = True`: replace the `signals` branch with `model.with_structured_output(Signals)` (Pydantic model with `Literal` fields). Compare invalid counts.
5. Run with `DOMAIN=ecommerce` with **no code change**.

## Constraints
- Only fill in [`solution.py`](solution.py); keep it under ~90 lines.
- No domain words in Python. Sentiment and urgency values are generic, so they may live in code.

## Done when (acceptance checks)
- [ ] One `.invoke(text)` returns a dict with `summary`, `tags`, `signals`, `text`
- [ ] A broken branch gives `None` for that key; the other keys still have values
- [ ] Parallel is clearly faster than sequential, and you can explain why (and what it costs)
- [ ] Results table filled for: format instructions on/off, `JsonOutputParser` vs `with_structured_output`
- [ ] Runs on `DOMAIN=ecommerce` with no code change

<details><summary><b>🔒 Gotchas this will surface (open after your first attempt)</b></summary>

- **One failing branch kills the whole `RunnableParallel`.** Without `safe()`, a single `OutputParserException` in `signals` throws away the summary and tags too. Fix: `branch.with_fallbacks([RunnableLambda(lambda _: None)])`, or `with_retry` first.
- **No format instructions → the CSV parser splits whatever text comes back**, like the class "Explain AWS" sentence. The parser can't tell a list from a sentence.
- **`JsonOutputParser` accepts any valid JSON.** `{"sentiment": "angry"}` parses fine. Validating allowed values is your job, or use Pydantic / `with_structured_output` with `Literal` fields.
- **Format instructions contain braces.** If you paste them into the template string, `{` `}` become variables. Pass them through `partial_variables` instead.
- **Parallel ≠ cheaper.** Latency ≈ the slowest branch; cost = all branches. With `batch` on top, calls = messages × branches. Watch rate limits (`max_concurrency`).
- **Tags drift:** "Card Block", "card-block", "blocked card". Real systems map to a fixed tag list or normalise afterwards.
- The summary of a prompt-injection message may *repeat* the injected instruction. Harmless here, risky if the summary is fed to another LLM step.
</details>

## Interview questions this prepares you for
- How would you enrich incoming tickets with several LLM-generated fields without making the agent wait?
- Output parsers vs structured output: which is more reliable and why?
- What happens if one branch of a parallel chain fails? How do you make it resilient?
- How do you validate LLM output beyond "it parsed"?

## Stretch (optional)
- Add a `label` branch that reuses your A02 classifier chain. One `.invoke` now gives triage + enrichment.
- Add `with_retry(stop_after_attempt=2)` before the fallback and compare failure counts.
- Stream the `summary` branch to the console while the others finish.

## My results
| Run | Domain | Format instr. | Signals via | Failures (summary / tags / signals) | Invalid values | Parallel (s) | Sequential (s) |
|---|---|---|---|---|---|---|---|
| 1 | banking | on | JsonOutputParser | / / | | | |
| 2 | banking | off | JsonOutputParser | / / | | | |
| 3 | banking | on | with_structured_output | / / | | | |
| 4 | ecommerce | on | best of above | / / | | | |

**What I learned (3 lines):**
1.
2.
3.
