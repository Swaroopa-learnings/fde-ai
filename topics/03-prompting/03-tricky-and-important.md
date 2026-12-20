# 3. Tricky & Important — Prompting

[← Back to topic](README.md)

## ⚠️ Gotchas
| Gotcha | Why it bites | Fix / Rule of thumb |
|---|---|---|
| Few-shot output echoed `"category: Non-Technical"` | The model copies the pattern, including the prefix, so your parser expecting just the label breaks | Say "Return **only** the label", strip/normalise, or use structured output with an enum |
| "Return JSON" → wrapped in ```` ```json ```` fences, keys invented | No schema, and models love markdown | Give the exact keys, or better, `with_structured_output(PydanticModel)` |
| `temperature=1` but output still focused | `top_p=0.1` already cut the candidates to the top 10% probability mass | Tune **either** temperature **or** top_p |
| `max_tokens` cuts the answer mid-sentence | It's a hard cap, not a "be brief" instruction | Ask for brevity **in the prompt**; use `max_tokens` as a safety cap |
| Constraint prompts aren't guarantees | "Max 10 words per bullet" is usually followed, not always | Validate in code when it matters |
| **History ending with an `ai` message** | The class sundae example: the model ignored "No." and produced a recipe | History should normally end with the **human** turn you want answered |
| `template.invoke("text")` with 2+ variables | Single-string shortcut only works with exactly **one** variable | Pass a dict |
| Literal `{` `}` in a template (e.g. JSON examples) | Parsed as variables → `KeyError` / missing-variable error | Escape as `{{` `}}` in `ChatPromptTemplate` |
| `model.invoke(prompt, **config)` | Extra kwargs go to the provider call. It works for Groq, but param names differ per provider | Set params in `init_chat_model(..., temperature=…)` or `model.bind(...)` |
| **Prompt injection** | User text such as "ignore previous instructions…" can override the system prompt | Keep system and user messages separate (templates do this), validate outputs, never let the LLM alone authorise actions |
| `prompt.format(...)` then `model.invoke(str)` | Works, but you've left LCEL: no `batch`/`stream` on the pair, and a `str` becomes one **HumanMessage** (no system role) | `chain = prompt \| model` and pass a dict; use `ChatPromptTemplate` when you need a system message |
| `PromptTemplate.invoke("aws")` with **2+** variables | `TypeError: Expected mapping type as input` | Pass a dict. The string shortcut needs exactly one variable |
| Typo in a variable name: `format(topc="aws")` | `KeyError: 'topic'` (missing variable) | Check `prompt.input_variables`; keep names in one place |
| `chain.invoke(...)` returns an `AIMessage`, not text | The chain's output is the **last** step's output | `\| StrOutputParser()` at the end, or `.content` / `.text` |
| Calling the model in a `for` loop | Sequential: 5 calls = 5× latency; one failure stops the loop | `chain.batch(inputs, config={"max_concurrency": n})`, plus retries |
| Bad input ("subne") still gets a confident answer | The model guesses ("subnet") and never asks back | Validate inputs before the call, or tell the model to answer "unknown" for unrecognised input |
| `\|` order matters | `model \| template` makes no sense: types must line up (prompt → model → parser) | Read a chain left → right as a data pipeline |
| **CSV parser split a sentence** (class) | `CommaSeparatedListOutputParser` only splits on commas; it never told the model to answer as a list | Put `parser.get_format_instructions()` in the prompt; ask for a list explicitly |
| Parser can't fix bad output | Parsers read output after generation; they don't control it | Format instructions in the prompt, or `with_structured_output` |
| `JsonOutputParser` on chatty text ("Sure! Here's the JSON…") | `OutputParserException` | Format instructions + temp 0; catch the exception and retry (or use structured output) |
| `prompt.invoke({})` vs `.invoke()` | A template with **no variables** still needs an input: pass `{}` | `chain.invoke({})` |
| `StrOutputParser` drops everything but the text | Token usage, finish reason and reasoning are gone after the parser | Log `usage_metadata` before parsing, or use callbacks / LangSmith for tracing |
| `finish_reason: "length"` | Answer was cut by `max_tokens`; a JSON/list parser then fails on half an output | Check `response_metadata["finish_reason"]`; raise `max_tokens` |
| `RunnableParallel` branches need different variables | Every branch gets the **same** input | Pass one dict containing all keys (`topic_a`, `topic_b`) |
| `RunnableParallel` = N calls at once | Costs N× tokens; can hit rate limits | Only parallelise independent work; mind `max_concurrency` |

## 🔍 Deep dive: why structured output can still break
*Found in A02: `with_structured_output(Triage)` crashed with Groq `400 tool_use_failed`. The model sent `label` + a made-up `docs` field, and no `reason`.*

**The model never runs your Pydantic class. It only reads a text version of it.** LangChain converts the class into a tool definition and sends it with the prompt:

```json
{
  "name": "Triage",
  "description": "<the class docstring>",
  "parameters": {
    "properties": {
      "label":  { "enum": ["cards", "loans", "fraud", "accounts", "unsure"], "type": "string" },
      "reason": { "type": "string", "description": "<Field(description=...)>" }
    },
    "required": ["label", "reason"]
  }
}
```
See it yourself: `from langchain_core.utils.function_calling import convert_to_openai_tool; convert_to_openai_tool(Triage)`.

```
Pydantic class → JSON text in the prompt → model generates token by token (can slip) → validator checks → object or error
```
- The schema is a **strong request, not a guarantee**. The model *tries* to match it; nothing stops a wrong token.
- Validation happens **after** generation. Here Groq checked it server-side and returned 400; otherwise Pydantic raises in your code.
- **Strict / constrained decoding** (offered by some providers and models) blocks schema-breaking tokens *during* generation, so the output always matches. Without it, assume it can fail.

**What makes it break more often:** high temperature · weak tool-calling model · a vague or "TODO" docstring · few-shot `ai` turns that answer in plain text while the real answer must be a tool call.

**Fixes:** temperature 0 · a real docstring + `Field(description=...)` on every field · few-shot examples in the same format as the real output · `.with_retry(stop_after_attempt=2)` · `try/except` per item so one bad answer doesn't kill a batch · count and log invalid outputs as a metric.

### Docstrings: when they become part of the prompt
- A **docstring** is the string on the first line inside a function or class (`"""..."""`). Python stores it in `__doc__`.
- **Normally it's documentation for humans** (editors show it on hover); it doesn't affect how code runs.
- **Exception:** a Pydantic class (or a `@tool` function) given to the LLM. LangChain sends its docstring as the tool **description**, and each `Field(description=...)` as a parameter description. Write them as **instructions to the model**.
```python
class Triage(BaseModel):
    """Routing decision for one customer message."""
    label: Label = Field(description="exactly one of the allowed labels")
    reason: str = Field(description="one short sentence explaining the label")
```

## ⭐ Must-know points
- Anatomy of a strong prompt: **Role + Context + Task + Constraints + Output format + (Examples)**.
- Few-shot examples should be **diverse, balanced across labels**, and in the **exact format** you want back.
- **System** message = rules and persona. **Human** = request. **AI** = past replies or example answers.
- Templates make prompts **versionable, testable and reusable**. Treat prompts like code.
- `ChatPromptTemplate.invoke()` makes **no** LLM call; it only builds messages.
- **Day 3:** `a | b` = "run `a`, feed its output to `b`". Chain input = first step's input; chain output = last step's output.
- `.format()` → `str` (for logging, or non-LangChain code). `.invoke()` → `PromptValue` (for chains).
- Every Runnable has `invoke`, `batch`, `stream` and async versions, so a chain gets them for free.
- **Day 4:** no parser → `AIMessage`. `StrOutputParser` → `str`. List/JSON/Pydantic parsers need **format instructions in the prompt**.
- For structured data, prefer `with_structured_output` (schema goes to the provider) over parsing free text. Use parsers when the model has no tool calling / JSON mode, or for plain text and lists.
- `RunnableParallel` = same input, several branches, one dict out. Total latency ≈ the slowest branch, not the sum.

## Common mistakes
- ❌ Vague: "Tell me about our DB migration" → ✅ Context + constraint: "We have MySQL & PostgreSQL on-prem… suggest techniques in two lines."
- ❌ Concatenating user input into one big f-string → ✅ a template with separate system/human messages
- ❌ Adding 50 few-shot examples → ✅ 3–5 good ones (tokens = cost + latency)

## Performance / security notes
- Few-shot examples are sent **on every call**, so they multiply token cost. Use them where zero-shot accuracy isn't enough.
- Long system prompts + long history → watch the context window. Trim or summarise history.
- Never put secrets or internal URLs in prompts; assume the prompt can leak.
