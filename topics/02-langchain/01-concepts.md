# 1. Concepts — LangChain

[← Back to topic](README.md)

## Topics covered
| # | Concept | One-line definition |
|---|---|---|
| 1 | LangChain | Open-source framework to build LLM apps by connecting models with prompts, memory, tools, APIs and DBs |
| 2 | Provider integration packages | `langchain-groq`, `langchain-openai`, `langchain-google-genai`: one package per provider |
| 3 | `init_chat_model()` | One function to create a chat model for **any** provider |
| 4 | `.invoke()` | Standard method to send input and get an `AIMessage` back |
| 5 | `AIMessage` | Standard response object: `.content`, `.usage_metadata`, `.response_metadata` |
| 6 | `.with_fallbacks()` | Wraps a model so that if it errors, the next model in the list is tried |

## Explanations

### 1. Why LangChain?
- **Problem:** every SDK has a different client, method and response shape (see the [cheat sheet](../01-llm-calling/02-code.md#same-call-5-ways-cheat-sheet)).
- **Solution:** LangChain's **standard interface** (`Runnable`): every model, prompt and parser supports `.invoke()`, `.batch()` and `.stream()`.
- **Bonus:** building blocks for prompts, memory, tools/agents, RAG, output parsers, and chaining them with `|` (LCEL).

### 2. `init_chat_model`
- **What:** a factory that picks the right integration class (`ChatGroq`, `ChatOpenAI`, `ChatGoogleGenerativeAI`) from `model_provider`.
- **How:** `init_chat_model("openai/gpt-oss-20b", model_provider="groq")`. Shorthand: `init_chat_model("groq:openai/gpt-oss-20b")`.
- **API keys:** read automatically from each provider's standard env var (`GROQ_API_KEY`, `OPENAI_API_KEY`, `GOOGLE_API_KEY`; check the integration docs for Gemini key names).
- **Params:** pass `temperature=`, `max_tokens=`, `timeout=`, `max_retries=` directly: `init_chat_model(..., temperature=0)`.

### 3. `.invoke()` and the response
- Input can be a **string**, a **list of messages**, or a **PromptValue** (from a template).
- Returns an **`AIMessage`**:
  - `.content`: a `str` for most providers, **a list of content blocks** for Gemini (text + thinking signature).
  - `.usage_metadata`: `{input_tokens, output_tokens, total_tokens}`, the same across providers.
  - `.response_metadata`: provider extras (model name, finish reason).

### 4. Fallbacks
- `primary.with_fallbacks([secondary, tertiary])` returns a new runnable.
- On an **exception** (rate limit, outage, auth error) it tries the next model in order.
- Doesn't trigger on a *bad answer*, only on an *error*.

## Key terms
- **Runnable** — LangChain's universal interface (`invoke`, `batch`, `stream`, `ainvoke`).
- **Integration package** — provider-specific adapter, e.g. `langchain-groq`.
- **LCEL** — LangChain Expression Language: `prompt | model | parser`.
- **AIMessage / HumanMessage / SystemMessage** — standard message classes.
