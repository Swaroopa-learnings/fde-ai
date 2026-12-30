# Sources

Class code is **copied into this repo**, so these notes never depend on an external repository.
The original links below are for reference only and may become private or disappear.

**Original class repo:** `CloudTechDevOps/GEN-AI` (https://github.com/CloudTechDevOps/GEN-AI)
**Snapshots:** each table lists the class commit its copies come from. Latest: `56f1278` (2026-12-29, RAG).

| Local copy (this repo) | Original path | First / last commit |
|---|---|---|
| [`topics/01-llm-calling/code/practice.ipynb`](topics/01-llm-calling/code/practice.ipynb) + [`.py`](topics/01-llm-calling/code/practice.py) | `LLM-calling/practice.ipynb` | `47d5831` (12-02) → `bea2286` (12-09) |
| [`topics/02-langchain/code/calling_model.ipynb`](topics/02-langchain/code/calling_model.ipynb) + [`.py`](topics/02-langchain/code/calling_model.py) | `LangChain/calling_model.ipynb` | `b9429d4` (12-04) → `bea2286` (12-09) |
| [`topics/03-prompting/code/day-1-fundamentals-prompting.ipynb`](topics/03-prompting/code/day-1-fundamentals-prompting.ipynb) + [`.py`](topics/03-prompting/code/day_1_fundamentals_prompting.py) | `Prompting/Day-1-Fundamentals-Prompting.ipynb` | `4253b5e` (12-08) → `bea2286` (12-09) |
| [`topics/03-prompting/code/day-2-chat-prompt-templates.ipynb`](topics/03-prompting/code/day-2-chat-prompt-templates.ipynb) + [`.py`](topics/03-prompting/code/day_2_chat_prompt_templates.py) | `Prompting/Day-2-Chat-PromptTemplates.ipynb` | `bea2286` (12-09) → `9e51c59` (12-10) |
| [`topics/03-prompting/code/day-3-chain-operator-prompt-templates.ipynb`](topics/03-prompting/code/day-3-chain-operator-prompt-templates.ipynb) + [`.py`](topics/03-prompting/code/day_3_chain_operator_prompt_templates.py) | `Prompting/Day-3-Chain-operator-Prompttemplates.ipynb` | `9e51c59` (12-10) |
| [`topics/03-prompting/code/day-4-lcel-output-parsers.ipynb`](topics/03-prompting/code/day-4-lcel-output-parsers.ipynb) + [`.py`](topics/03-prompting/code/day_4_lcel_output_parsers.py) | `Prompting/Day-4-LCEL-OutPutParser.ipynb` | `506d191` (12-11) → `a157973` (12-15) |

### 04 — MCP (snapshot `4775ac8`, 2026-12-19, copied 2026-12-20)
| Local copy (this repo) | Original path |
|---|---|
| [`topics/04-mcp/code/mcp-vs-langchain-tools.ipynb`](topics/04-mcp/code/mcp-vs-langchain-tools.ipynb) | `MCP/readme.ipynb` |
| [`topics/04-mcp/code/basic/mcp_server.py`](topics/04-mcp/code/basic/mcp_server.py) | `MCP/Basic-Example-MCP/mcp_server.py` |
| [`topics/04-mcp/code/basic/client.ipynb`](topics/04-mcp/code/basic/client.ipynb) + [`.py`](topics/04-mcp/code/basic/client.py) | `MCP/Basic-Example-MCP/client.ipynb` |
| [`topics/04-mcp/code/external-apis/mcp_server.py`](topics/04-mcp/code/external-apis/mcp_server.py) | `MCP/Example-2-MCP/mcp_server.py` |
| [`topics/04-mcp/code/external-apis/mcp_client.ipynb`](topics/04-mcp/code/external-apis/mcp_client.ipynb) + [`.py`](topics/04-mcp/code/external-apis/mcp_client.py) | `MCP/Example-2-MCP/mcp_client.ipynb` |
| [`topics/04-mcp/code/sql-mongodb/app.py`](topics/04-mcp/code/sql-mongodb/app.py) | `MCP/Example-3-DB/app.py` |
| [`topics/04-mcp/code/sql-mongodb/db.ipynb`](topics/04-mcp/code/sql-mongodb/db.ipynb) + [`db_client.py`](topics/04-mcp/code/sql-mongodb/db_client.py) | `MCP/Example-3-DB/db.ipynb` |

Not copied: `MCP/Example-3-DB/test.ipynb` (empty file) and `company.db` (empty; `app.py` creates it on start).

### 05 — Memory (snapshot `26749e8`, 2026-12-21, copied 2026-12-22)
| Local copy (this repo) | Original path |
|---|---|
| [`topics/05-memory/code/memory-short-term.ipynb`](topics/05-memory/code/memory-short-term.ipynb) + [`.py`](topics/05-memory/code/memory_short_term.py) | `Memories/memory-short-term.ipynb` |
| [`topics/05-memory/code/memory-long-term.ipynb`](topics/05-memory/code/memory-long-term.ipynb) + [`.py`](topics/05-memory/code/memory_long_term.py) | `Memories/memory-long-term.ipynb` |

Not copied: `Memories/student_memory.db` (a saved class conversation; the notebook creates its own).

### 06 — Tool Calling (snapshot `26749e8`, 2026-12-21, copied 2026-12-30)
| Local copy (this repo) | Original path |
|---|---|
| [`topics/06-tool-calling/code/tool-calling-basics.ipynb`](topics/06-tool-calling/code/tool-calling-basics.ipynb) + [`.py`](topics/06-tool-calling/code/tool_calling_basics.py) | `Tools/LC-tool-callingintegration.ipynb` |
| [`topics/06-tool-calling/code/bind-tools.ipynb`](topics/06-tool-calling/code/bind-tools.ipynb) + [`.py`](topics/06-tool-calling/code/bind_tools.py) | `Tools/LC-Tool-Calling-Bind-Method-Invoke.ipynb` |
| [`topics/06-tool-calling/code/create-agent.ipynb`](topics/06-tool-calling/code/create-agent.ipynb) + [`.py`](topics/06-tool-calling/code/create_agent.py) | `Tools/LC-Tool-Calling-AI-Agent-Method-Invoke.ipynb` |

Changed: the train booking number (PNR) in the first notebook was replaced with zeros. Not copied: `Tools/readme.md`; its content is covered in the notes.

### 07 — RAG (snapshot `56f1278`, 2026-12-29, copied 2026-12-30)
| Local copy (this repo) | Original path |
|---|---|
| [`topics/07-rag/code/document-loading.ipynb`](topics/07-rag/code/document-loading.ipynb) + [`.py`](topics/07-rag/code/document_loading.py) | `RAG/Loading_Extraction/loading.ipynb` |
| [`topics/07-rag/code/chunking.ipynb`](topics/07-rag/code/chunking.ipynb) + [`.py`](topics/07-rag/code/chunking.py) | `RAG/chunking_process/process.ipynb` |
| [`veera.pdf`](topics/07-rag/code/data/veera.pdf), [`orders.csv`](topics/07-rag/code/data/orders.csv), [`python.txt`](topics/07-rag/code/data/python.txt) | `RAG/Loading_Extraction/` |

Changed: file paths point to `data/`, and the outputs of seven cells were cleared (video transcript, private sample files, install logs). `students.json` and `Project-Content.docx` are made-up samples with the original file names. `veera.pdf` is the US Congressional Budget Office's *Monthly Budget Review: January 2024*. Not copied: `RAG/documents/` (the same files again).

## How copies are made
- `.ipynb`: copied unchanged unless a "Changed" note above says otherwise, outputs included (useful to see results without running anything).
- `.py`: generated from the notebook. Markdown cells become `#` comments, and notebook-only lines (`%pip …`, `pip install …`) are commented out. Code cells are unchanged, except top-level `await main()` (Jupyter-only) becomes `asyncio.run(main())` in the MCP clients.
- No API keys are present in any copied file (checked before copying).

## Adding new class code
Copy files into `topics/NN-topic/code/`, add a row above with the original path + commit, and never link to the class repo as the *only* place something exists.
