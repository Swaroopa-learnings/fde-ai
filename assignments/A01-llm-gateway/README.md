# A01 — LLM Gateway

> **Topics:** [01 LLM Calling](../../topics/01-llm-calling/README.md) · [02 LangChain](../../topics/02-langchain/README.md) · **Time box:** 60 min · **Domain:** any (infrastructure)

## Scenario
> "Five of our apps call LLMs directly. Last week the provider rate-limited us and three apps went down. Finance also wants to know what each call costs. Build one `ask()` function every app will use."

## Why it matters (interview angle)
Every real GenAI system has this layer. Interviewers check whether you think about **failure, cost and observability**, not just "call the API".

## Your task
1. Implement `ask(prompt, system=None) -> LLMResult` using `init_chat_model`, with a **primary** (Groq) and a **fallback** (local Ollama) read from `CONFIG`.
2. Return a uniform `LLMResult`: text, **which model actually answered**, input/output tokens, latency, cost, `fallback_used`.
3. Add a **pre-flight guard**: estimate input tokens; if above `max_input_tokens`, raise `PromptTooLong` instead of sending.
4. Compute `cost_usd` from `CONFIG["price_per_1m"]` (fill prices from the providers' pricing pages).
5. **Prove the fallback:** run once normally, once with a broken primary (e.g. wrong model name), and show `fallback_used=True`.

## Constraints
- Only fill in [`solution.py`](solution.py); keep it under ~100 lines.
- No provider-specific parsing (no `content[0]["text"]`).

## Done when (acceptance checks)
- [ ] Normal run: 3 prompts print `model | in/out tokens | latency | cost | fallback_used=False`
- [ ] Broken primary: same prompts answered by the fallback, `fallback_used=True`, and the primary fails in **< 5 s**
- [ ] `ask("x " * 50_000)` raises `PromptTooLong` **before** any network call
- [ ] Token counts come from the **response**, not your estimate

<details><summary><b>🔒 Gotchas this will surface (open after your first attempt)</b></summary>

- `with_fallbacks()` doesn't tell you **which** model answered. Look at `response.response_metadata` (model name), or call the models yourself in a `try/except` loop. Being able to explain that trade-off is part of the exercise.
- Default retries on the primary can hide a 30 s+ delay before the fallback kicks in. Set `max_retries` and `timeout` low on the primary.
- Gemini/Groq/Ollama return `content` in different shapes; `response.text` is the portable way.
- Your token **estimate** (e.g. `len(text)/4`) is only for the guard. Billing must use `usage_metadata`.
- Ollama would have **silently truncated** the huge prompt. That's why the guard exists.
- Latency: measure with `time.perf_counter()`, not `time.time()`.
</details>

## Interview questions this prepares you for
- How do you make an LLM feature resilient to provider outages and rate limits?
- How would you track and control LLM cost per team or feature?
- What do you log for every LLM call, and what must you **not** log?
- Fallbacks vs retries: when does each help, and how can they hurt latency?

## Stretch (optional)
- Add a simple in-memory cache keyed on `(model, system, prompt)` and show the cost drop on repeated prompts.
- Add a circuit breaker: after 3 primary failures, skip the primary for 60 s.

## My results
| Run | Setting | Model used | Latency | Cost | Note |
|---|---|---|---|---|---|
| 1 | normal | `openai/gpt-oss-20b` (Groq) | 415–513 ms (avg 455) | $0.00021 total | 3 prompts, `fallback_used=False`; 242 in / 656 out tokens, priced at $0.07 in / $0.30 out per 1M |
| 2 | broken primary | `qwen2.5:0.5b` (Ollama) | 809–3463 ms (avg 2056) | $0 | Same 3 prompts, `fallback_used=True`; primary failed with a 404 in 41 ms. RAG answer was wrong ("Real-time Attention Generation") |
| 3 | huge prompt | — | — | — | `PromptTooLong`: 50,001 tokens (max 8,000), raised before any model call |

**What I learned (3 lines):**
1. `with_fallbacks()` doesn't change the model; it returns a new one. I had to assign it (`model = model.with_fallbacks([ollama_model])`), otherwise Ollama is never tried when Groq fails.
2. Set a short `timeout` and `max_retries=0` on the primary. Without them, a slow or failing Groq call can wait and retry for a long time before the fallback to Ollama starts.
3. A fallback keeps the app running, but the answers can get worse. `qwen2.5:0.5b` said RAG stands for "Real-time Attention Generation" (it's Retrieval-Augmented Generation), so log `fallback_used` to know which answers came from the weaker model.
