# 🛠️ Hands-on Assignments

Short, interview-style builds that make the **tricky parts of each topic show up in real code**.
You write the code; each folder gives you a brief, a starter file with **function signatures only**, and checks to hit.

## How they work
- **Domain-agnostic:** each assignment reads a *domain pack* from [`datasets/`](datasets/). Switch domain with one env var, with no code change:
  ```bash
  DOMAIN=banking   python assignments/A02-triage-classifier/solution.py
  DOMAIN=ecommerce python assignments/A02-triage-classifier/solution.py
  ```
  To practise a new domain (HR, healthcare, telecom…), add one JSON file. See [datasets/README.md](datasets/README.md).
- **Time-boxed:** 45–90 min each. If you go over, write down what blocked you; that's interview material too.
- **Gotchas are hidden** in a collapsible block in each brief. Try first, then open it and compare.
- **Record results** in the "My results" table of each brief. Numbers like *"few-shot went from 8/12 to 11/12"* are what you quote in interviews.

## Index
| # | Assignment | Topics practised | Real problem it mirrors | Status |
|---|---|---|---|---|
| A01 | [LLM Gateway](A01-llm-gateway/README.md) | [01 LLM Calling](../topics/01-llm-calling/README.md) · [02 LangChain](../topics/02-langchain/README.md) | "Our LLM provider went down and nobody knows what we spend" | ⬜ |
| A02 | [Triage Classifier](A02-triage-classifier/README.md) | [02 LangChain](../topics/02-langchain/README.md) · [03 Prompting](../topics/03-prompting/README.md) | Routing thousands of support messages to the right team | ⬜ |
| A03 | [Structured Extraction](A03-structured-extraction/README.md) | [03 Prompting](../topics/03-prompting/README.md) | Turning messy emails/forms into validated records | ⬜ |
| A04 | [Guarded Support Chat](A04-guarded-support-chat/README.md) | [03 Prompting (Day 2)](../topics/03-prompting/README.md) · [02 LangChain](../topics/02-langchain/README.md) | Multi-turn assistant that must remember context and never break policy | ⬜ |
| A05 | [Bulk Content Pipeline](A05-bulk-content-pipeline/README.md) | [03 Prompting (Day 3)](../topics/03-prompting/README.md) · [02 LangChain](../topics/02-langchain/README.md) | Generating text for thousands of catalogue items on a rate-limited API, safely | ⬜ |
| A06 | [Ticket Enrichment Fan-out](A06-ticket-enrichment/README.md) | [03 Prompting (Day 4)](../topics/03-prompting/README.md) · [02 LangChain](../topics/02-langchain/README.md) | Summary, tags, sentiment and urgency for every ticket, fast, without one bad answer breaking the rest | ⬜ |
| A07 | [Safe Domain Tool Server](A07-domain-tool-server/README.md) | [04 MCP](../topics/04-mcp/README.md) · [03 Prompting](../topics/03-prompting/README.md) | Letting an AI assistant read internal data through MCP, without ever writing unconfirmed or obeying text inside the data | ⬜ |
| A08 | [Customer Memory](A08-customer-memory/README.md) | [05 Memory](../topics/05-memory/README.md) · [03 Prompting](../topics/03-prompting/README.md) | An assistant that remembers returning customers, never mixes them up and can delete their data | ⬜ |
| A09 | [Tool Loop by Hand](A09-tool-loop/README.md) | [06 Tool Calling](../topics/06-tool-calling/README.md) · [03 Prompting](../topics/03-prompting/README.md) | An assistant that reads live customer data and prepares changes, without crashing, leaking data or approving itself | ⬜ |
| A10 | [Chunking Lab](A10-chunking-lab/README.md) | [07 RAG](../topics/07-rag/README.md) | A policy chatbot gets the exceptions wrong: prove whether the right text reaches the model | ⬜ |

Status: ⬜ not started · 🟡 in progress · ✅ done

## Setup (once)
```bash
pip install -r assignments/requirements.txt
cp .env.example .env          # add GROQ_API_KEY
ollama pull qwen2.5:0.5b      # local fallback model (A01)
```

## Adding a new assignment
Copy [`_template/`](_template/) to `assignments/ANN-short-name/`, fill in the brief, and add a row above. Combine topics whenever a real problem needs more than one.
