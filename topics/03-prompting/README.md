# Prompting

| Field | Value |
|---|---|
| Topic ID | `03-prompting` |
| Class date(s) | Day 1: 2026-12-08 · Day 2: 2026-12-09 · Day 3: 2026-12-10 · Day 4: 2026-12-11 |
| Module / Week | Gen AI — Prompt Engineering |
| Code (self-contained) | [`code/`](code/): Day 1–4 as `.py` and `.ipynb` · [`requirements.txt`](code/requirements.txt) |
| Original source | [Prompting](https://github.com/CloudTechDevOps/GEN-AI/tree/main/Prompting) @ `a157973`. *Reference only; may become private. Everything needed is copied here.* |
| Status | 🟢 Complete (Day 1–4) |
| Tags | #prompting #zero-shot #few-shot #prompt-design #ChatPromptTemplate #MessagesPlaceholder #LCEL #chains #PromptTemplate #OutputParser #RunnableParallel |

## TL;DR
> A prompt is the **instruction** you give an LLM to get the output you want.
> **Day 1:** shot-based prompting (zero / one / few-shot) and 5 prompt-design techniques: role, context, instruction, constraint, structure.
> **Day 2:** LangChain `ChatPromptTemplate` builds reusable multi-role prompts (system / human / ai) with `{variables}` and `placeholder` for chat history.
> **Day 3:** chains: `template | model` pipes one step into the next (LCEL). `PromptTemplate` = plain-text template; `.format()` → str, `.invoke()` → PromptValue.
> **Day 4:** output parsers turn the model's `AIMessage` into a `str`, list, dict or object (`prompt | model | parser`). `RunnableParallel` runs several chains on the same input at once.

## Sections
1. [Concepts](01-concepts.md) — what was covered, explained short & precise
2. [Code](02-code.md) — class code walkthrough ([`code/`](code/))
3. [Tricky & Important](03-tricky-and-important.md) — gotchas, edge cases, must-knows
4. [Real-World Use](04-real-world-use.md) — banking, e-commerce, other domains
5. [Interview Guide](05-interview-guide.md) — expected questions & crisp answers
6. [Technical Flow](06-technical-flow.md) — detailed end-to-end flow

## 🛠️ Hands-on
- [A02 — Triage Classifier](../../assignments/A02-triage-classifier/README.md): zero vs few-shot, label definitions, injection (Day 1)
- [A03 — Structured Extraction](../../assignments/A03-structured-extraction/README.md): structured + constraint prompting, nulls over guesses (Day 1)
- [A04 — Guarded Support Chat](../../assignments/A04-guarded-support-chat/README.md): `ChatPromptTemplate`, placeholder history, policy tests (Day 2)
- [A05 — Bulk Content Pipeline](../../assignments/A05-bulk-content-pipeline/README.md): chains, `PromptTemplate` vs `ChatPromptTemplate`, loop vs `batch`, partial failures (Day 3)
- [A06 — Ticket Enrichment Fan-out](../../assignments/A06-ticket-enrichment/README.md): output parsers, format instructions, `RunnableParallel`, parser vs structured output (Day 4)

## Related topics
- [01 — LLM Calling](../01-llm-calling/README.md) — temperature / top_p used in the prompting examples
- [02 — LangChain](../02-langchain/README.md) — `init_chat_model` + `.invoke()` used throughout
