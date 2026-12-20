"""A06 — Ticket Enrichment Fan-out. Fill in the TODOs.  Run:  DOMAIN=banking python solution.py"""
import json, os, time
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
PACK = json.loads((Path(__file__).parents[1] / "datasets" / f"{os.getenv('DOMAIN', 'banking')}.json").read_text())
MESSAGES = [case["text"] for case in PACK["triage"]["eval"]]   # reuse A02's eval messages as incoming tickets
FORMAT_INSTRUCTIONS = True        # experiment: False
STRUCTURED = False                # experiment: True -> signals via with_structured_output
CONCURRENCY = int(os.getenv("CONCURRENCY", "4"))
TEMPERATURE = 0


def safe(branch):
    """TODO: return branch that yields None instead of raising (with_fallbacks)."""
    raise NotImplementedError


def build_branches() -> dict:
    """TODO: {'summary': ..., 'tags': ..., 'signals': ...}; each = prompt | model | parser, wrapped in safe()."""
    raise NotImplementedError


def build_enricher():
    """TODO: RunnableParallel(**build_branches(), text=<passthrough of the message>)."""
    raise NotImplementedError


def invalid(result: dict) -> list[str]:
    """TODO: problems beyond parsing: tags not a 1-5 item list, sentiment/urgency not an allowed value."""
    raise NotImplementedError


def run():
    """TODO: batch the enricher over MESSAGES (time it), then time the 3 branches one after another;
    print failures (None) per branch, invalid values, and both timings."""
    raise NotImplementedError


if __name__ == "__main__":
    print(f"{PACK['domain']} | format_instructions={FORMAT_INSTRUCTIONS} | structured={STRUCTURED}")
    run()
