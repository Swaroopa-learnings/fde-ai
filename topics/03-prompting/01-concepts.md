# 1. Concepts — Prompting

[← Back to topic](README.md)

## Topics covered
| # | Concept | Day | One-line definition |
|---|---|---|---|
| 1 | Prompting | 1 | Instructions to an LLM to get the desired output |
| 2 | Zero-shot | 1 | Ask directly, **no examples** |
| 3 | One-shot | 1 | Give **one** example of input → output, then the real input |
| 4 | Few-shot | 1 | Give **several** examples so the model learns the pattern and labels |
| 5 | Role-based | 1 | "You are an AWS Cloud Architect…": answer from that persona |
| 6 | Contextual | 1 | Give background facts the model needs ("we run MySQL + PostgreSQL…") |
| 7 | Instruction-based | 1 | Clear, explicit task verbs ("Classify", "Summarise in 3 bullets") |
| 8 | Constraint-based | 1 | Rules and limits on the answer (simple English, ≤10 words per bullet, no jargon) |
| 9 | Structured | 1 | Force an output format: JSON / table / CSV, ideally with a schema |
| 10 | `ChatPromptTemplate` | 2 | LangChain template of role-tagged messages with `{variables}` |
| 11 | Message roles | 2 | **system** = behaviour · **human** = user message · **ai** = previous model reply |
| 12 | `MessagesPlaceholder` / `("placeholder", "{x}")` | 2 | Slot where a whole **list of messages** (chat history) is inserted |
| 13 | Chain | 3 | A **sequence of steps** joined so the output of one is the input of the next |
| 14 | Pipe operator `\|` (LCEL) | 3 | Joins two Runnables into a `RunnableSequence`: `template \| model` |
| 15 | `PromptTemplate` | 3 | Reusable **plain-text** prompt with `{variables}` (no roles) |
| 16 | `.format()` vs `.invoke()` | 3 | `.format()` → plain `str` · `.invoke()` → `PromptValue` that pipes into a model |
| 17 | Batch over inputs | 3 | One template, many inputs (the AWS services loop); `chain.batch([...])` runs them in parallel |
| 18 | Output parser | 4 | Last chain step that turns the model's `AIMessage` into the type you need (str, list, dict, object) |
| 19 | `StrOutputParser` | 4 | `AIMessage` → plain `str` (just the text content) |
| 20 | `CommaSeparatedListOutputParser` | 4 | Text → `list[str]`, split on commas |
| 21 | `JsonOutputParser` / `PydanticOutputParser` | 4 | Text → `dict` / validated Pydantic object (class exercise: "you try JSON") |
| 22 | LCEL | 4 | LangChain Expression Language: `prompt \| model \| parser` |
| 23 | `RunnableParallel` | 4 | Runs several chains on the **same input** at the same time; returns a `dict` of their outputs |

## Explanations

### Shot-based prompting
| | Zero-shot | One-shot | Few-shot |
|---|---|---|---|
| Examples | 0 | 1 | 2–5+ |
| Best for | General Q&A, well-known tasks | Showing the output format | Custom labels, domain-specific classification |
| Cost | Lowest tokens | Low | More tokens per call |
| Class example | "What is AWS in two lines?" | Feedback → Positive/Negative | Message → Technical/Non-Technical |

### The 5 prompt-design techniques (combine them!)
1. **Role:** sets expertise, tone and vocabulary. *"You are an AWS Cloud Architect. Explain EC2 to a beginner."*
2. **Context:** facts about *your* situation. Without them the answer is generic.
3. **Instruction:** an unambiguous action verb plus scope.
4. **Constraints:** length, language level, format rules, what **not** to include.
5. **Structure:** the exact output shape. Giving the **keys** (`{"explanation":…, "usecase":…}`) gives far more consistent JSON than "return JSON".

> **A good prompt template:** `ROLE + CONTEXT + TASK + CONSTRAINTS + OUTPUT FORMAT (+ EXAMPLES)`

### Generation params used with prompts
- `temperature` = randomness, `top_p` = nucleus cut-off, `max_tokens` = output cap.
- In class: `temperature=1` but `top_p=0.1` → output was still focused, because top_p cut the candidates first.

### ChatPromptTemplate (Day 2)
- **What:** a reusable prompt **blueprint** made of `(role, text)` tuples with `{placeholders}`.
- **Why:** separates *prompt design* from *code*, keeps the system prompt in one place, and fills in user input safely per request.
- **How:** `template.invoke({"name": "Bob", "user_input": "..."})` → a `ChatPromptValue` (list of `SystemMessage`, `HumanMessage`, `AIMessage`) → `model.invoke(prompt_value)`.
- **Single variable shortcut:** if a template has exactly one variable, `template.invoke("Hello")` works.
- **`("placeholder", "{conversation}")`:** inserts a list of past messages (chat memory). The same as `MessagesPlaceholder("conversation", optional=True)`.

### Chains and the pipe operator (Day 3)
- **Chain:** steps connected in order. Simplest one: **prompt → model**. Later: prompt → model → parser → next prompt…
- **`|`** works on any **Runnable** (templates, models, parsers, functions). `a | b` builds a `RunnableSequence`: `b.invoke(a.invoke(x))`.
- **Why chains, not two calls:** one object to `invoke` / `batch` / `stream` / `ainvoke`, built-in tracing, and easy to swap a step (another model, add a parser).
- **The chain's input = the first step's input.** `template | model` expects the template's variables: `chain.invoke({"user_input": "hello"})`, or a plain string if the template has exactly one variable.
- **The chain's output = the last step's output.** `template | model` → `AIMessage`; add `| StrOutputParser()` to get a `str`.

### PromptTemplate vs ChatPromptTemplate
| | `PromptTemplate` | `ChatPromptTemplate` |
|---|---|---|
| Shape | One text string | List of `(role, text)` messages |
| Build | `PromptTemplate.from_template("explain {topic}")` | `ChatPromptTemplate([("system", …), ("human", "{q}")])` |
| `.invoke()` gives | `StringPromptValue` (→ one `HumanMessage` for a chat model) | `ChatPromptValue` (system + human + ai…) |
| `.format()` gives | `str` | `str` (messages flattened to text; rarely what you want) |
| Use when | Quick single-instruction tasks, completion-style prompts | Anything needing a system prompt, examples or history (most real apps) |

### Output parsers (Day 4)
- **Why:** without a parser, `prompt | model` returns an **`AIMessage`**, not text. It carries:
  - `content`: the answer text;
  - `additional_kwargs`: extras, e.g. `reasoning_content` (gpt-oss on Groq returns its reasoning here);
  - `response_metadata`: `token_usage`, `model_name`, `finish_reason`…;
  - `usage_metadata`: input/output/total tokens in a standard shape;
  - `tool_calls`, `id`.
- **What a parser does:** takes that message (or text) and returns something your code can use directly. It's the last step of the chain: `prompt | model | parser`.

| Parser | Output | Tell the model the format? | Use when |
|---|---|---|---|
| `StrOutputParser()` | `str` | No | Plain text answers, streaming text to a UI |
| `CommaSeparatedListOutputParser()` | `list[str]` | **Yes**: `parser.get_format_instructions()` | Short lists: tags, keywords, product names |
| `JsonOutputParser()` | `dict` | Yes | Flexible JSON; strips ```` ```json ```` fences |
| `PydanticOutputParser(pydantic_object=M)` | `M` object (validated, types coerced) | Yes | Typed records when the model has no tool calling / JSON mode |
| `model.with_structured_output(M)` | `M` object | No (schema sent via tool calling / JSON mode) | **Default choice for structured output today** (see A02) |

> **Rule:** a parser only *reads* the output; it can't make the model produce the right format. That's the prompt's job (format instructions) or the provider's (structured output).

### LCEL and RunnableParallel (Day 4)
- **LCEL** = composing Runnables with `|`. Every step has the same interface (`invoke`, `batch`, `stream`, async), so the whole chain does too.
- **`RunnableParallel(a=chain_a, b=chain_b)`:** gives the **same input** to every branch, runs them concurrently, and returns `{"a": ..., "b": ...}`.
  - Different variables per branch? Pass **one dict with all of them**: `{"topic_a": "python", "topic_b": "java"}`. Each prompt takes only the keys it needs (the class "try topic_a / topic_b" exercise).
  - A plain **dict inside a chain** is turned into a `RunnableParallel` automatically: `{"a": chain_a, "b": chain_b} | next_step`.
  - `RunnablePassthrough()` as a branch passes the input through unchanged, e.g. to keep the original question next to the answer.

## Key terms
- **System prompt** — top-level instruction defining behaviour and guardrails.
- **In-context learning** — the model learns a pattern from examples *in the prompt*, with no retraining.
- **PromptValue** — the filled template output; can become a string or a list of messages.
- **Output parser** — chain step that converts model output into a usable Python type.
- **`RunnableParallel`** — runs several Runnables on the same input concurrently; output is a dict.
- **Runnable** — LangChain's common interface: `invoke`, `batch`, `stream` (+ async `a…` versions).
- **LCEL** — LangChain Expression Language: building chains with `|`.
- **Prompt injection** — user input that tries to override your instructions.
