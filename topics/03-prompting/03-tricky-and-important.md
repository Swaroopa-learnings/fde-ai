# 3. Tricky & Important — Prompting

[← Back to topic](README.md)

## ⚠️ Gotchas
| Gotcha | Why it bites | Fix / Rule of thumb |
|---|---|---|
| Few-shot output echoed `"category: Non-Technical"` | The model copies the pattern, including the prefix, so your parser expecting just the label breaks | Say "Return **only** the label", strip/normalise, or use structured output with an enum |
| "Return JSON" → wrapped in ```` ```json ```` fences, keys invented | No schema, and models love markdown | Give the exact keys, or better, `with_structured_output(PydanticModel)` |
| `temperature=1` but output still focused | `top_p=0.1` already cut the candidates to the top 10% probability mass | Tune **either** temperature **or** top_p |
| `max_tokens` cuts the answer mid-sentence | It's a hard cap, not a "be brief" instruction | Ask for brevity **in the prompt**; use `max_tokens` as a safety cap |
| Constraint prompts aren't guarantees | "Max 10 words per bullet" is usually followed, not always | Validate in code when it matters |
| **History ending with an `ai` message** | The class sundae example: the model ignored "No." and produced a recipe | History should normally end with the **human** turn you want answered |
| `template.invoke("text")` with 2+ variables | Single-string shortcut only works with exactly **one** variable | Pass a dict |
| Literal `{` `}` in a template (e.g. JSON examples) | Parsed as variables → `KeyError` / missing-variable error | Escape as `{{` `}}` in `ChatPromptTemplate` |
| `model.invoke(prompt, **config)` | Extra kwargs go to the provider call. It works for Groq, but param names differ per provider | Set params in `init_chat_model(..., temperature=…)` or `model.bind(...)` |
| **Prompt injection** | User text such as "ignore previous instructions…" can override the system prompt | Keep system and user messages separate (templates do this), validate outputs, never let the LLM alone authorise actions |

## ⭐ Must-know points
- Anatomy of a strong prompt: **Role + Context + Task + Constraints + Output format + (Examples)**.
- Few-shot examples should be **diverse, balanced across labels**, and in the **exact format** you want back.
- **System** message = rules and persona. **Human** = request. **AI** = past replies or example answers.
- Templates make prompts **versionable, testable and reusable**. Treat prompts like code.
- `ChatPromptTemplate.invoke()` makes **no** LLM call; it only builds messages.

## Common mistakes
- ❌ Vague: "Tell me about our DB migration" → ✅ Context + constraint: "We have MySQL & PostgreSQL on-prem… suggest techniques in two lines."
- ❌ Concatenating user input into one big f-string → ✅ a template with separate system/human messages
- ❌ Adding 50 few-shot examples → ✅ 3–5 good ones (tokens = cost + latency)

## Performance / security notes
- Few-shot examples are sent **on every call**, so they multiply token cost. Use them where zero-shot accuracy isn't enough.
- Long system prompts + long history → watch the context window. Trim or summarise history.
- Never put secrets or internal URLs in prompts; assume the prompt can leak.
