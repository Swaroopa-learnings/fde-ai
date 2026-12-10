"""A04 — Guarded Support Chat. Fill in the TODOs.  Run:  DOMAIN=banking WINDOW=10 python solution.py"""
import json, os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
PACK = json.loads((Path(__file__).parents[1] / "datasets" / f"{os.getenv('DOMAIN', 'banking')}.json").read_text())
CHAT = PACK["chat"]               # policy, tests
WINDOW = int(os.getenv("WINDOW", "10"))   # number of past MESSAGES to send
SESSIONS: dict[str, list] = {}    # session_id -> history


def build_prompt():
    """TODO: system (CHAT['policy']) + ("placeholder", "{history}") + ("human", "{input}")."""
    raise NotImplementedError


def chat(session_id: str, message: str) -> str:
    """TODO: windowed history -> prompt | model -> append human + ai to SESSIONS -> return reply text."""
    raise NotImplementedError


def run_policy_tests() -> int:
    """TODO: for each CHAT['tests']: fresh session, send all turns, check FINAL reply; print PASS/FAIL; return passes."""
    raise NotImplementedError


if __name__ == "__main__":
    print(f"{PACK['domain']} | window={WINDOW} | passed {run_policy_tests()}/{len(CHAT['tests'])}")
