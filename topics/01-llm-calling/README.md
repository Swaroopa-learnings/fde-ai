# LLM Calling

| Field | Value |
|---|---|
| Topic ID | `01-llm-calling` |
| Class date(s) | 2026-12-02 → 2026-12-04 |
| Module / Week | Gen AI — Foundations |
| Code (self-contained) | [`practice.py`](code/practice.py) · [`practice.ipynb`](code/practice.ipynb) · [`requirements.txt`](code/requirements.txt) |
| Original source | [LLM-calling](https://github.com/CloudTechDevOps/GEN-AI/tree/main/LLM-calling) @ `bea2286`. *Reference only; may become private. Everything needed is copied here.* |
| Status | 🟢 Complete |
| Tags | #llm #api #sdk #groq #gemini #ollama #huggingface #open-weight |

## TL;DR
> Calling an LLM = sending an HTTP request with your **API key + model name + messages** and reading back generated text.
> You can do it **raw (HTTP)**, via a **provider SDK** (OpenAI / Groq / Gemini), or **locally** (Ollama / Hugging Face).
> Behaviour is tuned with **sampling parameters** (temperature, top_p, top_k, max tokens) and cost is measured in **tokens**.

## Sections
1. [Concepts](01-concepts.md) — what was covered, explained short & precise
2. [Code](02-code.md) — class code walkthrough ([`code/`](code/))
3. [Tricky & Important](03-tricky-and-important.md) — gotchas, edge cases, must-knows
4. [Real-World Use](04-real-world-use.md) — banking, e-commerce, other domains
5. [Interview Guide](05-interview-guide.md) — expected questions & crisp answers
6. [Technical Flow](06-technical-flow.md) — detailed end-to-end flow

## 🛠️ Hands-on
- [A01 — LLM Gateway](../../assignments/A01-llm-gateway/README.md): fallback, timeouts, token/cost tracking, context guard

## Related topics
- [02 — LangChain](../02-langchain/README.md) — one interface over all these providers
- [03 — Prompting](../03-prompting/README.md) — what to put *inside* the messages
