# 6. Technical Flow — Memory

[← Back to topic](README.md)

## Big picture
```mermaid
flowchart LR
    U[User] --> A["App"]
    A -->|"1 load by session_id"| ST[("Short-term<br/>messages")]
    A -->|"2 load by user_id"| LT[("Long-term<br/>facts")]
    A -->|"3 system + facts + history + question"| M["LLM<br/>(stateless)"]
    M -->|"4 answer"| A
    A -->|"5 save question + answer"| ST
    A -->|"6 save lasting facts"| LT
    A --> U
```
The class notebooks cover steps 1, 3, 4 and 5. Steps 2 and 6 are the ✨ additions.

## Step-by-step flow (class SQLite example)
| Step | Component | What happens (technical) | Input → Output |
|---|---|---|---|
| 1 | Open | `SQLChatMessageHistory(session_id, connection)` connects and creates `message_store` if it's missing | file path → history object |
| 2 | Load | `history.messages` reads the rows for this `session_id` and turns the JSON into message objects | rows → `[HumanMessage, AIMessage, …]` |
| 3 | Build | `[SystemMessage, *history.messages, HumanMessage(question)]` | → full message list |
| 4 | Call | `llm.invoke(messages)` sends everything to Groq | list → `AIMessage` |
| 5 | Save | `history.add_messages([...])` inserts two rows | messages → rows |
| 6 | Next question | Steps 2–5 again, with a list two messages longer | |

## What the model receives
```
No memory                      With memory
─────────                      ───────────
system: You are a mentor       system: You are a mentor
human:  What is my name?       human:  My name is Sai Kiran. ...
                               ai:     Hi Sai Kiran! ...
→ "I don't have that"          human:  What is my name?
                               → "Your name is Sai Kiran."
```

## Sequence: restart in the middle
```mermaid
sequenceDiagram
    participant User
    participant App
    participant DB as SQLite
    participant LLM
    User->>App: "My name is Sai Kiran"
    App->>DB: load student-101
    DB-->>App: no messages
    App->>LLM: system + question
    LLM-->>App: "Hi Sai Kiran!"
    App->>DB: save 2 messages
    Note over App: program stops and starts again
    User->>App: "What is my name?"
    App->>DB: load student-101
    DB-->>App: 2 messages
    App->>LLM: system + 2 messages + question
    LLM-->>App: "Your name is Sai Kiran."
    App->>DB: save 2 messages
```

## How the request grows
If each question + answer is about 500 tokens and nothing is trimmed:
| Turn | History sent | Total history tokens sent so far |
|---|---|---|
| 1 | 0 | 0 |
| 10 | 4,500 | 22,500 |
| 20 | 9,500 | 95,000 |
| 50 | 24,500 | 612,500 |

## Failure paths & handling
| Failure point | What happens | Handling |
|---|---|---|
| No history sent | "I don't have that information" (class) | Load and send history |
| Process restarts with RAM memory | All chats lost | Database-backed memory |
| Wrong or shared `session_id` | Empty memory, or another person's chat | Server-side IDs with an ownership check |
| Database down on load | Can't read the history | Answer without memory and say so, or show an error; don't pretend to remember |
| Model call fails after saving the question | A question without an answer stays in history | Save question and answer together after success (as notebook 2 does) |
| Two messages at once in one session | Messages saved out of order | Handle one message per session at a time |
| History too long | Context-window error, high cost | Trim or summarise before the call |
| Card number in a message | Stored in plain text and re-sent every turn | Mask in code before saving **and** before the call |

## Where it fits in a production stack
```
Channels (web, app, WhatsApp)
        │  user_id from login · thread_id per conversation
        ▼
Agent service (no local state, so any server can answer)
        ├── checkpointer → Postgres / Redis   messages per thread, with expiry
        ├── store        → Postgres / vector  facts per user
        ├── live systems → APIs / MCP servers balances, order status (never from memory)
        └── LLM provider                      stateless
```
