# 6. Technical Flow — RAG

[← Back to topic](README.md)

## Big picture
```mermaid
flowchart LR
    subgraph Indexing["Indexing: once per document"]
        F["PDF, Word, CSV,<br/>JSON, video"] --> L["Loader"]
        L --> D["Documents<br/>text + metadata"]
        D --> S["Splitter"]
        S --> C["Chunks"]
        C --> E["Embed ✨"]
        E --> V[("Vector store ✨")]
    end
    subgraph Answering["Answering: every question"]
        Q[Question] --> R["Retriever ✨"]
        V --> R
        R -->|"top-k chunks"| P["Prompt:<br/>context + question"]
        P --> M[LLM]
        M --> A["Answer + sources"]
    end
```
Class so far: from the files to the chunks. ✨ = still to come.

## Step-by-step flow
| Step | Component | What happens (technical) | Input → Output |
|---|---|---|---|
| 1 | Load | `PyPDFLoader` extracts the text of each page | `veera.pdf` → 7 `Document`s |
| 2 | Check | Look for empty pages and broken tables | documents → cleaned documents |
| 3 | Chunk | `split_documents` cuts the text and copies the metadata | 7 pages → 22 chunks (1000 / 150) |
| 4 | Embed ✨ | A model turns each chunk into a vector | text → list of numbers |
| 5 | Store ✨ | Vector + text + metadata are saved | → searchable index |
| 6 | Retrieve ✨ | The question is embedded with the **same** model; the closest chunks are returned | question → top-k chunks |
| 7 | Prompt | "Answer only from this context, cite the page, or say you don't know" | chunks + question → messages |
| 8 | Generate | The LLM writes the answer | → answer with sources |

## How the recursive splitter works
```
Text longer than chunk_size?
  └─ split on "\n\n" (paragraphs)
       └─ piece still too long? split on "\n" (lines)
            └─ still too long? split on " " (words)
                 └─ still too long? split between characters
Then join neighbouring pieces again while they fit in chunk_size,
and start the next chunk with the last pieces that fit in chunk_overlap.
```

## What one chunk carries
```python
Document(
    page_content="The federal budget deficit totaled $531 billion in the first four months of ...",
    metadata={"source": "data/veera.pdf", "page": 0, "total_pages": 7, ...},   # copied from the page
)
```
In production, add: document ID, version or date, section title, who may read it.

## Sequence: one question ✨
```mermaid
sequenceDiagram
    participant User
    participant App
    participant VS as Vector store
    participant LLM
    User->>App: "What was the deficit?"
    App->>VS: search(question, k=4, filter=user's access)
    VS-->>App: 4 chunks with source and page
    App->>LLM: rules + 4 chunks + question
    LLM-->>App: "$531 billion [page 1]"
    App-->>User: answer + link to the page
```

## Failure paths & handling
| Failure point | What happens | Handling |
|---|---|---|
| Scanned PDF | Empty text, no error | Count characters per page; OCR |
| Wrong file encoding | `TextLoader` fails or shows strange characters | Set `encoding="utf-8"`, or `autodetect_encoding=True` |
| One bad file in a folder | `DirectoryLoader` stops | `silent_errors=True`, and log what was skipped |
| Chunks too small | The answer is cut in half | Larger chunks, split by section |
| Chunks too large | Search is vague, cost is high | Smaller chunks |
| Right chunk not retrieved | "I don't know", or a wrong answer | Test retrieval alone; try hybrid search or a higher k |
| No chunk is relevant | The model answers from its own knowledge | Minimum score, and an explicit "I don't know" rule |
| Old version still indexed | An outdated answer that looks correct | Delete by document ID before adding the new version |

## Where it fits in a production stack
```
Sources (SharePoint, S3, website, database)
        │  scheduled job: new, changed, deleted
        ▼
Ingestion ── load → check / OCR → chunk → embed ──► vector store (text, vector, metadata, access)
                                                          ▲
User ── API (login) ── retriever with access filter ──────┘
                 └── prompt → LLM → answer + citations ──► logs, feedback, evaluation set
```
