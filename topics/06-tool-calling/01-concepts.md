# 1. Concepts — Tool Calling

[← Back to topic](README.md)

## Topics covered
| # | Concept | One-line definition |
|---|---|---|
| 1 | Tool | A function the LLM can request: call an API, query a database, do exact maths |
| 2 | Tool calling (function calling) | The model returns **which** function to run and **with what arguments**, instead of an answer |
| 3 | `@tool` | LangChain decorator that turns a Python function into a tool with a name, description and input schema |
| 4 | `bind_tools()` | Sends the tool definitions with every call to the model. Runs nothing |
| 5 | `response.tool_calls` | List of requested calls, each with `name`, `args` and `id`. Empty when the model answers directly |
| 6 | `ToolMessage` | Carries a tool's result back to the model |
| 7 | `tool_call_id` | Links a result to the request it answers |
| 8 | Tool loop | Call the model → run the requested tools → call again, until no more tools are requested |
| 9 | `create_agent` | LangChain 1.x agent that runs this loop for you |
| 10 | Middleware ✨ | Hooks around the agent's loop: error handling, call limits, human approval |

✨ = not in class.

## Explanations

### Why tools
An LLM only produces text. It doesn't know today's weather, can't see your database, and can get arithmetic wrong. Tools give it **live data**, **exact results** and **actions**.

### Who does what
| Step | Done by |
|---|---|
| Decide that a tool is needed, pick it, fill in the arguments | LLM |
| Run the function, call the API, check permissions | **Your Python code** |
| Turn the result into an answer | LLM |

**The model never executes anything.** This is the most common interview question on the topic.

### What the model sees
`@tool` builds the definition from your function:
| Part of the function | Becomes |
|---|---|
| Name `get_weather` | Tool name |
| Docstring | Description: how the model decides **when** to use it |
| Type hints `city: str` | Input schema: what arguments it must give |

The function body is never sent. So the docstring is a prompt; write it like one.

### Three ways shown in class
| | Plain function | `bind_tools` | `create_agent` |
|---|---|---|---|
| Who picks the function | You | LLM | LLM |
| Who runs it | You | You, in your loop | The agent |
| Code to write | Least | Most | Little |
| Control over each step | Full | Full | Through middleware |
| Good for | Fixed steps | Learning, custom flows | Most apps |

### One tool, two model calls
```
question → LLM: "call add_numbers(25, 35)" → Python: 60 → LLM: "25 + 35 = 60"
```
The second call needs three things: the **question**, the model's **tool request**, and the **result** as a `ToolMessage`.

### Several tools
- **Parallel:** one response can hold several tool calls. In class the model asked for add, multiply and divide together. Run them all and send one `ToolMessage` for each.
- **Sequential:** when one result is needed for the next call, the model asks again in a later round. That's why a loop is needed, with a maximum number of rounds.

### Tool calling vs MCP
Tool calling is how a **model asks** for a function. [MCP](../04-mcp/README.md) is how an **app finds and calls** functions that live in another process. An agent using MCP still does tool calling.

## Key terms
- **Schema** — the machine-readable list of a tool's parameters and their types.
- **Tool choice** — setting that lets the model decide (`auto`), forces a tool, or forbids tools.
- **Agent** — LLM + tools + a loop.
- **Idempotent** — running it twice has the same effect as once; important when calls are retried.
