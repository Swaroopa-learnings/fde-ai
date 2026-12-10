# LangChain

| Field | Value |
|---|---|
| Topic ID | `02-langchain` |
| Class date(s) | 2026-12-04 |
| Module / Week | Gen AI — Frameworks |
| Code (self-contained) | [`calling_model.py`](code/calling_model.py) · [`calling_model.ipynb`](code/calling_model.ipynb) · [`requirements.txt`](code/requirements.txt) |
| Original source | [LangChain](https://github.com/CloudTechDevOps/GEN-AI/tree/main/LangChain) @ `bea2286`. *Reference only; may become private. Everything needed is copied here.* |
| Status | 🟢 Complete (intro: model calling + fallbacks) |
| Tags | #langchain #init_chat_model #fallbacks #multi-provider |

## TL;DR
> LangChain is an open-source framework for building GenAI apps. It puts **one common interface** over many LLM providers and connects models to prompts, memory, tools, APIs and DBs.
> `init_chat_model("model", model_provider="...")` + `.invoke()` replaces the SDK-specific code from [LLM Calling](../01-llm-calling/README.md).
> `.with_fallbacks([...])` gives automatic failover across providers.

## Sections
1. [Concepts](01-concepts.md) — what was covered, explained short & precise
2. [Code](02-code.md) — class code walkthrough ([`code/`](code/))
3. [Tricky & Important](03-tricky-and-important.md) — gotchas, edge cases, must-knows
4. [Real-World Use](04-real-world-use.md) — banking, e-commerce, other domains
5. [Interview Guide](05-interview-guide.md) — expected questions & crisp answers
6. [Technical Flow](06-technical-flow.md) — detailed end-to-end flow

## 🛠️ Hands-on
- [A01 — LLM Gateway](../../assignments/A01-llm-gateway/README.md): `init_chat_model`, fallbacks, which model answered
- [A02 — Triage Classifier](../../assignments/A02-triage-classifier/README.md): templates + `with_structured_output`
- [A04 — Guarded Support Chat](../../assignments/A04-guarded-support-chat/README.md): `prompt | model` with history

## Related topics
- [01 — LLM Calling](../01-llm-calling/README.md) — what LangChain abstracts away
- [03 — Prompting](../03-prompting/README.md) — `ChatPromptTemplate` is a LangChain component
