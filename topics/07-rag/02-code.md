# 2. Code — RAG

[← Back to topic](README.md)

**Code (self-contained, in this repo):** [`code/`](code/) · [`code/requirements.txt`](code/requirements.txt)

| Notebook | `.py` copy | Shows |
|---|---|---|
| [`document-loading.ipynb`](code/document-loading.ipynb) | [`document_loading.py`](code/document_loading.py) | Loaders for PDF, text, CSV, JSON, Word, a folder and YouTube; questions about a video |
| [`chunking.ipynb`](code/chunking.ipynb) | [`chunking.py`](code/chunking.py) | `CharacterTextSplitter` and `RecursiveCharacterTextSplitter` |

<sub>Original: [GEN-AI › RAG](https://github.com/CloudTechDevOps/GEN-AI/tree/main/RAG) @ `56f1278`, reference only (may become private). Changed in this copy: file paths point to `data/`, some outputs were cleared, and `students.json` and `Project-Content.docx` are small made-up samples.</sub>

## How to run
Chunking and the file loaders need no API key. The YouTube part needs internet and `GROQ_API_KEY`.
```bash
pip install -r topics/07-rag/code/requirements.txt
```
```bash
cd topics/07-rag/code && python chunking.py
```
```bash
cd topics/07-rag/code && python document_loading.py
```

---
## 1. Load a PDF
```python
loader = PyPDFLoader("data/veera.pdf")
documents = loader.load()

documents[0].page_content      # the text of page 1
documents[0].metadata          # {'source': 'data/veera.pdf', 'total_pages': 7, 'page': 0, 'page_label': '1', ...}
```
**Observed:** 7 `Document`s, one per page. `page` starts at 0, so the class code prints `metadata["page"] + 1`.

## 2. Other files
```python
TextLoader("data/python.txt").load()            # 1 Document
CSVLoader("data/orders.csv").load()             # 100 Documents, one per row; metadata has 'row'
Docx2txtLoader("data/Project-Content.docx").load()
JSONLoader(file_path="data/students.json", jq_schema=".[]", text_content=False).load()
```
- `jq_schema=".[]"` means "each item of the list".
- `text_content=False` is needed because each item is an object, not a string.

## 3. A whole folder
```python
loaders = {".pdf": PyPDFLoader, ".txt": TextLoader, ".docx": Docx2txtLoader}

all_documents = []
for extension, loader_class in loaders.items():
    loader = DirectoryLoader("data/", glob=f"**/*{extension}", loader_cls=loader_class)
    all_documents.extend(loader.load())
```
**Observed:** 9 `Document`s: 7 PDF pages + 1 text + 1 Word. Adding a file type is one more entry in the dict.

## 4. Ask about a video (no retrieval yet)
```python
documents = YoutubeLoader.from_youtube_url(video_url, add_video_info=True).load()
video_content = documents[0].page_content[:10000]

prompt = f"""Answer questions ONLY using the following video transcript.
If the answer is not available in the transcript, clearly say: "This information is not available in the video."
VIDEO TRANSCRIPT: {video_content}
QUESTION: {question}"""
```
"Only from this text, otherwise say you don't know" is the core of every RAG prompt.

⚠️ This transcript has 54,627 characters, and only the first 10,000 are sent. So *"not available in the video"* may be wrong: it can mean "not in the first 18%". Retrieval solves this by searching **all** of it.

## 5. Split text
```python
splitter = CharacterTextSplitter(separator="\n", chunk_size=100, chunk_overlap=30)
splitter = RecursiveCharacterTextSplitter(chunk_size=100, chunk_overlap=30)
chunks = splitter.split_text(text)              # list of str
chunks = splitter.split_documents(documents)    # list of Document, metadata kept
```
**Observed:** both give the same three chunks (72, 46 and 61 characters) for the four-line class text, with **no** overlap. The lines are 33 to 61 characters long, and a splitter repeats only whole pieces that fit in the overlap of 30.

With one long sentence, `chunk_size=50, chunk_overlap=15`, the overlap is visible:
```
The refund window is thirty days from delivery and
                                     delivery and it applies to unused items in the
                                                                       items in the original packaging only.
```

### Size changes everything
The 7-page class PDF with the recursive splitter:
| `chunk_size` / overlap | Chunks | Average length |
|---|---|---|
| 100 / 20 (class) | 225 | 76 characters: half a sentence |
| 500 / 50 | 41 | 427 |
| 1000 / 150 | 22 | 855 |
| 2000 / 200 | 12 | 1,499 |

---
## ✨ Count tokens instead of characters (not in class)
```python
RecursiveCharacterTextSplitter.from_tiktoken_encoder(
    encoding_name="o200k_base", chunk_size=100, chunk_overlap=20)     # 57 chunks for the same PDF
```

## ✨ The rest of the pipeline (not in class yet)
```python
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import OllamaEmbeddings                 # pip install langchain-ollama; ollama pull nomic-embed-text

docs   = PyPDFLoader("data/veera.pdf").load()
chunks = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150).split_documents(docs)

store = InMemoryVectorStore(OllamaEmbeddings(model="nomic-embed-text"))
store.add_documents(chunks)                                   # embed + store

question = "How big was the deficit in the first four months of fiscal year 2024?"
hits = store.similarity_search(question, k=4)                 # retrieve
context = "\n\n".join(f"[page {d.metadata['page'] + 1}] {d.page_content}" for d in hits)

llm.invoke(f"""Answer ONLY from the context and cite the page. If it isn't there, say you don't know.
CONTEXT:
{context}
QUESTION: {question}""")
```

<sub>Loaders and splitters were run on 2026-12-30 (langchain-community 0.4.2, text-splitters 1.2.0). The ✨ pipeline code was checked up to the prompt with placeholder embeddings, so its search quality is not tested.</sub>
