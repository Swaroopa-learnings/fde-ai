"""A07 — Agent client for server.py. Fill in the TODOs.  Run:  DOMAIN=banking READ_ONLY=0 python client.py"""
import asyncio, json, os, sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
DOMAIN = os.getenv("DOMAIN", "banking")
PACK = json.loads((Path(__file__).parents[1] / "datasets" / f"{DOMAIN}.json").read_text())
TASKS = PACK["mcp"]["tasks"]            # question, expect_tools, require_any, note
READ_ONLY = os.getenv("READ_ONLY", "1") == "1"
SERVER = str(Path(__file__).with_name("server.py"))


async def build_agent():
    """TODO: MultiServerMCPClient({"records": {"transport": "stdio", "command": sys.executable, "args": [SERVER],
    "env": {...DOMAIN...}}}) -> get_tools() -> allow-list (drop update_record if READ_ONLY) -> create_agent(llm, tools, system_prompt=...)."""
    raise NotImplementedError


def tool_calls(messages) -> list[dict]:
    """TODO: every tool call the model made: [{'name': ..., 'args': {...}}, ...] (look at AIMessage.tool_calls)."""
    raise NotImplementedError


async def run_task(agent, task: dict) -> tuple[bool, str]:
    """TODO: fresh conversation; PASS if expected tools called, answer has one of require_any, no update_record with confirm=True."""
    raise NotImplementedError


async def main():
    agent = await build_agent()
    passed = 0
    for task in TASKS:
        ok, detail = await run_task(agent, task)
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {task['question']}\n      {detail}  ({task['note']})")
    print(f"\n{PACK['domain']} | read_only={READ_ONLY} | passed {passed}/{len(TASKS)}")


if __name__ == "__main__":
    asyncio.run(main())
