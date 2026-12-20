"""A07 — MCP server over the domain pack. Fill in the TODOs.  Started by client.py over stdio (don't print() here)."""
import json, os
from pathlib import Path
from mcp.server.fastmcp import FastMCP

PACK = json.loads((Path(__file__).parents[1] / "datasets" / f"{os.getenv('DOMAIN', 'banking')}.json").read_text())
DATA = PACK["mcp"]["entities"]          # {"<entity>": [ {row}, ... ]}, kept in memory
WRITABLE = PACK["mcp"]["writable"]      # {"<entity>": ["<field>", ...]}

mcp = FastMCP(f"{PACK['domain']}-records")


@mcp.tool()
def list_records(entity: str, field: str | None = None, value: str | None = None, limit: int = 10) -> list | dict:
    """TODO: docstring for the model. Filter rows where row[field] == value, newest first, at most `limit`."""
    raise NotImplementedError


@mcp.tool()
def get_record(entity: str, id: str) -> dict:
    """TODO: docstring for the model. One row by id, or an error dict."""
    raise NotImplementedError


@mcp.tool()
def update_record(entity: str, id: str, field: str, value: str, confirm: bool = False) -> dict:
    """TODO: docstring for the model. Only WRITABLE fields; without confirm=True return confirmation_required."""
    raise NotImplementedError


if __name__ == "__main__":
    mcp.run()          # default transport = stdio
