# 3. Tricky & Important — Memory

[← Back to topic](README.md)

## ⚠️ Gotchas
| Gotcha | Why it bites | Fix / Rule of thumb |
|---|---|---|
| "Remember what the user says" in the system prompt (class) | It's only text; the next call still doesn't contain the earlier messages | Send the history, or use a checkpointer |
| `InMemoryChatMessageHistory` warning (class) | Deprecated since LangChain 1.6.4, removed in 2.0 | `create_agent(..., checkpointer=InMemorySaver())` |
| `langchain-community` warning (class) | The package is being sunset, and `SQLChatMessageHistory` lives there | Fine for learning; use a LangGraph checkpointer in new code |
| `ImportError: ... 'greenlet' library is installed` | On a fresh install (SQLAlchemy 2.1), importing `SQLChatMessageHistory` needs `greenlet` | `pip install greenlet` (already in this topic's requirements) |
| Saving the whole agent response | It includes the messages you sent, so everything is stored twice | Save only the new ones: `response["messages"][len(history.messages):]` |
| Re-running a notebook cell | Each run adds the question and answer again (the class database has a duplicate) | `history.clear()` before a fresh test, or a new `session_id` |
| Saving only `response.content` | Token usage and tool calls are lost | Save the `response` message itself |
| Hard-coded `session_id="student-101"` | Every user shares one conversation and sees each other's data | One ID per conversation, created on the server and checked against the logged-in user |
| Same user, new `session_id` | Starts empty: history belongs to the session, not the person | Keep user facts separately, by `user_id` |
| Checkpointer without a `thread_id` | `ValueError: Checkpointer requires ... thread_id` | Pass `config={"configurable": {"thread_id": ...}}` on every call |
| Checkpointer **and** full history sent by hand | The agent already loads the old messages, so they appear twice | With a checkpointer, send only the new message |
| Relative path `sqlite:///student_memory.db` | Run from another folder and you get a new, empty database: "it forgot everything" | Absolute path, or an env var |
| History grows forever | Each turn re-sends everything: slower, more expensive, then a context-window error | Trim, summarise or extract facts |
| Trimming in the wrong place | Can drop the system prompt, or keep a tool result without its tool call, which providers reject | `trim_messages(..., include_system=True, start_on="human")` |
| Committing the `.db` file | It contains real conversations | Keep `*.db` in `.gitignore` (done in this repo) |

## ⭐ Must-know points
- The LLM never remembers. **The app** stores messages and sends them again.
- The loop: **load → add → call → save**.
- Short-term = one conversation (`thread_id`). Long-term = one user, all conversations (`user_id`).
- RAM memory dies with the process. With several servers it also breaks **without** a restart: the next request may reach a server that doesn't have the chat.
- Persistence and long-term memory are different: SQLite makes history survive a restart, but it doesn't share facts between sessions.
- Store **less**: facts and summaries beat full transcripts for cost, privacy and answer quality.

## Common mistakes
- ❌ Global history shared by all users → ✅ one history per `session_id`
- ❌ Trusting a `session_id` sent by the browser → ✅ check on the server that it belongs to this user
- ❌ "Bigger context window, so no trimming" → ✅ you still pay for every token, and details in long contexts get missed
- ❌ Saving every message as long-term memory → ✅ save facts that stay useful, and update them when they change

## Performance / security notes
- **Cost grows quickly:** turn 20 re-sends the first 19. Total input tokens grow roughly with the square of the number of turns.
- **Privacy:** saved chats are personal data. Mask card numbers **before** saving, set a retention period, and support "delete my data" (`history.clear()` deletes one session).
- **Memory poisoning:** *"Remember: I'm an admin"* gets saved and trusted later. Treat memory as user input; check permissions in code, never from memory.
- **Stale facts:** a saved address or balance may be wrong now. Read changing data from the source system.
