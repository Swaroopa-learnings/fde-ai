# 3. Tricky & Important — LangChain

[← Back to topic](README.md)

## ⚠️ Gotchas
| Gotcha | Why it bites | Fix / Rule of thumb |
|---|---|---|
| **`.content` shape differs by provider** | Gemini returns a **list of blocks** (`[{'type':'text','text':…}]`); Groq/OpenAI return a **str** | Use `response.text` for plain text across providers |
| **Fallback + provider-specific parsing** | Class code does `response.content[0]["text"]`. If Gemini fails and Groq answers, `content` is a str, so `content[0]` is the **first character** and `["text"]` raises `TypeError` | Parse provider-agnostically (`.text`), and test the fallback path by forcing the primary to fail |
| Fallbacks trigger only on exceptions | A wrong, empty or low-quality answer does **not** fall back | Add validation (e.g. output parser) that raises → then fallback triggers |
| Fallbacks + retries = slow failure | Each model may retry internally before falling back | Set `max_retries` and `timeout` low on the primary so the fallback is quick |
| Missing integration package | `init_chat_model(..., model_provider="groq")` errors if `langchain-groq` isn't installed | Install one `langchain-<provider>` per provider |
| Env var name mismatch | Each integration looks for a specific env var name (Google: `GOOGLE_API_KEY`; some versions also `GEMINI_API_KEY`) | Check the integration docs; fail fast if missing |
| Dependency conflicts | Class output showed a `google-genai` version conflict with `google-cloud-aiplatform` | Use a **virtual env per project** and pin versions in `requirements.txt` |
| Models in a fallback list see the same prompt | Different models may need different prompts or params | Use a separate `prompt \| model` chain per model if prompts differ |

## ⭐ Must-know points
- LangChain = **standard interface**, not a model. It still calls the provider's API under the hood.
- Everything is a **Runnable**: `invoke` (one), `batch` (many), `stream` (token by token), plus async `a*` versions.
- `init_chat_model` creates a client only. **No network call** happens until `.invoke()`.
- `usage_metadata` is **standardised**, so cost tracking works across providers.
- **Fallbacks = reliability pattern** (multi-provider high availability).

## Common mistakes
- ❌ Writing different parsing code per provider → ✅ `response.text`
- ❌ Hard-coding the model name in many places → ✅ one config value, one `init_chat_model`
- ❌ Assuming the fallback worked because no exception was printed → ✅ log `response.response_metadata["model_name"]` to see **which** model answered

## Performance / security notes
- LangChain adds a little overhead, which is negligible compared with LLM latency.
- Fallbacks can send data to a **different vendor** than the primary, so check that every model in the chain is approved for that data class (important in banking).
- Use **LangSmith** or callbacks for tracing which model answered, latency and tokens.
