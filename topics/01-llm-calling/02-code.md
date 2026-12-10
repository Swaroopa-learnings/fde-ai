# 2. Code — LLM Calling

[← Back to topic](README.md)

**Code (self-contained, in this repo):** [`code/practice.py`](code/practice.py) (plain Python) · [`code/practice.ipynb`](code/practice.ipynb) (notebook with outputs) · [`code/requirements.txt`](code/requirements.txt)

<sub>Original: [GEN-AI › LLM-calling](https://github.com/CloudTechDevOps/GEN-AI/blob/main/LLM-calling/practice.ipynb) @ `bea2286`, reference only (may become private).</sub>

## Setup
```bash
pip install -r topics/01-llm-calling/code/requirements.txt
cp .env.example .env   # then fill in your keys
```
`.env` (never commit; it's in `.gitignore`):
```
GROQ_API_KEY=...
GEMINI_API_KEY=...
```

## Walkthrough

### Snippet 1 — Raw HTTP, no SDK (Groq)
```python
import requests, os
from dotenv import load_dotenv
load_dotenv()

url = "https://api.groq.com/openai/v1/chat/completions"
headers = {"Authorization": f"Bearer {os.getenv('GROQ_API_KEY')}",
           "Content-Type": "application/json"}
data = {"model": "openai/gpt-oss-120b",
        "messages": [{"role": "user", "content": "What is Aws in two lines?"}]}

result = requests.post(url, headers=headers, json=data).json()
print(result["choices"][0]["message"]["content"])
```
**What's happening:** auth header → JSON body → POST → dig the text out of `choices[0].message.content`. No status-code check, so an error response gives a `KeyError` (see [gotchas](03-tricky-and-important.md)).

### Snippet 2 — OpenAI SDK pointed at Groq (open-weight model)
```python
from openai import OpenAI
client = OpenAI(api_key=os.getenv("GROQ_API_KEY"),
                base_url="https://api.groq.com/openai/v1")   # ← the only "Groq" part

response = client.responses.create(
    input="Imagine you are launching a new AI company. Suggest 5 unique company names and explain each name in one sentence.",
    model="openai/gpt-oss-20b",
    temperature=0.5)
print(response.output_text)
```
**What's happening:** same OpenAI client, different `base_url`. Uses the newer **Responses API** (`input=` → `output_text`) instead of Chat Completions (`messages=` → `choices[0].message.content`).

### Snippet 3 — Groq's own SDK
```python
from groq import Groq
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
chat = client.chat.completions.create(
    messages=[{"role": "user", "content": "Explain the importance of fast language models in two lines"}],
    model="openai/gpt-oss-20b")
print(chat.choices[0].message.content)
```

### Snippet 4 — Google Gen AI SDK: open-weight (Gemma) and closed-weight (Gemini)
```python
from google import genai
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# open-weight Gemma hosted by Google
r = client.models.generate_content(model="gemma-4-26b-a4b-it",
                                   contents="Explain Generative AI in two lines")
print(r.text)

# closed-weight Gemini via the Interactions API
i = client.interactions.create(model="gemini-3.5-flash",
                               input="Explain how AI works in a few words")
print(i.output_text)

# discover which models your key can use
for m in client.models.list(): print(m.name)
```

### Snippet 5 — Local model with Ollama
```bash
ollama pull qwen2.5:0.5b     # download once
ollama run qwen2.5:0.5b      # interactive chat in the terminal
ollama list | ps | stop <m> | rm <m>
```
```python
import ollama
r = ollama.chat(model="qwen2.5:0.5b",
                messages=[{"role": "user", "content": "Explain cloud computing"}],
                options={"temperature": 0.5, "top_p": 0.9, "top_k": 20,
                         "num_predict": 500})      # num_predict = max output tokens
print(r.message.content)
print("in:", r.prompt_eval_count, "out:", r.eval_count)
```

### Snippet 6 — Hugging Face `transformers` pipeline (local)
```python
from transformers import pipeline
pipe = pipeline("text-generation", model="Qwen/Qwen2.5-0.5B-Instruct", device_map="auto")
out = pipe([{"role": "user", "content": "Explain Python functions with examples."}],
           max_new_tokens=200, do_sample=True, temperature=0.7)
print(out[0]["generated_text"][-1]["content"])   # last message = the assistant reply
```

### Snippet 7 — Temperature experiment
```python
for temp in [0.1, 0.5, 1.0]:
    r = ollama.chat(model="qwen2.5:0.5b",
                    messages=[{"role": "user", "content": "Explain cloud computing in simple words."}],
                    options={"temperature": temp, "top_p": 1, "top_k": 2, "num_predict": 2000})
    print(temp, r.message.content)
```
**Observation:** with `top_k=2` the outputs barely differ across temperatures, because only 2 candidate tokens are ever allowed. The randomness knobs **interact**.

## Same call, 5 ways (cheat sheet)
| Way | Create | Call | Read text |
|---|---|---|---|
| Raw HTTP | `requests.post(url, headers, json)` | — | `r.json()["choices"][0]["message"]["content"]` |
| OpenAI SDK (Responses) | `OpenAI(api_key, base_url)` | `client.responses.create(input, model)` | `r.output_text` |
| OpenAI/Groq (Chat Completions) | `Groq(api_key)` | `client.chat.completions.create(messages, model)` | `r.choices[0].message.content` |
| Google Gen AI | `genai.Client(api_key)` | `client.models.generate_content(model, contents)` | `r.text` |
| Ollama | — | `ollama.chat(model, messages, options)` | `r.message.content` |

## Class task
> Call an open-weight model through a provider **other than Groq** (e.g. Hugging Face Inference, Together, OpenRouter, Ollama).
