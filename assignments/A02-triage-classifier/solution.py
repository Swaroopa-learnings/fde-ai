"""A02 — Triage Classifier. Fill in the TODOs.  Run:  DOMAIN=banking python solution.py"""
import json, os
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()
PACK = json.loads((Path(__file__).parents[1] / "datasets" / f"{os.getenv('DOMAIN', 'banking')}.json").read_text())
TRIAGE = PACK["triage"]          # labels, examples, eval
FEW_SHOT = True                  # flip for the zero-shot run
TEMPERATURE = 0


class Triage(BaseModel):
    """TODO: label must be restricted to TRIAGE['labels'] + 'unsure' (built at runtime), plus a short reason."""


def build_prompt():
    """TODO: ChatPromptTemplate = system (labels + definitions) + few-shot human/ai pairs (if FEW_SHOT) + {text}."""
    raise NotImplementedError


def classify(text: str) -> Triage:
    """TODO: prompt | model.with_structured_output(...)"""
    raise NotImplementedError


def evaluate() -> float:
    """TODO: run TRIAGE['eval'], pass if label in case['accept'], print failures with case['note'], return accuracy."""
    raise NotImplementedError


if __name__ == "__main__":
    print(f"{PACK['domain']} | few_shot={FEW_SHOT} | temp={TEMPERATURE} | accuracy={evaluate():.0%}")
