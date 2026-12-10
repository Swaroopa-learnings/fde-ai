# 5. Interview Guide — LLM Calling

[← Back to topic](README.md)

## 30-second pitch
> "Calling an LLM is an authenticated HTTP request carrying a model name and a list of role-tagged messages. You can make it raw, through a vendor SDK, or through an OpenAI-compatible endpoint that lets you swap providers by changing the base URL. I choose between hosted closed models, hosted open-weight models and self-hosted open-weight models based on data sensitivity, latency, cost and quality, and I tune output with temperature/top_p and cap it with max tokens."

## Basic
<details><summary><b>Q1.</b> What's the difference between calling an LLM with and without an SDK?</summary>

**A:** Without an SDK you build the HTTP request yourself: URL, `Authorization: Bearer` header, JSON body, error handling and parsing. An SDK wraps all of that and adds typed responses, retries, timeouts and streaming helpers. Raw HTTP is useful for languages without an SDK or for debugging.
</details>

<details><summary><b>Q2.</b> Open-weight vs closed-weight model?</summary>

**A:** Open-weight models publish their weights (Llama, Qwen, Gemma, gpt-oss), so you can download, self-host and fine-tune them. Closed-weight models (GPT, Gemini, Claude) are only reachable through the vendor's API. Open gives control and data privacy but you run the infrastructure. Closed gives convenience and usually top quality. An open-weight model can still be used through a hosted provider like Groq.
</details>

<details><summary><b>Q3.</b> What do temperature, top_p and top_k do?</summary>

**A:** They control sampling of the next token. Temperature sharpens (low) or flattens (high) the probability distribution. top_k keeps only the K most likely tokens. top_p keeps the smallest set of tokens whose cumulative probability reaches P. Low values give deterministic, factual output. High values give creative output. Tune one at a time.
</details>

<details><summary><b>Q4.</b> What is a token and why does it matter?</summary>

**A:** A token is a sub-word unit the model reads and writes (~¾ of a word). It drives **cost** (billed per input + output token), **latency** (more output tokens means slower), and **limits** (context window).
</details>

## Intermediate
<details><summary><b>Q5.</b> What does "OpenAI-compatible API" mean and why is it useful?</summary>

**A:** The provider accepts the same request/response schema as OpenAI's API. You can use the OpenAI SDK with a different `base_url` and key (e.g. Groq, vLLM, Ollama's `/v1`). This avoids vendor lock-in and makes switching providers a config change.
</details>

<details><summary><b>Q6.</b> LLM APIs are stateless. How does a chatbot remember the conversation?</summary>

**A:** The client resends the conversation history (system + previous user/assistant messages) on every call. Long histories cost more tokens and can exceed the context window, so you truncate, summarise or retrieve only the relevant turns.
</details>

<details><summary><b>Q7.</b> What happens if your input exceeds the context window?</summary>

**A:** Depends on the provider. Most hosted APIs return an error. **Ollama silently truncates** to `num_ctx`, so the model answers from partial input. Always count tokens and chunk or summarise long documents.
</details>

## Advanced / Scenario-based
<details><summary><b>Q8.</b> A bank client wants a GenAI document summariser but says no customer data may leave their network. What do you propose?</summary>

**A:** Self-host an open-weight instruct model (e.g. Qwen/Llama) on their GPUs or private cloud behind an OpenAI-compatible server (vLLM; Ollama for the PoC). Keep `temperature` low, log metadata but not raw PII, and add auth and rate limiting in front. Benchmark quality against a closed model on **non-sensitive** samples to set expectations.
</details>

<details><summary><b>Q9.</b> Your app calls a hosted LLM and gets intermittent 429s and timeouts in production. What do you do?</summary>

**A:** Exponential backoff with jitter on 429/5xx, client timeouts, a fallback model or provider (see [LangChain fallbacks](../02-langchain/README.md)), request queuing/rate limiting on our side, caching repeated prompts, and monitoring of error rate and latency per provider.
</details>

<details><summary><b>Q10.</b> How would you choose between Groq, Ollama and Hugging Face?</summary>

**A:** **Groq**: managed, very low latency, open-weight models, no infrastructure; data does go to Groq. **Ollama**: easiest local/offline runtime, great for PoCs and private data, limited by local hardware. **Hugging Face**: the model hub plus `transformers` for full control and fine-tuning, or Inference Endpoints for hosted serving.
</details>

## Follow-ups to expect
- "How do you keep API keys safe?" → `.env` locally, a secret manager (AWS Secrets Manager / Vault) in prod, never in git, rotate them.
- "How do you estimate cost?" → avg input tokens + avg output tokens × price × calls/day.
- "Is temperature 0 deterministic?" → Mostly, but not guaranteed (GPU non-determinism, batching).

## Red flags to avoid saying
- "Open-weight models are always private." (Not when hosted by a third party.)
- "The model remembers previous calls." (APIs are stateless.)
- Hard-coding keys in code samples on a whiteboard.
