# 6. Technical Flow — Tool Calling

[← Back to topic](README.md)

## Big picture
```mermaid
flowchart LR
    Q[Question] --> M["LLM<br/>+ tool definitions"]
    M --> D{tool_calls?}
    D -->|no| A[Final answer]
    D -->|yes| V["Your code:<br/>check + run"]
    V --> API[("API / DB /<br/>calculation")]
    API --> T["ToolMessage<br/>same tool_call_id"]
    T --> M
```

## Step-by-step flow (class weather example)
| Step | Component | What happens (technical) | Input → Output |
|---|---|---|---|
| 1 | `@tool` | Reads the function's name, docstring and type hints | function → tool with a schema |
| 2 | `bind_tools` | Attaches the definitions to the model | tools → model that sends them on each call |
| 3 | First `invoke` | The model decides a tool is needed | question → `AIMessage` with `tool_calls` |
| 4 | Read the call | `name`, `args`, `id` | → `get_weather`, `{"city": "Hyderabad"}`, `call_abc123` |
| 5 | Run the tool | Arguments are checked against the schema, then HTTP GET to the weather API | args → `{"temperature": "26", …}` |
| 6 | `ToolMessage` | Result as text, plus the call's ID | dict → message |
| 7 | Second `invoke` | Question + tool request + result | 3 messages → final answer |

## Messages at the second call
```
user:       What is the current weather in Hyderabad, comfortable to go outside?
assistant:  (no text)  tool_calls=[get_weather(city="Hyderabad"), id=call_abc123]
tool:       {"city": "Hyderabad", "temperature": "26", ...}   tool_call_id=call_abc123
                                   ▼
assistant:  It's 26°C and clear in Hyderabad, so ...
```

## Sequence: several tools (class example)
```mermaid
sequenceDiagram
    participant App
    participant LLM
    participant Tools as Python tools
    App->>LLM: system + question + 3 tool definitions
    LLM-->>App: tool_calls: add, multiply, divide
    App->>Tools: add_numbers(25, 35)
    Tools-->>App: 60
    App->>Tools: multiply_numbers(10, 5)
    Tools-->>App: 50
    App->>Tools: div_numbers(20, 4)
    Tools-->>App: 5.0
    App->>LLM: all messages + 3 ToolMessages
    LLM-->>App: answer, no tool_calls (can't subtract: no tool)
```

## What each part costs
| | Model calls | Notes |
|---|---|---|
| No tool needed | 1 | The tool definitions are still sent and paid for |
| One tool, or several in parallel | 2 | |
| Three tools, each needing the previous result | 4 | Every round re-sends all earlier messages |

## Failure paths & handling
| Failure point | What happens | Handling |
|---|---|---|
| Model answers without a tool | `tool_calls` is empty | Check before reading `[0]`; use `tool_choice` if a tool is required |
| Unknown tool name | Not in `tool_map` | Class: raise an error. Better: return an error listing the valid names |
| Wrong or missing arguments | `ValidationError` before your function runs | Return the message to the model so it can correct them |
| API slow or down | The request waits, then fails | Timeout, retry, then a clear error result |
| API returns 401 | Bad or missing key | Alert the team; the model can't fix this |
| Result too large | Context fills up, cost rises | Return selected fields, limit the rows |
| Too many rounds | Loop hits the limit | Stop and tell the user, or hand over to a person |
| Write tool called by mistake | Real data changes | Confirmation outside the model |

## Where it fits in a production stack
```
User (web, app, WhatsApp)
        │  user_id from login
        ▼
Agent service ── LLM provider        picks the tool + arguments
        │
        ├── validation + permission check      (code, for every call)
        ├── read tools  → APIs, databases      timeout, field selection
        ├── write tools → human confirmation   idempotency key
        └── logs: tool, arguments (masked), result size, time, success
```
