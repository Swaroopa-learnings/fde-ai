# 1. Concepts — LLM Calling

[← Back to topic](README.md)

## Topics covered
| # | Concept | One-line definition |
|---|---|---|
| 1 | Calling without SDK | Build the HTTP request yourself (URL, auth header, JSON body) with `requests` |
| 2 | Calling with SDK | Use a provider library that wraps HTTP, auth, retries and parsing for you |
| 3 | OpenAI-compatible APIs | Many providers (Groq etc.) accept the OpenAI request format → reuse the OpenAI SDK with a different `base_url` |
| 4 | Open-weight vs closed-weight models | Weights downloadable (Gemma, Qwen, gpt-oss) vs only reachable via the vendor's API (Gemini, GPT) |
| 5 | Inference providers | Groq, Google AI Studio, Hugging Face: they host models and expose an API |
| 6 | Local inference | Ollama / Hugging Face `transformers` run the model on your own machine |
| 7 | Sampling parameters | `temperature`, `top_p`, `top_k` control randomness |
| 8 | Token parameters & usage | `max_tokens` / `num_predict` cap output; responses report input/output token counts |
| 9 | Secrets with `.env` | API keys live in `.env` and are loaded with `python-dotenv`, never hard-coded |

## Explanations

### 1. Without SDK (raw HTTP)
- **What:** `POST https://<provider>/v1/chat/completions` with headers `Authorization: Bearer <key>` + `Content-Type: application/json`.
- **Why:** Shows what every SDK does under the hood. Works from any language, with no extra dependency.
- **How:** You do 5 steps yourself: build the URL → set the auth header → prepare the JSON (`model`, `messages`) → send → parse `choices[0].message.content` and handle errors.
- **Downside:** You write your own retries, timeouts, error handling and response parsing.

### 2. With SDK
- **What:** A ready-made client library (`openai`, `groq`, `google-genai`, `ollama`).
- **Why:** Less boilerplate, typed responses, built-in retries/timeouts, streaming helpers.
- **How:** `client = Provider(api_key=...)` → `client.<api>.create(model=..., messages=...)` → read the text.

### 3. OpenAI-compatible endpoints
- Groq exposes `https://api.groq.com/openai/v1`, so the **OpenAI SDK** works if you pass `base_url=` and a Groq key.
- Lets you switch providers by changing **two values** (key + base_url) and the model name.

### 4. Open-weight vs closed-weight
| | Open-weight | Closed-weight |
|---|---|---|
| Examples (from class) | `openai/gpt-oss-20b`, `gemma-4-*`, `qwen2.5:0.5b` | `gemini-3.5-flash`, `gpt-5.5` |
| Weights | Public, downloadable | Secret |
| Run where | Locally, your cloud, **or** a hosted provider | Only the vendor's API |
| Control / data | Full control when self-hosted | Depends on the vendor's data policy |
| Ops burden | You manage GPUs, scaling, updates | The vendor does |
| Cost model | Hardware + hosting | Pay per token / subscription |

> **Key insight:** *open-weight ≠ must self-host.* `gpt-oss-20b` on Groq and `gemma` via the Gemini API are open-weight models **served by a provider**.

### 5. Local inference
- **Ollama:** CLI + local server (`localhost:11434`). `ollama pull <model>` once, then it runs **offline**. Python: `ollama.chat(model=..., messages=...)`.
- **Hugging Face `transformers`:** `pipeline("text-generation", model="Qwen/Qwen2.5-0.5B-Instruct")` downloads the weights and runs them in Python.

| | Ollama | Hugging Face | Groq |
|---|---|---|---|
| Purpose | Run LLMs locally | Model hub + libraries | Fast cloud inference |
| Hosting | Local | Local or cloud | Cloud |
| Internet | Only to pull | Depends | Always |
| GPU | Optional | Depends | Provider's |

### 6. Sampling parameters
- **temperature:** scales the probabilities. Low (0–0.3) = focused and repeatable. High (0.8+) = creative and varied.
- **top_k:** consider only the **K** most likely next tokens.
- **top_p (nucleus):** consider the smallest set of tokens whose probabilities **add up to P**.
- Rule: change **temperature *or* top_p**, not both aggressively.

### 7. Token parameters & usage
- **Tokens** are sub-word chunks; roughly 1 token ≈ ¾ of an English word.
- `max_tokens` (OpenAI/Groq) = `num_predict` (Ollama) = `max_new_tokens` (HF): cap on **output** length.
- `num_ctx` (Ollama) = **context window**, the max input + output the model can see.
- Usage: Ollama gives `prompt_eval_count` (input) and `eval_count` (output). OpenAI-style APIs give `usage.prompt_tokens` / `completion_tokens`.

## Key terms
- **Inference** — running a trained model to generate output.
- **Endpoint / base_url** — the URL the SDK sends requests to.
- **Weights** — the learned numbers that *are* the model.
- **Context window** — the max number of tokens (input + output) per call.
- **Instruct model** — fine-tuned to follow chat instructions (e.g. `Qwen2.5-0.5B-Instruct`).
