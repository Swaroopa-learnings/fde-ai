"""A01 — LLM Gateway. Fill in the TODOs.  Run:  python solution.py"""
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

CONFIG = {
    "primary":  {"model": "openai/gpt-oss-20b", "provider": "groq"},
    "fallback": {"model": "qwen2.5:0.5b", "provider": "ollama"},
    "max_input_tokens": 8_000,
    "price_per_1m": {            # USD per 1M tokens: (input, output). TODO: fill from pricing pages
        "openai/gpt-oss-20b": (0.0, 0.0),
        "qwen2.5:0.5b": (0.0, 0.0),   # local = 0, but say why that's not "free" in an interview
    },
}


class PromptTooLong(Exception):
    pass


@dataclass
class LLMResult:
    text: str
    model: str            # the model that ACTUALLY answered
    input_tokens: int
    output_tokens: int
    latency_ms: int
    cost_usd: float
    fallback_used: bool


def estimate_tokens(text: str) -> int:
    """TODO: cheap estimate, used only for the pre-flight guard."""
    raise NotImplementedError


def ask(prompt: str, system: str | None = None) -> LLMResult:
    """TODO: guard -> primary (short timeout) -> fallback on error -> uniform LLMResult."""
    raise NotImplementedError


if __name__ == "__main__":
    for p in ["What is KYC in one line?", "Name 3 risks of LLMs in banking.", "Summarise RAG in 20 words."]:
        print(ask(p))
    # TODO: break CONFIG["primary"]["model"] and run again; then try ask("x " * 50_000)
