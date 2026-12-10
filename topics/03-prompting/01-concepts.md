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

## Key terms
- **System prompt** — top-level instruction defining behaviour and guardrails.
- **In-context learning** — the model learns a pattern from examples *in the prompt*, with no retraining.
- **PromptValue** — the filled template output; can become a string or a list of messages.
- **Runnable** — LangChain's common interface: `invoke`, `batch`, `stream` (+ async `a…` versions).
- **LCEL** — LangChain Expression Language: building chains with `|`.
- **Prompt injection** — user input that tries to override your instructions.
