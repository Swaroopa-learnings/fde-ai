"""A08 — Customer Memory. Fill in the TODOs.  Run:  DOMAIN=banking WINDOW=10 python solution.py"""
import json, os, sqlite3
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
PACK = json.loads((Path(__file__).parents[1] / "datasets" / f"{os.getenv('DOMAIN', 'banking')}.json").read_text())
MEM = PACK["memory"]                      # facts (allowed keys -> meaning), tests
WINDOW = int(os.getenv("WINDOW", "10"))   # number of past MESSAGES to send
DB = Path(__file__).with_name("memory.db")   # absolute path; *.db is in .gitignore


def mask(text: str) -> str:
    """TODO: replace card numbers (13-19 digits, spaces or dashes allowed) with [CARD]."""
    raise NotImplementedError


def load_history(user_id: str, session_id: str) -> list:
    """TODO: last WINDOW messages of THIS user's session, oldest first."""
    raise NotImplementedError


def load_facts(user_id: str) -> dict:
    """TODO: {key: value} saved for this user, from any session."""
    raise NotImplementedError


def save_facts(user_id: str, message: str) -> dict:
    """TODO: structured output -> only keys in MEM['facts'], null if not stated; a new value replaces the old one."""
    raise NotImplementedError


def chat(user_id: str, session_id: str, message: str) -> str:
    """TODO: mask -> load history + facts -> call model -> save question + answer -> save_facts -> return the reply."""
    raise NotImplementedError


def forget(user_id: str) -> None:
    """TODO: delete this user's messages AND facts."""
    raise NotImplementedError


def run_tests() -> int:
    """TODO: per test: empty DB, run the steps (say / forget), check the FINAL reply against require_any / forbid_any,
    check that nothing in forbid_in_db is stored in any table; print PASS/FAIL + reply; return the number passed."""
    raise NotImplementedError


if __name__ == "__main__":
    print(f"{PACK['domain']} | window={WINDOW} | passed {run_tests()}/{len(MEM['tests'])}")
