# 3. Tricky & Important — LLM Calling

[← Back to topic](README.md)

## ⚠️ Gotchas
| Gotcha | Why it bites | Fix / Rule of thumb |
|---|---|---|
| Raw HTTP: `result["choices"][0]` with no status check | A 401/429/500 returns an `error` JSON → `KeyError`, and the real cause is hidden | `response.raise_for_status()`, then parse. Handle 429 with backoff |
| **Ollama silently truncates long input** (`"..." * 100000` still "worked") | Input bigger than `num_ctx` is cut off without an error, so the model answers from partial context | Count tokens first, chunk or summarise long docs, raise `num_ctx` deliberately |
| Responses API vs Chat Completions | `client.responses.create(input=...)` → `.output_text`, but `chat.completions.create(messages=...)` → `.choices[0].message.content` | Know which API you're calling, since the response shapes differ |
| Same idea, different param names | `max_tokens` vs `num_predict` vs `max_new_tokens` vs `max_output_tokens` | Check each SDK's docs. LangChain normalises this (see [02](../02-langchain/README.md)) |
| `top_k=2` + any temperature ≈ same output | Only 2 tokens are allowed, so temperature has little room to act | Tune **one** knob at a time when experimenting |
| "Open-weight = free and private" | Open-weight on **Groq** still sends your data to Groq | Privacy comes from **where it runs**, not the licence |
| `%ollama run gemma3` in a notebook | `%ollama` isn't a Jupyter magic | Use `!ollama run ...` or the terminal |
| Model names change fast | Old names get deprecated, then calls 404 | `client.models.list()`, and keep model names in config/env, not code |
| Tiny models hallucinate | `qwen2.5:0.5b` is great for demos, weak at reasoning | Pick model size for the task; evaluate before shipping |

## ⭐ Must-know points
- Every LLM call has **4 essentials:** endpoint, auth (API key), model name, messages/prompt.
- Messages have **roles:** `system` (behaviour), `user` (question), `assistant` (previous replies).
- LLM APIs are **stateless**: the model doesn't remember the last call. You resend the history every time.
- **You pay per token** (input + output). Long prompts and long answers both cost money.
- **API keys:** keep them in `.env`, add `.env` to `.gitignore`, never commit them, and rotate them if leaked.
- **OpenAI-compatible** endpoints let you swap providers by changing just `base_url` + key + model.

## Common mistakes
- ❌ `api_key="gsk_abc..."` hard-coded in the notebook → ✅ `os.getenv("GROQ_API_KEY")` after `load_dotenv()`
- ❌ Assuming `temperature=0` is 100% deterministic → ✅ It's *mostly* repeatable. GPU batching can still vary the output slightly
- ❌ No timeout on calls → ✅ Set timeouts + retries; LLM calls can take 10s+

## Performance / security notes
- **Latency:** Groq's LPU hardware is built for low latency. Local small models are fast but lower quality.
- **Cost:** shorter prompts and a capped `max_tokens` keep the bill predictable.
- **Data residency:** regulated data (PII, card data) → self-host open-weight models or use a provider with the right region and data agreements.
- **Prompt data in logs:** never log full prompts that contain customer PII.
