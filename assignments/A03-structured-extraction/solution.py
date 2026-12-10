"""A03 — Structured Extraction. Fill in the TODOs.  Run:  DOMAIN=banking python solution.py"""
import json, os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
PACK = json.loads((Path(__file__).parents[1] / "datasets" / f"{os.getenv('DOMAIN', 'banking')}.json").read_text())
EXTRACTION = PACK["extraction"]   # fields, rules, docs


def build_schema():
    """TODO: pydantic.create_model from EXTRACTION['fields'] (str/float/int/date/enum), all nullable."""
    raise NotImplementedError


def extract(text: str, reference_date: str) -> dict:
    """TODO: structured output into build_schema(); retry once with the validation error on failure."""
    raise NotImplementedError


def apply_rules(record: dict, reference_date: str) -> dict:
    """TODO: enforce EXTRACTION['rules'] in code (masking, formats, date checks) + add record['needs_info']."""
    raise NotImplementedError


def evaluate() -> float:
    """TODO: compare each field with doc['expected']; print mismatches; return field-level accuracy."""
    raise NotImplementedError


if __name__ == "__main__":
    print(f"{PACK['domain']} | field accuracy={evaluate():.0%}")
