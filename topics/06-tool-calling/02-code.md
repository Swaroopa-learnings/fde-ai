# 2. Code — Tool Calling

[← Back to topic](README.md)

**Code (self-contained, in this repo):** [`code/`](code/) · [`code/requirements.txt`](code/requirements.txt)

| Notebook | `.py` copy | Shows |
|---|---|---|
| [`tool-calling-basics.ipynb`](code/tool-calling-basics.ipynb) | [`tool_calling_basics.py`](code/tool_calling_basics.py) | A tool without an LLM, real APIs (weather, trains), first agent |
| [`bind-tools.ipynb`](code/bind-tools.ipynb) | [`bind_tools.py`](code/bind_tools.py) | `bind_tools`: one tool step by step, then a loop with three tools |
| [`create-agent.ipynb`](code/create-agent.ipynb) | [`create_agent.py`](code/create_agent.py) | The same with `create_agent` |

<sub>Original: [GEN-AI › Tools](https://github.com/CloudTechDevOps/GEN-AI/tree/main/Tools) @ `26749e8`, reference only (may become private). A train booking number (PNR) was removed from the first notebook.</sub>

## How to run
Needs `GROQ_API_KEY` in `.env`. The train examples also need `RAILRADAR_API_KEY`; without a valid key they print a 401 error and the script continues.
```bash
pip install -r topics/06-tool-calling/code/requirements.txt
```
```bash
cd topics/06-tool-calling/code && python bind_tools.py
```

---
## 1. A tool without an LLM
```python
@tool
def add_numbers(a: int, b: int) -> int:
    """Add two numbers and return the result."""
    return a + b

add_numbers.invoke({"a": 25, "b": 35})     # 60
```
A tool is still Python: call it with `.invoke({...})` and test it before any LLM is involved.

## 2. Wrapping a real API
```python
@tool
def get_weather(city: str) -> dict:
    """Get current temperature, feels-like temperature and weather conditions."""
    response = requests.get(f"https://wttr.in/{city}?format=j1", timeout=15)
    response.raise_for_status()
    current = response.json()["current_condition"][0]
    return {"city": city, "temperature": current["temp_C"], ...}
```
Good habits here: a **timeout**, `raise_for_status()`, and returning **only the useful fields** instead of the whole JSON.

The train tools add one more: they catch the error and return `{"error": "..."}`, so the model can read what went wrong.

## 3. One tool with `bind_tools`
```python
llm = llm.bind_tools([add_numbers])

response = llm.invoke(question)                       # 1. the model asks for a tool
call = response.tool_calls[0]                         #    {'name': 'add_numbers', 'args': {'a': 25, 'b': 35}, 'id': 'fc_...'}
result = add_numbers.invoke(call["args"])             # 2. Python runs it

final = llm.invoke([                                  # 3. the model reads the result
    {"role": "user", "content": question},
    response,
    {"role": "tool", "tool_call_id": call["id"], "content": str(result)},
])
```
**Observed:** *"25 + 35 = 60. 60 is **not** greater than 100."*

The dict with `"role": "tool"` is the same as `ToolMessage(content=..., tool_call_id=...)`.

## 4. Several tools: the loop
```python
tool_map = {tool.name: tool for tool in tools}

for i in range(5):                                    # safety limit
    response = llm_with_tools.invoke(messages)
    messages.append(response)
    if not response.tool_calls:                       # no more requests = final answer
        break
    for call in response.tool_calls:
        result = tool_map[call["name"]].invoke(call["args"])
        messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))
else:
    raise RuntimeError("Maximum tool-calling iterations reached.")
```
<sub>Shortened: the class version also raises an error for an unknown tool name.</sub>

`for … else`: the `else` runs only if the loop was never stopped by `break`.

**Observed** for *"Add 25 and 35. Also multiply 10 and 5, and divide 20 by 4, subtract 15 from 50."*:
- Round 1: three tool calls in **one** response (add, multiply, divide).
- Round 2: no tool calls. It gives the three results and says it can't subtract, because no such tool exists. The strict system prompt is what makes it say so instead of guessing.

## 5. The same with `create_agent`
```python
agent = create_agent(llm, [add_numbers], system_prompt="...use only the provided tools...")
response = agent.invoke({"messages": [{"role": "user", "content": question}]})
print(response["messages"][-1].content)
```
The loop, the `ToolMessage`s and the IDs are handled for you. `response["messages"]` holds every step; print all of it when debugging.

**Observed:** asked *"what is my current location"*, the weather agent called no tool and asked for the city. A good result: it had no way to know.

---
## ✨ Shortcut: pass the whole call (not in class)
```python
message = add_numbers.invoke(call)      # the full call, not call["args"]
messages.append(message)                # already a ToolMessage with the right tool_call_id
```

## ✨ Return errors to the model (not in class)
By default, an exception inside a tool stops the whole agent. With this, the model can fix its arguments or explain the problem:
```python
from langchain.agents.middleware import wrap_tool_call
from langchain.messages import ToolMessage

@wrap_tool_call
def safe_tools(request, handler):
    try:
        return handler(request)
    except Exception as e:                  # log e; don't send internal details to the model
        return ToolMessage("Tool failed. Check the arguments.",
                           tool_call_id=request.tool_call["id"], status="error")

agent = create_agent(llm, tools, middleware=[safe_tools])
```

## ✨ Limits and human approval (not in class)
```python
from langchain.agents.middleware import ToolCallLimitMiddleware, HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

agent = create_agent(llm, tools, checkpointer=InMemorySaver(), middleware=[
    ToolCallLimitMiddleware(run_limit=5, exit_behavior="end"),
    HumanInTheLoopMiddleware(interrupt_on={"block_card": True}),     # pause before this tool
])
result = agent.invoke({"messages": [...]}, config)
result["__interrupt__"]                                              # shows the waiting tool call
agent.invoke(Command(resume={"decisions": [{"type": "approve"}]}), config)
```
Approval needs a checkpointer, because the agent has to remember where it stopped.

<sub>Class scripts were run on 2026-12-30. The ✨ patterns were tested with a fake model on langchain 1.7.1 / langgraph 1.3.6.</sub>
