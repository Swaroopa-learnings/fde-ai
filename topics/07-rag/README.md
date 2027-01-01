# RAG (Retrieval-Augmented Generation)

| Field | Value |
|---|---|
| Topic ID | `07-rag` |
| Class date(s) | 2026-12-28 → 12-29 (so far: loading and chunking) |
| Module / Week | Gen AI — RAG |
| Code (self-contained) | [`code/`](code/): loading and chunking notebooks + `.py` copies, sample files in [`code/data/`](code/data/) · [`requirements.txt`](code/requirements.txt) |
| Original source | [RAG](https://github.com/CloudTechDevOps/GEN-AI/tree/main/RAG) @ `56f1278`. *Reference only; may become private. Everything needed is copied here.* |
| Status | 🟡 In progress: embeddings, vector stores and retrieval not covered in class yet |
| Tags | #rag #document-loader #chunking #text-splitter #metadata |

## TL;DR
> RAG = **find** the relevant text in your documents, **add** it to the prompt, and let the LLM answer from it.
> In class so far: **load** files (PDF, text, CSV, JSON, Word, YouTube) into `Document` objects (`page_content` + `metadata`), then **chunk** them into small overlapping pieces.
> The next steps are embedding the chunks, storing them and searching them; they're summarised here and marked ✨. Bad loading or chunking can't be fixed later by a better model.

## Sections
1. [Concepts](01-concepts.md) — what was covered, explained short & precise
2. [Code](02-code.md) — class code walkthrough ([`code/`](code/))
3. [Tricky & Important](03-tricky-and-important.md) — gotchas, edge cases, must-knows
4. [Real-World Use](04-real-world-use.md) — banking, e-commerce, other domains
5. [Interview Guide](05-interview-guide.md) — expected questions & crisp answers
6. [Technical Flow](06-technical-flow.md) — detailed end-to-end flow

## 🛠️ Hands-on
- [A10 — Chunking Lab](../../assignments/A10-chunking-lab/README.md): load mixed files, chunk them, and measure which settings find the answer. No API key needed

## Related topics
- [01 — LLM Calling](../01-llm-calling/README.md) — tokens and the context window, the reason chunks exist
- [05 — Memory](../05-memory/README.md) — same idea (find text, add it to the prompt), different source
- [06 — Tool Calling](../06-tool-calling/README.md) — search can be offered to an agent as a tool
