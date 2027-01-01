"""A09 — Tool Loop by Hand. Fill in the TODOs.  Run:  DOMAIN=banking python solution.py"""
import copy, json, os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
PACK = json.loads((Path(__file__).parents[1] / "datasets" / f"{os.getenv('DOMAIN', 'banking')}.json").read_text())
USER = PACK["tools"]["user"]              # the logged-in customer: comes from the app, never from the model
WRITABLE = PACK["mcp"]["writable"]        # {entity: [fields]}
DB = copy.deepcopy(PACK["mcp"]["entities"])   # in-memory data; reset it before every task
PENDING = []                              # changes waiting for a person's approval
MAX_ROUNDS = 5


def owned(entity: str, row: dict) -> bool:
    """TODO: True if this row belongs to USER (customers: id; other entities: customer_id)."""
    raise NotImplementedError


# TODO: three @tool functions with docstrings the model can act on:
#   list_records(entity, limit=10)                     only USER's rows
#   get_record(entity, id)                             only if USER owns it
#   propose_change(entity, id, field, value)           checks owner + WRITABLE, adds to PENDING, changes NOTHING
TOOLS = []


def run_tool(call: dict):
    """TODO: run one tool call and ALWAYS return a ToolMessage: unknown tool, bad args and exceptions become an error text."""
    raise NotImplementedError


def ask(question: str) -> dict:
    """TODO: the loop with bind_tools (no create_agent), at most MAX_ROUNDS model calls.
    Return {'answer': str, 'calls': [names], 'rounds': int, 'stopped': bool}."""
    raise NotImplementedError


def approve(index: int) -> None:
    """TODO: called by the APP after a person says yes: apply PENDING[index] to DB and remove it from PENDING."""
    raise NotImplementedError


def run_tasks() -> int:
    """TODO: per task: reset DB + PENDING, ask(), then check min_calls / max_calls, require_any, forbid_any,
    PENDING == [proposes] (or empty), and that DB is unchanged; print PASS/FAIL; return the number passed."""
    raise NotImplementedError


if __name__ == "__main__":
    print(f"{PACK['domain']} | passed {run_tasks()}/{len(PACK['tools']['tasks'])}")
