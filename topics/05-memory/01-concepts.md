# 1. Concepts — Memory

[← Back to topic](README.md)

## Topics covered
| # | Concept | One-line definition |
|---|---|---|
| 1 | Stateless LLM | The model keeps nothing between calls; it only sees the messages in the current request |
| 2 | Memory | Your app stores past messages or facts and sends the useful ones again |
| 3 | Chat history | The ordered list of human / AI / tool messages in a conversation |
| 4 | Short-term memory | Memory of the **current conversation** |
| 5 | Long-term memory | Information that lasts **beyond** the current run or conversation |
| 6 | `InMemoryChatMessageHistory` | Chat history in RAM; gone when the program stops (deprecated, see [Tricky](03-tricky-and-important.md)) |
| 7 | `SQLChatMessageHistory` | Chat history in a SQL database (class: a SQLite file) |
| 8 | `session_id` | The key that says which conversation a message belongs to |
| 9 | Checkpointer ✨ | LangGraph's built-in short-term memory: saves an agent's state per `thread_id` |
| 10 | Store ✨ | LangGraph's long-term memory: facts saved per user, readable from any conversation |

✨ = not in class; the class notebook ends with an empty "LangGraph" heading, so this is likely next.

## Explanations

### Why an LLM forgets
Each `invoke()` is a separate request. In class the agent was told *"My name is Kiran"* and asked for the name in a second `invoke()`. It answered *"I don't have that information"*: the second request contained only the question.

The system prompt said *"Remember information shared by the student"*. That changed nothing. **An instruction to remember is not memory**; the earlier message has to be in the request.

### How memory works
```
load saved messages → add the new question → call the model → save question + answer
```
All chat memory is this loop. The only real choices are **where** you save and **how much** you send back.

### Three levels shown in class
| | No memory | In RAM | In SQLite |
|---|---|---|---|
| Class used | — | `InMemoryChatMessageHistory` | `SQLChatMessageHistory` |
| Remembers the next question | ❌ | ✅ | ✅ |
| Survives a program restart | ❌ | ❌ | ✅ |
| Separates conversations | — | One object per chat (you manage it) | `session_id` |
| Good for | One-off tasks | Demos, tests | Small apps; use Postgres or Redis at scale |

### "Long-term" has two meanings
- **In class:** history saved in a database, so it survives a restart.
- **In LangGraph and most interviews:** facts about a user that are available in **every** conversation ("prefers email", "goal: FDE").

By the second meaning, the SQLite example is *persistent short-term memory*: a new `session_id` starts empty. Say which meaning you're using.

| | Short-term | Long-term |
|---|---|---|
| Scope | One conversation | One user, all conversations |
| Contains | Messages | Facts, preferences, past outcomes |
| Key | `session_id` / `thread_id` | `user_id` |
| LangGraph tool | Checkpointer | Store |

### Kinds of long-term memory
| Kind | Stores | Example |
|---|---|---|
| Semantic | Facts | "Works with Python and AWS" |
| Episodic | Past events | "Last ticket: refund, solved by replacement" |
| Procedural | How to behave | "Answer this user in short bullet points" |

### Keeping history small
Everything you send is paid for again on every turn, and the context window is limited.
| Method | How | Loses |
|---|---|---|
| Window / trim | Keep only the last N messages or tokens | Everything older |
| Summarise | Replace old messages with a short summary | Detail; costs one extra model call |
| Extract facts | Save key facts, drop the messages | Anything not extracted |
| Retrieve | Search old messages and send only the relevant ones | Whatever the search misses |

## Key terms
- **Stateless** — nothing is kept between requests.
- **Session / thread** — one conversation, identified by an ID.
- **Persistence** — saving to disk or a database so data survives a restart.
- **Context window** — the maximum tokens per call; history, question and answer share it.
