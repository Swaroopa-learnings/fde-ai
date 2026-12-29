"""A01 — LLM Gateway. Fill in the TODOs.  Run:  python solution.py"""

import time
from dataclasses import dataclass
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain.chat_models import init_chat_model
import tiktoken

load_dotenv()

CONFIG = {
    "primary": {"model": "openai/gpt-oss-20b", "provider": "groq"},
    "fallback": {"model": "qwen2.5:0.5b", "provider": "ollama"},
    "max_input_tokens": 8_000,
    "price_per_1m": {  # USD per 1M tokens: (input, output). TODO: fill from pricing pages
        "openai/gpt-oss-20b": (0.07, 0.30),
        "qwen2.5:0.5b": (
            0.0,
            0.0,
        ),  # local = 0, but say why that's not "free" in an interview
    },
}


class PromptTooLong(Exception):
    def __init__(self, message):
        self.message = message
        super().__init__(self.message)


@dataclass
class LLMResult:
    text: str
    model: str  # the model that ACTUALLY answered
    input_tokens: int
    output_tokens: int
    latency_ms: int
    cost_usd: float
    fallback_used: bool


model = init_chat_model(
    CONFIG["primary"]["model"],
    model_provider=CONFIG["primary"]["provider"],
    timeout=4,
    max_retries=0,
)

ollama_model = init_chat_model(
    CONFIG["fallback"]["model"],
    model_provider=CONFIG["fallback"]["provider"],
)

model = model.with_fallbacks([ollama_model])


def estimate_tokens(text: str) -> int:
    """TODO: cheap estimate, used only for the pre-flight guard."""
    encoding = tiktoken.get_encoding("o200k_base")
    return len(encoding.encode(text))


def ask(prompt: str, system: str | None = None) -> LLMResult:
    """TODO: guard -> primary (short timeout) -> fallback on error -> uniform LLMResult."""

    if not prompt.strip():
        raise ValueError("Prompt cannot be empty or whitespace.")

    tokens = estimate_tokens((system or "") + prompt)
    if tokens > CONFIG["max_input_tokens"]:
        raise PromptTooLong(
            f"Prompt too long: {tokens} tokens (max {CONFIG['max_input_tokens']})"
        )

    messages = [("system", system)] if system else []
    messages.append(("human", prompt))

    start = time.perf_counter()
    reply = model.invoke(messages)
    latency_ms = int((time.perf_counter() - start) * 1000)
    input_tokens = reply.usage_metadata["input_tokens"]
    output_tokens = reply.usage_metadata["output_tokens"]
    cost = (input_tokens / 1_000_000) * CONFIG["price_per_1m"][
        reply.response_metadata["model_name"]
    ][0] + (output_tokens / 1_000_000) * CONFIG["price_per_1m"][
        reply.response_metadata["model_name"]
    ][
        1
    ]

    fallback_used = (
        reply.response_metadata.get("model_name") == CONFIG["fallback"]["model"]
    )
    result = LLMResult(
        text=reply.content,
        model=reply.response_metadata["model_name"],
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        latency_ms=latency_ms,
        cost_usd=cost,
        fallback_used=fallback_used,
    )

    return result


if __name__ == "__main__":
    for p in [
        "What is KYC in one line?",
        "Name 3 risks of LLMs in banking.",
        "Summarise RAG in 20 words.",
    ]:
        print(ask(p))
        #ask("x " * 50_000)
    # TODO: break CONFIG["primary"]["model"] and run again; then try ask("x " * 50_000)
