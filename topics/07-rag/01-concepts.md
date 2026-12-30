# 1. Concepts — RAG

[← Back to topic](README.md)

## Topics covered
| # | Concept | One-line definition |
|---|---|---|
| 1 | RAG | Retrieval-Augmented Generation: find relevant text first, then let the LLM answer from it |
| 2 | Document loader | Reads a file or source and returns LangChain `Document` objects |
| 3 | `Document` | `page_content` (the text) + `metadata` (source, page, row…) |
| 4 | `DirectoryLoader` | Loads every matching file in a folder with the loader you choose |
| 5 | Chunking | Splitting long text into smaller pieces |
| 6 | `chunk_size` | Maximum size of a chunk: in **characters** by default, not tokens |
| 7 | `chunk_overlap` | How much text may be repeated between neighbouring chunks |
| 8 | `CharacterTextSplitter` | Splits on **one** separator |
| 9 | `RecursiveCharacterTextSplitter` | Tries paragraphs, then lines, then words, then characters. The usual default |
| 10 | Embedding ✨ | A list of numbers that represents the meaning of a text |
| 11 | Vector store ✨ | Database that finds the chunks closest in meaning to a question |
| 12 | Retriever ✨ | The component that returns the best chunks for a question |

✨ = not in class yet.

## Explanations

### Why RAG
An LLM doesn't know your private documents or anything after its training date. You could paste a whole document into the prompt, but that's slow, expensive, and limited by the context window. RAG sends only the parts that matter.

The class YouTube example shows the version **without** retrieval: the transcript goes straight into the prompt, cut to the first 10,000 characters.

### The pipeline
```
Once per document (indexing):  load → chunk → embed ✨ → store ✨
For every question:            embed question ✨ → retrieve ✨ → prompt + LLM → answer
```

### Loaders shown in class
| Loader | Input | You get |
|---|---|---|
| `PyPDFLoader` | PDF | One `Document` **per page** |
| `TextLoader` | `.txt` | One `Document` for the file |
| `CSVLoader` | CSV | One `Document` **per row**, as `column: value` lines |
| `JSONLoader` | JSON + a `jq` path | One `Document` per matched item |
| `Docx2txtLoader` | Word | One `Document` for the file; styles are lost |
| `DirectoryLoader` | Folder + pattern | All matching files, using the loader you pass |
| `YoutubeLoader` | Video URL | The transcript, not the video |

They all return the same type, so the steps after loading don't care where the text came from.

### Why metadata matters
`metadata` is how you show *"source: policy.pdf, page 4"*, filter by department or date, apply access rights, and delete old chunks when a file changes. Splitters copy it to every chunk.

### Why chunk
- **Better search:** a small piece about one subject matches a question better than a 40-page file.
- **Lower cost:** only a few chunks are sent, not the whole document.
- **Fits the limits** of the embedding model and the context window.

### Choosing the size
| | Small chunks | Large chunks |
|---|---|---|
| Match | Precise | Diluted by other subjects |
| Context | May miss the condition in the next sentence | More complete |
| Cost per question | Lower | Higher |

A common start is 500–1,000 **characters** with 10–20% overlap; then measure with real questions. Overlap helps when an important sentence falls on a boundary.

### Splitters
| Splitter | How it cuts | Use for |
|---|---|---|
| `CharacterTextSplitter` | One separator (class: `"\n"`); a longer piece stays too long | Simple, regular text |
| `RecursiveCharacterTextSplitter` | `"\n\n"` → `"\n"` → `" "` → `""` until it fits | Default choice |
| `MarkdownHeaderTextSplitter` ✨ | By heading; the headings go into metadata | Policies, wikis, docs |
| Token-based ✨ | Counts tokens instead of characters | Exact limits |
| Semantic ✨ | Where the meaning changes, using embeddings | Long mixed text; slower and costs more |

## Key terms
- **Indexing** — preparing documents: load, chunk, embed, store.
- **Grounding** — making the answer depend on given text, not on the model's memory.
- **top-k** (retrieval) — how many chunks to return. Not the same as the sampling setting `top_k`.
- **Hallucination** — a confident answer that the sources don't support.
