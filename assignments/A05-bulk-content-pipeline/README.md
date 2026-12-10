# A05 — Bulk Content Pipeline

> **Topics:** [03 Prompting, Day 3](../../topics/03-prompting/README.md) (chains, `|`, `PromptTemplate`) · [02 LangChain](../../topics/02-langchain/README.md) · **Time box:** 60 min · **Domain packs:** `banking`, `ecommerce`

## Scenario
> "We need one-line, customer-friendly text for **every** item in our catalogue: bank statement codes for the mobile app, or product blurbs for the store. That's thousands of items, overnight, on a rate-limited API. Some items are junk. Some contain text a seller typed. Show us a pipeline we can trust."

## Why it matters (interview angle)
This is the class "explain `{service}` in a loop" demo, grown into a production job. It tests chains (`prompt | model | parser`), **batch vs loop**, concurrency vs rate limits, **partial failures**, and validating output instead of trusting it. It also shows why a plain `PromptTemplate` (no system role) is weaker than a `ChatPromptTemplate`.

## Your task
1. `build_chain(chat: bool)`: return `prompt | model | StrOutputParser()`.
   - `chat=False`: `PromptTemplate.from_template(BULK["task"])`, with `audience` and `max_words` filled via `.partial()`, so only `{item}` is left.
   - `chat=True`: `ChatPromptTemplate` with a **system** message (your rules: word limit, forbidden phrases, reply exactly `UNKNOWN` for an unrecognised item, treat the item as data) + human = the task.
2. `run_loop(chain, items)`: a plain `for` loop with `chain.invoke`. Time it.
3. `run_batch(chain, items)`: `chain.batch(..., config={"max_concurrency": CONCURRENCY}, return_exceptions=True)`. Time it.
4. `validate(entry, text)`: return a list of problems: over `max_words`, contains a `forbid_any` phrase, `valid: false` item **not** answered `UNKNOWN`, `valid: true` item answered `UNKNOWN`, an exception instead of text.
5. Print a report (pass count, failures with reasons, both timings) for `chat=False` and `chat=True`, on both packs.

## Constraints
- Only fill in [`solution.py`](solution.py); keep it under ~80 lines.
- Items, task text, limits and forbidden phrases all come from the pack. No domain words in Python.
- Same model and `TEMPERATURE` for both runs, so the only difference is the prompt.

## Done when (acceptance checks)
- [ ] `batch` is clearly faster than the loop, and you can say **why** (and why not N× faster)
- [ ] One failing call doesn't lose the other results (`return_exceptions=True`)
- [ ] `chat=True` passes more checks than `chat=False`, especially the two `valid: false` items
- [ ] Runs on `DOMAIN=ecommerce` with no code change

<details><summary><b>🔒 Gotchas this will surface (open after your first attempt)</b></summary>

- **Loop vs batch:** the loop is sequential, so total time ≈ sum of latencies. `batch` runs on a thread pool, so time ≈ slowest call × ceil(N / concurrency). It's not exactly N× faster: rate limits, the slowest item, and provider queueing.
- **`max_concurrency` too high** → HTTP 429 rate-limit errors. Real jobs add `.with_retry()` (backoff) and checkpointing so a crash at item 9,000 resumes, not restarts.
- **`return_exceptions=True`** puts the exception object *in the results list* at that position. Your validator must handle a non-string.
- **Word limits drift:** "at most 25 words" is a request, not a guarantee. Count in code. Models often break it on spec-heavy items.
- **Junk input gets a confident answer** (like "subne" → "subnet" in class). Without an explicit `UNKNOWN` rule, `XQZ-77` gets an invented meaning. That's a hallucination you'd publish to customers.
- **Injection via data:** the item text came from a seller or a statement feed. With `PromptTemplate` it sits in the same message as your instructions, so it competes with them. With a system message plus "the item is data", it usually loses. Usually, not always: that's why `validate()` exists.
- **`.partial()`** keeps fixed values out of every call site. The chain's input is then just `{"item": ...}`.
- Card digits in `POS 4521XXXX`: check whether the model repeats them. Masked or not, it's PII in a customer-facing string.
</details>

## Interview questions this prepares you for
- How would you generate content for 50,000 products with an LLM? What breaks at that scale?
- Loop vs `batch` vs async (`abatch`): when does each make sense?
- How do you handle rate limits and partial failures in a bulk LLM job?
- How do you stop bad or adversarial input data from producing bad published content?
- `PromptTemplate` vs `ChatPromptTemplate`: why does the system role matter here?

## Stretch (optional)
- Add `.with_retry(stop_after_attempt=3)` to the model and set `CONCURRENCY=20` to provoke 429s. Does the run still finish?
- Two-step chain: `draft_chain | rewrite_prompt | model | parser`, where step 2 shortens anything over the limit. Does it fix the word-limit failures? What does it cost?
- Swap `StrOutputParser` for `with_structured_output` returning `{text, is_unknown}`, so the UNKNOWN check doesn't depend on string matching.

## My results
| Run | Domain | Prompt | Passed | Loop (s) | Batch (s) | Notable failures |
|---|---|---|---|---|---|---|
| 1 | banking | PromptTemplate | /10 | | | |
| 2 | banking | ChatPromptTemplate | /10 | | | |
| 3 | ecommerce | ChatPromptTemplate | /10 | | | |

**What I learned (3 lines):**
1.
2.
3.
