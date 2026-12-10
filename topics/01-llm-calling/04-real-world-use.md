# 4. Real-World Use — LLM Calling

[← Back to topic](README.md)

## 🏦 Banking
- **Use case:** internal assistant that summarises loan applications, KYC documents and policy PDFs for relationship managers.
- **How it's applied:**
  - Customer PII **never leaves the bank** → open-weight model (Qwen, Llama, gpt-oss) self-hosted on the bank's GPUs or private cloud (Ollama for PoC, vLLM in production).
  - Low-risk public content (e.g. rewriting FAQ answers) → a closed model via API for better quality.
  - `temperature` 0–0.2 so answers are consistent and auditable.
- **Why it matters here:** regulators (RBI / GDPR / PCI-DSS) care about **where data goes**, **reproducibility** and **audit logs** of every call (model, version, tokens, timestamp).

## 🛒 E-commerce
- **Use case:** generate product titles and descriptions for thousands of SKUs; answer "where is my order?" chats.
- **How it's applied:**
  - Bulk description generation → cheap, fast open-weight model on Groq, `temperature` ~0.7 for variety.
  - Support chatbot → Chat Completions with conversation history and `max_tokens` capped to control cost.
  - Token usage tracked per request → cost per order or conversation on dashboards.
- **Why it matters here:** **scale + cost + latency**. A 2-second delay at checkout loses sales, and 1M calls/day makes token cost a line item.

## 🌐 Other domains
| Domain | Use case | Notes |
|---|---|---|
| Healthcare | Summarise doctor notes / discharge reports | HIPAA → local or self-hosted models. Ollama/HF on-prem |
| Field / offline | Assistants on ships, mines, defence sites | Ollama works **offline** after `pull` |
| SaaS products | AI features (summaries, smart replies) | OpenAI-compatible APIs let you swap vendors without a rewrite |
| FDE engagements | Quick PoC at a client site | Start with a hosted API for speed, move to self-hosted when the client's security team signs off |

## Example scenario
> A bank's credit team uploads a 40-page loan file → a Python service loads it, checks token count (chunks if > context window) → calls a **self-hosted Qwen** via an OpenAI-compatible endpoint with `temperature=0.1` → returns a 10-bullet risk summary → logs model name, token counts and latency for audit.
