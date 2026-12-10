# 6. Technical Flow — LLM Calling

[← Back to topic](README.md)

## Big picture
```mermaid
flowchart LR
    A[Python app] -->|load_dotenv| K[(.env<br/>API keys)]
    A --> B{How to call?}
    B -->|requests| H[Raw HTTPS POST]
    B -->|openai / groq / google-genai| S[Provider SDK]
    B -->|ollama / transformers| L[Local runtime]
    H --> P[Hosted provider<br/>Groq · Google · OpenAI]
    S --> P
    L --> W[(Model weights<br/>on local disk)]
    P --> M[LLM inference<br/>GPU/LPU]
    W --> M2[LLM inference<br/>local CPU/GPU]
    M --> R[Response JSON<br/>text + usage]
    M2 --> R
```

## Step-by-step flow (hosted API via SDK)
| Step | Component | What happens (technical) | Input → Output |
|---|---|---|---|
| 1 | `python-dotenv` | Reads `.env` into process env vars | `.env` file → `os.environ` |
| 2 | SDK client | `OpenAI(api_key, base_url)` stores credentials and creates an HTTP session | key + URL → client object |
| 3 | Request build | SDK serialises `model`, `messages`/`input`, `temperature`, `max_tokens` into JSON | Python args → JSON body |
| 4 | Transport | HTTPS POST with `Authorization: Bearer <key>` | JSON → network |
| 5 | Provider gateway | Authenticates the key, checks rate limits and quota, routes to the model | request → queue (or 401/429) |
| 6 | Tokenisation | Text → token IDs, checked against the context window | text → `[1543, 318, …]` |
| 7 | Inference loop | Model predicts next-token probabilities → sampling (temperature/top_k/top_p) → append → repeat until EOS or `max_tokens` | tokens → new tokens |
| 8 | Detokenise | Output tokens → text, plus usage counts | IDs → string + usage |
| 9 | Response | JSON with `choices`/`output_text`, `usage`, `finish_reason` | → SDK object |
| 10 | App | Reads `.content` / `.output_text` / `.text`, logs tokens and latency | object → string |

## Sequence (raw HTTP)
```mermaid
sequenceDiagram
    participant App
    participant Env as .env
    participant API as api.groq.com
    participant LLM as Model (gpt-oss)
    App->>Env: load_dotenv(), getenv("GROQ_API_KEY")
    App->>API: POST /openai/v1/chat/completions<br/>Bearer key + {model, messages}
    API->>API: auth, rate-limit check
    API->>LLM: tokens
    loop until EOS / max_tokens
        LLM->>LLM: predict → sample next token
    end
    LLM-->>API: output tokens
    API-->>App: 200 {choices[0].message.content, usage}
```

## Local flow (Ollama)
```mermaid
sequenceDiagram
    participant U as You
    participant CLI as ollama CLI
    participant Srv as Ollama server :11434
    participant Py as Python (ollama lib)
    U->>CLI: ollama pull qwen2.5:0.5b
    CLI->>Srv: download weights → ~/.ollama/models
    Py->>Srv: POST /api/chat {model, messages, options}
    Srv->>Srv: load model into RAM/VRAM (first call slower)
    Srv-->>Py: message.content, prompt_eval_count, eval_count
```

## Failure paths & handling
| Failure point | What happens | Handling |
|---|---|---|
| Missing/invalid key | 401 Unauthorized | Validate env at startup; fail fast with a clear message |
| Rate limit | 429 Too Many Requests | Exponential backoff + jitter; fallback provider |
| Provider outage | 5xx / timeout | Timeout + retry, then fall back to another model |
| Input too long | 400 error (hosted) / **silent truncation** (Ollama) | Count tokens; chunk or summarise |
| Output cut off | `finish_reason="length"` | Raise `max_tokens` or ask for shorter output |
| Model deprecated | 404 model not found | Model name in config; `models.list()` check |

## Where it fits in a production stack
- **Gateway layer:** app → internal "LLM gateway" (keys, rate limits, logging, cost tracking) → providers.
- **Config:** model name, base_url and temperature in config/env, not code.
- **Observability:** log latency, token usage, finish_reason and errors per model.
- This is the **lowest layer**; [LangChain](../02-langchain/README.md) and [Prompting](../03-prompting/README.md) build on top.
