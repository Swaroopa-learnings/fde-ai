# 2. Code — Memory

[← Back to topic](README.md)

**Code (self-contained, in this repo):** [`code/`](code/) · [`code/requirements.txt`](code/requirements.txt)

| Notebook | `.py` copy | Shows |
|---|---|---|
| [`memory-short-term.ipynb`](code/memory-short-term.ipynb) | [`memory_short_term.py`](code/memory_short_term.py) | Agent without memory, then with history in RAM |
| [`memory-long-term.ipynb`](code/memory-long-term.ipynb) | [`memory_long_term.py`](code/memory_long_term.py) | History saved in SQLite |

<sub>Original: [GEN-AI › Memories](https://github.com/CloudTechDevOps/GEN-AI/tree/main/Memories) @ `26749e8`, reference only (may become private).</sub>

## How to run
Needs `GROQ_API_KEY` in `.env`.
```bash
pip install -r topics/05-memory/code/requirements.txt
```
```bash
cd topics/05-memory/code && python memory_short_term.py
```
```bash
cd topics/05-memory/code && python memory_long_term.py
```
Run the second script twice: it creates `student_memory.db` on the first run and finds the old messages on the second.

---
## 1. No memory
```python
agent = create_agent(model=llm, tools=[], system_prompt="... Remember information shared by the student ...")

agent.invoke({"messages": [{"role": "user", "content": "My name is Kiran. I have 5 years of experience. ..."}]})
agent.invoke({"messages": [{"role": "user", "content": "What is my name and experience?"}]})
```
**Observed:** *"I'm sorry, but I don't have that information."* The second call contains only the second question.

## 2. Short-term memory in RAM
```python
history = InMemoryChatMessageHistory()

question = "My name is naresh. I know Python and AWS."
history.add_user_message(question)                          # 1. save the question
response = agent.invoke({"messages": history.messages})     # 2. send the WHOLE history
history.add_messages(response["messages"][len(history.messages):])   # 3. save only the new messages
```
**Observed:** asked *"What is my name?"* next, it answers *"Your name is Naresh."*

**Why the slice in step 3?** The agent returns the messages you sent **plus** the new ones. `[len(history.messages):]` skips the ones already saved; without it every message would be stored twice. It also keeps tool calls and tool results, not only the final answer.

## 3. Long-term memory in SQLite
```python
history = SQLChatMessageHistory(
    session_id="student-101",                      # which conversation
    connection="sqlite:///student_memory.db",      # file in the current folder
)

messages = [
    SystemMessage(content="You are an AI Student Mentor."),
    *history.messages,                             # old messages, read from the database
    HumanMessage(content=question),
]
response = llm.invoke(messages)                    # plain model call, no agent

history.add_messages([HumanMessage(content=question), AIMessage(content=response.content)])
```
**Observed:** *"Your name is **Sai Kiran**."*, read back from the file.

**What is in the file:** one table, `message_store(id, session_id, message)`, with each message as JSON.
The class database held 6 rows. The first AI answer was 7,446 characters (roughly 1,900 tokens) and was sent again with every later question, even *"What is my name?"*. The question itself was stored twice because the cell was run twice.

| | Notebook 1 (RAM) | Notebook 2 (SQLite) |
|---|---|---|
| Calls | `create_agent` | `llm.invoke` directly |
| System prompt | Set once on the agent | Added to the list on every call |
| Saves | All new messages | Only question + answer text |

---
## ✨ The current way: a checkpointer (not in class)
`InMemoryChatMessageHistory` is deprecated. With a checkpointer the agent loads and saves by itself, so you send only the new message:
```python
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent(model=llm, tools=[], checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "student-101"}}        # same role as session_id

agent.invoke({"messages": [{"role": "user", "content": "My name is Kiran."}]}, config)
agent.invoke({"messages": [{"role": "user", "content": "What is my name?"}]}, config)   # it knows
```
To survive a restart, change only the checkpointer:
```python
from langgraph.checkpoint.sqlite import SqliteSaver       # pip install langgraph-checkpoint-sqlite

with SqliteSaver.from_conn_string("agent_memory.db") as saver:
    agent = create_agent(model=llm, tools=[], checkpointer=saver)
    agent.invoke({"messages": [...]}, config)
```

## ✨ Keep history small (not in class)
```python
from langchain.agents.middleware import SummarizationMiddleware

agent = create_agent(model=llm, tools=[], checkpointer=InMemorySaver(), middleware=[
    SummarizationMiddleware(model=llm, trigger=("tokens", 4000), keep=("messages", 20)),
])   # above 4000 tokens: summarise the old messages, keep the last 20
```
Without an agent, use `trim_messages`:
```python
from langchain_core.messages import trim_messages

trim_messages(messages, max_tokens=10, token_counter=len,   # len = count messages, not tokens
              strategy="last", include_system=True, start_on="human")
```

## ✨ Facts across conversations: a store (not in class)
```python
from dataclasses import dataclass
from langchain.tools import tool, ToolRuntime
from langgraph.store.memory import InMemoryStore

@dataclass
class Ctx:
    user_id: str

@tool
def save_fact(key: str, value: str, runtime: ToolRuntime[Ctx]) -> str:
    """Save one lasting fact about the user, e.g. key='goal', value='become an FDE'."""
    runtime.store.put(("facts", runtime.context.user_id), key, {"value": value})
    return "saved"

agent = create_agent(llm, [save_fact], store=InMemoryStore(), context_schema=Ctx, checkpointer=InMemorySaver())
agent.invoke({"messages": [...]}, config, context=Ctx(user_id="u1"))
```
The `user_id` comes from **your app**, not the model: the model only sees `key` and `value`, so it can't write to another user's memory.

<sub>The ✨ patterns were tested with a fake model on langchain 1.7.1 / langgraph 1.3.5.</sub>
