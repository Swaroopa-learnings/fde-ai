"""A10 — Chunking Lab. Fill in the TODOs.  Run:  DOMAIN=banking python solution.py   (no API key needed)"""
import json, os
from pathlib import Path

DATA = Path(__file__).parents[1] / "datasets"
PACK = json.loads((DATA / f"{os.getenv('DOMAIN', 'banking')}.json").read_text())
DOCS = DATA / PACK["rag"]["docs_dir"]
QUESTIONS = PACK["rag"]["questions"]       # question, evidence (exact text that answers it), source
SETTINGS = [(100, 0), (100, 20), (300, 0), (300, 60), (800, 120)]   # (chunk_size, chunk_overlap) in characters
K = 3


def load() -> list:
    """TODO: all files in DOCS -> list of Document. Loader chosen by extension; metadata['source'] = file name only."""
    raise NotImplementedError


def chunk(docs: list, size: int, overlap: int) -> list:
    """TODO: RecursiveCharacterTextSplitter; metadata must survive."""
    raise NotImplementedError


def intact(chunks: list, q: dict) -> bool:
    """TODO: True if one single chunk from q['source'] contains the whole evidence (ignore line breaks / extra spaces)."""
    raise NotImplementedError


def search(chunks: list, question: str, k: int = K) -> list:
    """TODO: keyword search: score = number of different question words in the chunk (lower case, no punctuation,
    skip very common words); return the k best."""
    raise NotImplementedError


def evaluate(size: int, overlap: int) -> dict:
    """TODO: {'chunks': n, 'intact': x, 'hit': y, 'context_chars': average characters sent per question};
    hit = one of the k returned chunks contains the whole evidence."""
    raise NotImplementedError


if __name__ == "__main__":
    print(f"{PACK['domain']} | {len(QUESTIONS)} questions | k={K}")
    for size, overlap in SETTINGS:
        print(size, overlap, evaluate(size, overlap))
