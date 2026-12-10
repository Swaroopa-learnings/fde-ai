# 6. Technical Flow — Prompting

[← Back to topic](README.md)

## Big picture
```mermaid
flowchart LR
    U[User input] --> T[ChatPromptTemplate<br/>system · placeholder · human]
    H[(Chat history)] --> T
    V[Variables<br/>name, context…] --> T
    T -->|template.invoke| PV[ChatPromptValue<br/>list of messages]
    PV -->|model.invoke| M[Chat model<br/>init_chat_model]
    M --> A[AIMessage]
    A --> P{Need structure?}
    P -->|yes| S[Parser / with_structured_output<br/>→ validated JSON]
    P -->|no| R[Text reply]
    S --> App[App logic / DB / UI]
    R --> App
```

## Step-by-step flow
| Step | Component | What happens (technical) | Input → Output |
|---|---|---|---|
| 1 | Prompt design | Choose technique: zero / one / few-shot + role, context, constraints, structure | requirement → template text |
| 2 | `ChatPromptTemplate([...])` | Parses each `(role, text)` tuple, detects `{variables}` and placeholders | tuples → template object |
| 3 | `template.invoke(vars)` | Validates required vars, substitutes values, expands the placeholder into N messages | dict → `ChatPromptValue` |
| 4 | Message conversion | `("system",…)` → `SystemMessage`, `("human",…)` → `HumanMessage`, `("ai",…)` → `AIMessage` | tuples → message objects |
| 5 | `model.invoke(prompt_value)` | Integration maps messages to provider roles (`system/user/assistant`), adds params (temperature, top_p, max_tokens) | messages → API request |
| 6 | LLM | Reads the system rules, then the examples/history, then the last human message; generates tokens under the sampling params | tokens → tokens |
| 7 | Response | `AIMessage` with content + usage | → `AIMessage` |
| 8 | Post-processing | Strip fences/prefixes, parse JSON, validate (Pydantic), retry on failure | text → typed object |

## Sequence (chatbot turn with history)
```mermaid
sequenceDiagram
    participant User
    participant App
    participant Mem as History store
    participant TPL as ChatPromptTemplate
    participant LLM as Chat model
    User->>App: "Where is my order?"
    App->>Mem: load last N turns
    Mem-->>App: [human, ai, human, ai]
    App->>TPL: invoke({history, user_input})
    TPL-->>App: [System, ...history..., Human("Where is my order?")]
    App->>LLM: invoke(messages, temperature=0.2)
    LLM-->>App: AIMessage(content=…)
    App->>App: validate / parse
    App->>Mem: append Human + AI turn
    App-->>User: reply
```

## How the message list is assembled (class example)
```
SystemMessage : "You are a helpful AI bot. Your name is Bob."    ← from ("system", "...{name}")
HumanMessage  : "Hello, how are you doing?"                      ← fixed example turn
AIMessage     : "I'm doing well, thanks!"                        ← fixed example turn (one-shot style)
HumanMessage  : "What is your name?"                             ← from ("human", "{user_input}")
→ LLM: "I'm Bob—nice to meet you!"
```

## Failure paths & handling
| Failure point | What happens | Handling |
|---|---|---|
| Missing template variable | `KeyError` at `template.invoke` | Validate input dict; use `partial()` for defaults |
| Literal braces in a template | Treated as a variable | Escape `{{ }}` |
| Output not valid JSON | Parse error downstream | `with_structured_output`, retry with an error message |
| Label not in the allowed set | Wrong routing | Enum in schema; fall back to "Other / human review" |
| History too long | Context overflow / high cost | Keep last N turns, or summarise older ones |
| Injection in user text | Model breaks rules | Role separation, output validation, guardrails |

## Where it fits in a production stack
```
Prompt templates (versioned in git)  →  LangChain chain: template | model | parser
        ↑                                              ↓
  eval dataset (accuracy per prompt version)    logs: prompt version, tokens, latency
```
