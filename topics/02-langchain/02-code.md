# 2. Code — LangChain

[← Back to topic](README.md)

**Code (self-contained, in this repo):** [`code/calling_model.py`](code/calling_model.py) (plain Python) · [`code/calling_model.ipynb`](code/calling_model.ipynb) (notebook with outputs) · [`code/requirements.txt`](code/requirements.txt)

<sub>Original: [GEN-AI › LangChain](https://github.com/CloudTechDevOps/GEN-AI/blob/main/LangChain/calling_model.ipynb) @ `bea2286`, reference only (may become private).</sub>

## Setup
```bash
pip install -r topics/02-langchain/code/requirements.txt
cp .env.example .env   # then fill in your keys
```
`.env` → `GROQ_API_KEY`, `OPENAI_API_KEY`, `GOOGLE_API_KEY` (or `GEMINI_API_KEY`)

## Walkthrough

### Snippet 1 — Basic syntax
```python
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
load_dotenv()

model = init_chat_model("gemini-3.5-flash", model_provider="google-genai")
response = model.invoke("what is aws in two lines?")

print(response)                       # full AIMessage object
print(response.content[0]["text"])    # Gemini → content is a LIST of blocks
print(response.content[0]["type"])    # 'text'
```

### Snippet 2 — Same code, different providers (only 2 strings change)
```python
model = init_chat_model("qwen/qwen3.8-27b",   model_provider="groq")
model = init_chat_model("openai/gpt-oss-20b", model_provider="groq")
model = init_chat_model("gpt-5.5",            model_provider="openai")

response = model.invoke("what is aws in two lines?")
print(response.content)               # Groq/OpenAI → content is a plain STRING
```

### Snippet 3 — Fallbacks: primary → secondary → tertiary
```python
gemini = init_chat_model("gemini-3.5-flash", model_provider="google-genai")  # primary
openai = init_chat_model("gpt-5.5",          model_provider="openai")        # secondary
groq   = init_chat_model("qwen/qwen3.8-27b", model_provider="groq")          # tertiary

model = gemini.with_fallbacks([openai, groq])
try:
    response = model.invoke("What is Python in 2 lines?")
    print(response.content[0]["text"])    # ⚠ only works if GEMINI answered (see gotchas)
except Exception as e:
    print(f"Error occurred: {e}")
```
**What's happening:**
1. Three chat models are created (no network call yet).
2. `with_fallbacks` wraps them into one runnable.
3. `invoke` calls Gemini. If it raises, it calls OpenAI, then Groq.
4. If all three fail, the last exception propagates to `except`.

### Safer version (provider-agnostic text)
```python
response = model.invoke("What is Python in 2 lines?")
print(response.text)                  # works whether content is str or list of blocks
print(response.usage_metadata)        # {'input_tokens':…, 'output_tokens':…, 'total_tokens':…}
```

### Setting params once, in the constructor
```python
model = init_chat_model("openai/gpt-oss-20b", model_provider="groq",
                        temperature=0.2, max_tokens=300, timeout=30, max_retries=2)
```

## SDK vs LangChain (same call)
| | Groq SDK | LangChain |
|---|---|---|
| Create | `Groq(api_key=os.getenv(...))` | `init_chat_model("...", model_provider="groq")` |
| Call | `client.chat.completions.create(model=, messages=[...])` | `model.invoke("...")` |
| Read | `r.choices[0].message.content` | `r.content` / `r.text` |
| Switch to Gemini | Rewrite everything with `google-genai` | Change 2 strings |
