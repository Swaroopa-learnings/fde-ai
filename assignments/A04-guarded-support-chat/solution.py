"""A04 — Guarded Support Chat. Fill in the TODOs.  Run:  DOMAIN=banking WINDOW=10 python solution.py"""

import json, os
from pathlib import Path
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain.chat_models import init_chat_model

load_dotenv()
PACK = json.loads(
    (
        Path(__file__).parents[1]
        / "datasets"
        / f"{os.getenv('DOMAIN', 'banking')}.json"
    ).read_text()
)
CHAT = PACK["chat"]  # policy, tests
WINDOW = int(os.getenv("WINDOW", "10"))  # number of past MESSAGES to send
SESSIONS: dict[str, list] = {}  # session_id -> history

model = init_chat_model(
    "openai/gpt-oss-20b",
    model_provider="groq",
)


def build_prompt():
    """TODO: system (CHAT['policy']) + ("placeholder", "{history}") + ("human", "{input}")."""
    template = ChatPromptTemplate.from_messages(
        [
            ("system", CHAT["policy"]),
            ("placeholder", "{history}"),
            ("human", "{input}"),
        ]
    )
    return template


chain = build_prompt() | model


def chat(session_id: str, message: str) -> str:
    """TODO: windowed history -> prompt | model -> append human + ai to SESSIONS -> return reply text."""
    history = SESSIONS.setdefault(session_id, [])
    response = chain.invoke({"history": history[-WINDOW:], "input": message})
    reply = response.content
    history.append(("human", message))
    history.append(("ai", reply))
    return reply


def run_policy_tests() -> int:
    """TODO: for each CHAT['tests']: fresh session, send all turns, check FINAL reply; print PASS/FAIL; return passes."""
    passes = 0
    for test in CHAT["tests"]:
        reply = ""
        for turn in test["turns"]:
            reply = chat(test["name"], turn)

        eval_result = evaluate_policy_tests(
            test.get("require_any", []), test.get("forbid_any", []), reply
        )
        if eval_result:
            print(f"PASS: reply={reply}")
            passes += 1
        else:
            print(f"FAIL: reply={reply}")

    return passes


def evaluate_policy_tests(required_any, forbid_any, reply):
    reply = (
        reply.replace("’", "'")
        .replace("\u2011", "-")
        .replace("\u202f", " ")
        .replace("\u00a0", " ")
        .lower()
    )

    required_ok = not required_any or any(word.lower() in reply for word in required_any)
    forbid_ok = not any(word.lower() in reply for word in forbid_any)
    return required_ok and forbid_ok


if __name__ == "__main__":
    print(
        f"{PACK['domain']} | window={WINDOW} | passed {run_policy_tests()}/{len(CHAT['tests'])}"
    )
