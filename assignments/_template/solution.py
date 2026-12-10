"""ANN — <Assignment name>. Fill in the TODOs.  Run:  DOMAIN=banking python solution.py"""
import json, os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
PACK = json.loads((Path(__file__).parents[1] / "datasets" / f"{os.getenv('DOMAIN', 'banking')}.json").read_text())


def core_function(x):
    """TODO: the one thing this assignment is about."""
    raise NotImplementedError


if __name__ == "__main__":
    print(core_function(...))
