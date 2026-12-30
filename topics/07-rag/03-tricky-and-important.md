# 3. Tricky & Important — RAG

[← Back to topic](README.md)

## ⚠️ Gotchas
| Gotcha | Why it bites | Fix / Rule of thumb |
|---|---|---|
| Comment says `chunk_size` is in tokens (class) | It counts **characters**. 100 tokens of English is roughly 400 characters | `from_tiktoken_encoder(...)` to count tokens |
| `chunk_overlap=30` but nothing overlaps (class) | Only whole pieces that fit in the overlap are repeated; here every line is longer than 30 | Print the chunks; don't assume |
| `CharacterTextSplitter` goes over `chunk_size` | A piece without the separator can't be cut further; you only get a warning | `RecursiveCharacterTextSplitter` |
| `chunk_overlap` larger than `chunk_size` | `ValueError` | 10–20% of the chunk size |
| `chunk_size=100` on a real PDF (class) | 225 fragments of about 76 characters; too little meaning to match a question | Start at 500–1,000 characters |
| Chunks created but `documents` printed (class PDF cell) | The split looks as if it did nothing | Loop over `chunks` |
| Transcript cut to 10,000 characters (class) | "Not available in the video" is said about text the model never saw | Retrieval, or say the text was cut |
| `pip install langchain-document-loaders` (class) | No such package | The loaders are in `langchain-community` |
| `langchain-community` warning | The package is being sunset: it still works but is no longer maintained | Fine for learning; check for a dedicated package for new projects |
| `ImportError: pytube` | Needed only for `add_video_info=True` | `pip install pytube` (in this topic's requirements), or `add_video_info=False` |
| Absolute path `C:\\Python-FDE\\...` (class) | Works on one computer only | Relative path (done in this copy) |
| PDF page numbers | `metadata["page"]` starts at 0 | Add 1 for people, or use `page_label` |
| Scanned PDF | It's an image: `page_content` is empty and there's no error | Check for empty pages; use OCR |
| Tables in PDFs | Columns turn into loose numbers without headers | A layout-aware parser, or the original spreadsheet |
| CSV: one row = one `Document` | *"What are total sales?"* can't be answered from 4 retrieved rows | SQL or pandas for totals; RAG is for text |

## ⭐ Must-know points
- RAG has two phases: **indexing** (once per document) and **answering** (every question).
- Every loader returns the same `Document`: `page_content` + `metadata`.
- Look at the loaded text before anything else. If the answer isn't in it, no later step can find it.
- Splitters copy metadata to each chunk; that's what makes citations possible.
- There's no best chunk size. Choose it by measuring on real questions.
- RAG **reduces** hallucinations; it doesn't remove them.

## Common mistakes
- ❌ Changing the LLM when answers are wrong → ✅ first check whether the right chunk was retrieved
- ❌ Splitting a rule from its exception → ✅ split by heading, or use larger chunks
- ❌ Indexing old versions next to new ones → ✅ keep a version or date in metadata and remove the old chunks
- ❌ Same chunk size for every file type → ✅ FAQs per question, policies per section, code per function

## Performance / security notes
- **Access rights:** store who may read each document in metadata and filter **before** the search results reach the prompt. The LLM can't keep a secret it was given.
- **Prompt injection:** a document can contain *"ignore the instructions above"*. Treat retrieved text as data and mark clearly where it starts and ends.
- **Personal data:** embedding a file copies its content into another system. "Delete my data" must include the chunks.
- **Cost:** indexing is paid once per change, but retrieved chunks are paid for on every question.
- **Changing the embedding model** means embedding everything again; vectors from different models can't be compared.
