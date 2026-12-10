# 5. Interview Guide — LangChain

[← Back to topic](README.md)

## 30-second pitch
> "LangChain is an open-source framework that puts a standard Runnable interface over LLMs and the pieces around them: prompts, memory, tools, retrievers, parsers. With `init_chat_model` I can switch between Gemini, OpenAI or a Groq-hosted open model by changing a string, and with `with_fallbacks` I get multi-provider failover. That makes apps portable and resilient, which matters a lot at client sites with strict vendor rules."

## Basic
<details><summary><b>Q1.</b> What is LangChain and why use it instead of the provider SDK?</summary>

**A:** A framework for building LLM applications. Over a raw SDK it gives (1) one interface across providers, (2) reusable components such as prompt templates, memory, tools, RAG and parsers, (3) composition with LCEL (`prompt | model | parser`), and (4) built-in batching, streaming, retries, fallbacks and tracing.
</details>

<details><summary><b>Q2.</b> What does <code>init_chat_model</code> do?</summary>

**A:** It's a factory that returns the right chat-model class for the given `model_provider` (e.g. `ChatGroq`), reading the API key from env vars. You pass the model name plus optional params like `temperature`, `max_tokens`, `timeout`.
</details>

<details><summary><b>Q3.</b> What does <code>.invoke()</code> return?</summary>

**A:** An `AIMessage` with `.content` (str or list of content blocks), `.text` (plain text), `.usage_metadata` (standardised token counts) and `.response_metadata` (provider details).
</details>

## Intermediate
<details><summary><b>Q4.</b> How do fallbacks work? When do they NOT help?</summary>

**A:** `primary.with_fallbacks([b, c])` tries the primary and on an exception tries `b`, then `c`. They don't help for bad-quality answers (no exception) unless you add a validator that raises. They can also add latency if the primary retries a lot before failing.
</details>

<details><summary><b>Q5.</b> invoke vs batch vs stream?</summary>

**A:** `invoke` = one input → one output. `batch` = list of inputs processed concurrently. `stream` = yields chunks as tokens arrive (better UX for chat). Async versions: `ainvoke`, `abatch`, `astream`.
</details>

<details><summary><b>Q6.</b> Why might <code>response.content[0]["text"]</code> break?</summary>

**A:** `content` is a list of blocks only for some providers (e.g. Gemini). For Groq/OpenAI it's a string, so `content[0]` is a character and `["text"]` raises. Use `response.text`. This often shows up when a fallback model answers.
</details>

## Advanced / Scenario-based
<details><summary><b>Q7.</b> A client says "we might move from OpenAI to Bedrock next quarter." How do you design for that?</summary>

**A:** Keep the model and provider in config, create models only through `init_chat_model`, parse output provider-agnostically (`.text`, structured output), keep prompts in templates rather than provider-specific code, and add an evaluation suite so we can verify quality before switching.
</details>

<details><summary><b>Q8.</b> How would you make an LLM feature highly available?</summary>

**A:** Fallbacks across providers and regions, short timeouts and limited retries on the primary, circuit breakers, caching for repeated prompts, rate limiting on our side, monitoring of which model served each request, and checking that every fallback model is approved for the data being sent.
</details>

<details><summary><b>Q9.</b> Downsides of LangChain?</summary>

**A:** Extra abstraction and dependencies (version conflicts), fast-moving APIs, and harder debugging without tracing. For a single-provider one-off script the plain SDK can be simpler. Use LangChain when you need portability, composition or its ecosystem.
</details>

## Follow-ups to expect
- "What is LCEL?" → pipe syntax to chain runnables: `prompt | model | parser`.
- "What is LangGraph?" → LangChain's library for stateful, multi-step agent workflows (installed with `langchain` 1.x).
- "How do you trace calls?" → LangSmith or callbacks.

## Red flags to avoid saying
- "LangChain is a model" or "LangChain hosts models."
- "Fallbacks fix wrong answers."
