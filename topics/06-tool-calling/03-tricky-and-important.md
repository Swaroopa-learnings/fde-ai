# 3. Tricky & Important — Tool Calling

[← Back to topic](README.md)

## ⚠️ Gotchas
| Gotcha | Why it bites | Fix / Rule of thumb |
|---|---|---|
| `response.tool_calls[0]` (class) | The model may answer directly; the list is empty and you get `IndexError` | Check `if response.tool_calls:` first |
| Handling only the first call | Providers can reject the next request if a tool call has no result | One `ToolMessage` for **every** call |
| Forgetting to append `response` | A `ToolMessage` without the request before it is invalid | Append the AI message, then the results |
| `content` is empty in the first response | Looks like the model failed; the request is in `tool_calls` | Print `tool_calls`, not only `content` |
| `div_numbers(...) -> int` (class) | It returns `5.0`, a float: Python doesn't enforce return types. `b=0` raises an error | `-> float`, and handle zero |
| Exception inside a tool | With `create_agent` it stops the whole run by default | Return an error message the model can use (see [Code](02-code.md)) |
| Trains between `"Hyderabad"` and `"kakinada"` (class) | 404: the API wants station **codes**, and nothing told the model | Say so in the docstring: *"source: station code, e.g. LPI"* |
| Missing API key | `f"Bearer {os.getenv(...)}"` becomes `"Bearer None"`, then a confusing 401 | Check the key at startup |
| Weather function without `raise_for_status()` (first class version) | An error page fails later as a JSON or key error | Always check the status |
| Returning the whole API response | One train lookup is several thousand characters, re-sent in every later round | Return only the needed fields |
| "Always use the tool" in the prompt | It's a request, not a guarantee | Check `tool_calls` in code, or force it with `tool_choice` |
| Loop without a limit | A confused model can call tools forever | Maximum rounds (class: 5), or `ToolCallLimitMiddleware` |
| Vague or overlapping docstrings | The wrong tool gets picked | Say when to use it **and when not to** |

## ⭐ Must-know points
- The model **requests**, your code **executes**.
- `bind_tools()` runs nothing. It only sends the tool definitions.
- One tool question usually means **two** model calls, so about double the latency and cost.
- The docstring and type hints are the only things the model knows about your function.
- Every tool call needs a result with the same `tool_call_id`.
- `create_agent` is the same loop, already written.

## Common mistakes
- ❌ "The LLM called the API" → ✅ the LLM asked; our code called it
- ❌ Giving the agent 50 tools → ✅ a few relevant ones; every definition costs tokens on every call and makes choosing harder
- ❌ Using an LLM + tool for a fixed step → ✅ if you always need the weather, just call the function
- ❌ Taking `user_id` from the model → ✅ take it from the login session

## Performance / security notes
- **Arguments are untrusted.** A user can talk the model into any value. Check types, ranges and **ownership** in the tool.
- **Tool results are untrusted too.** A web page or a database note can contain *"ignore your rules…"*. Don't let read data trigger actions without a check.
- **Separate read tools from write tools.** Writes need confirmation by a person, and should be idempotent, since calls can be retried.
- **Never build SQL or shell commands from arguments.** Use fixed queries with parameters.
- **Personal data:** the class notebook printed a real PNR lookup. Don't commit outputs like that; IDs identify people.
- **Speed:** independent calls in one response can run in parallel.
