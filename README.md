# 📘 FDE Course Notes

Quick-reference notes for my Forward Deployed Engineer (FDE) course — one folder per topic, same 6 sections every time.

## How it's organised
```
fde-ai/
├── README.md                 ← you are here (index of all topics)
├── GLOSSARY.md               ← every term, A–Z, one line each
├── SOURCES.md                ← where each copied file came from (originals are reference only)
├── .env.example              ← API key names; copy to .env (never committed)
├── topics/
│   ├── _template/            ← copied for every new topic (edit this to add sections)
│   └── NN-topic-name/
│       ├── README.md                    TL;DR + metadata + links
│       ├── 01-concepts.md               topics covered, short & precise
│       ├── 02-code.md                   class code walkthrough
│       ├── code/                        class code copied in (.py + .ipynb + requirements.txt)
│       ├── 03-tricky-and-important.md   gotchas & must-knows
│       ├── 04-real-world-use.md         banking / e-commerce / other
│       ├── 05-interview-guide.md        expected Q&A
│       └── 06-technical-flow.md         detailed technical flow + diagrams
├── assignments/              ← hands-on, interview-style builds (you write the code)
│   ├── datasets/             domain packs (banking, ecommerce…), same code for every domain
│   └── ANN-name/             README.md (brief + checks) + solution.py (signatures only)
├── daily-log/                ← one file per class day, links to topics covered
├── cheatsheets/              ← cross-topic one-pagers (e.g. git, SQL, HTTP codes)
├── assets/diagrams/          ← images / exported diagrams
└── scripts/new-topic.sh      ← scaffolds a new topic + daily log + index entry
```

## Self-contained by design
Everything needed to read **and run** the notes lives in this repo. Class code is **copied** into each topic's `code/` folder, both as the original notebook and as plain `.py`. Links to the original class repo are kept for reference only and may stop working. See [SOURCES.md](SOURCES.md).

## Daily workflow
```bash
./scripts/new-topic.sh "REST APIs"          # creates topics/NN-rest-apis + daily log + index row
# ...fill in the 6 sections, copy class code into topics/NN-rest-apis/code/
git add -A && git commit -m "Day N: REST APIs" && git push
```

## Adding a new section later
1. Add a file to `topics/_template/` (e.g. `07-hands-on-lab.md`) and link it in `topics/_template/README.md`.
2. New topics get it automatically. For existing topics: `./scripts/new-topic.sh --sync` copies missing section files into every topic.

## Hands-on
See [assignments/](assignments/README.md): 10 short builds (LLM gateway, triage classifier, structured extraction, guarded chat, bulk content pipeline, ticket enrichment, safe MCP tool server, customer memory, tool loop by hand, chunking lab) that reuse the same code across banking, e-commerce or any domain you add.

## Topic index
<!-- TOPIC-INDEX:START -->

| # | Topic | Date | Status |
|---|---|---|---|
| 01 | [LLM Calling](topics/01-llm-calling/README.md) | 2026-12-02 → 12-04 | 🟢 |
| 02 | [LangChain](topics/02-langchain/README.md) | 2026-12-04 | 🟢 |
| 03 | [Prompting](topics/03-prompting/README.md) | 2026-12-08 → 12-11 | 🟢 |
| 04 | [MCP](topics/04-mcp/README.md) | 2026-12-19 | 🟢 |
| 05 | [Memory](topics/05-memory/README.md) | 2026-12-21 | 🟢 |
| 06 | [Tool Calling](topics/06-tool-calling/README.md) | 2026-12-15 → 12-18 | 🟢 |
| 07 | [RAG](topics/07-rag/README.md) | 2026-12-28 → 12-29 | 🟡 |

<!-- TOPIC-INDEX:END -->
