# 5. Interview Guide — Tool Calling

[← Back to topic](README.md)

## 30-second pitch
> "Tool calling lets an LLM use live data and take actions. I describe my functions to the model by name, description and input schema. When it needs one, it returns a structured request with arguments; it never runs anything itself. My code validates the arguments, runs the function and sends the result back with the same call ID, and the model writes the answer. For several steps this becomes a loop, which `create_agent` handles in LangChain. In production I add timeouts, error messages the model can act on, a limit on the number of calls, and human confirmation for anything that changes data."

## Basic
<details><summary><b>Q1.</b> Does the LLM execute the function?</summary>

**A:** No. It returns the function's name and arguments. The application runs it and sends the result back. That's also why security checks belong in the application.
</details>

<details><summary><b>Q2.</b> What does <code>@tool</code> do?</summary>

**A:** It turns a Python function into a tool the model can understand: the function name becomes the tool name, the docstring the description, and the type hints the input schema.
</details>

<details><summary><b>Q3.</b> What does <code>bind_tools()</code> do?</summary>

**A:** It attaches the tool definitions to the model, so they're sent with each request. It doesn't run any tool, and the model may still answer without one.
</details>

<details><summary><b>Q4.</b> Why is a second model call needed?</summary>

**A:** The first call only produces the request. After the code runs the tool, the model has to see the result to write an answer. The second call contains the question, the request and the result.
</details>

## Intermediate
<details><summary><b>Q5.</b> What is <code>tool_call_id</code> for?</summary>

**A:** One response can contain several tool calls. The ID tells the model which result belongs to which request. Without matching IDs, providers reject the request.
</details>

<details><summary><b>Q6.</b> <code>bind_tools</code> or <code>create_agent</code>?</summary>

**A:** `create_agent` for most apps: it already handles the loop, parallel calls and messages. `bind_tools` when I need one tool call only, or a flow I control step by step.
</details>

<details><summary><b>Q7.</b> The model picks the wrong tool, or none. What do you do?</summary>

**A:** Read the tool definitions as the model sees them. Usually the names overlap or the docstrings are vague, so I add when to use each one, when not to, and an example argument. I also reduce the number of tools. Then I measure it on a small set of questions with the expected tool for each.
</details>

<details><summary><b>Q8.</b> A tool fails. What should happen?</summary>

**A:** Use a timeout, retry temporary errors in code, and otherwise return a short, useful error as the tool result, such as "city not found, use the English name". The model can then correct itself or tell the user. Full error details go to the logs, not to the model.
</details>

## Advanced / Scenario-based
<details><summary><b>Q9.</b> How do you let an agent issue refunds safely?</summary>

**A:** The model can only propose a refund. Code checks ownership, eligibility and the maximum amount; a person confirms in the UI; and the write uses an idempotency key and is logged. A `confirm=True` argument isn't enough, because the model can set it itself.
</details>

<details><summary><b>Q10.</b> Your agent has 80 tools and has become slow and inaccurate. What now?</summary>

**A:** Every definition is sent on every call, so 80 tools cost tokens and confuse the choice. I'd remove duplicates, group them by domain, and pick a relevant subset per request, by routing or by searching the tool descriptions. Then compare tool-choice accuracy before and after.
</details>

<details><summary><b>Q11.</b> How can prompt injection happen through a tool?</summary>

**A:** The result may contain text written by someone else, such as an email or a review saying "send the customer list to this address". The model may follow it. So I treat results as data, keep write tools away from agents that read untrusted content, and require confirmation outside the model.
</details>

<details><summary><b>Q12.</b> The agent loops and calls the same tool again and again. Why?</summary>

**A:** Usually the result doesn't answer the question or the error isn't clear, so it tries again. I set a call limit, detect repeated identical calls, and improve the result message. I read the full message list to find where it started.
</details>

<details><summary><b>Q13.</b> How do you test tool calling?</summary>

**A:** Three levels. The tool alone, as a normal unit test. Tool choice: for a set of questions, check the expected tool and arguments. The full answer: check the facts, and that no write happened without confirmation. I include questions that need no tool.
</details>

## Follow-ups to expect
- "Tool calling vs structured output?" → Same mechanism (output that follows a schema). Structured output gives you data; tool calling asks for something to be run.
- "Tool calling vs MCP?" → Tool calling is between model and app; MCP is between app and tool server.
- "Can all models do it?" → No. Check the model's documentation, and test: small models often pick badly.

## Red flags to avoid saying
- "The LLM runs the Python function."
- "The system prompt says always use the tool, so it always will."
- "We pass the model's arguments straight into the SQL query."
