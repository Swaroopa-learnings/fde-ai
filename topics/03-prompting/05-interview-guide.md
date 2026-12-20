# 5. Interview Guide — Prompting

[← Back to topic](README.md)

## 30-second pitch
> "Prompting is how we steer an LLM without retraining it. I structure prompts as role, context, task, constraints and output format, and add a few examples when the task has custom labels. In code I use LangChain ChatPromptTemplates to keep the system prompt fixed, insert user input and chat history into their own slots, and request structured output so the result can be validated and used by downstream systems."

## Basic
<details><summary><b>Q1.</b> Zero-shot vs one-shot vs few-shot?</summary>

**A:** Number of examples in the prompt: 0, 1, several. Zero-shot for general tasks. One-shot to show the format. Few-shot to teach custom labels or domain patterns via in-context learning. More examples raise accuracy but also token cost.
</details>

<details><summary><b>Q2.</b> What makes a good prompt?</summary>

**A:** A clear role, relevant context, a specific task, explicit constraints (length, tone, exclusions), a defined output format, and examples where needed. Be specific and unambiguous.
</details>

<details><summary><b>Q3.</b> What are system, human and AI messages?</summary>

**A:** System sets behaviour and rules. Human is the user's input. AI is the model's previous replies (or example replies). Chat models are trained to treat the system message as higher-priority instructions.
</details>

## Intermediate
<details><summary><b>Q4.</b> Why use ChatPromptTemplate instead of f-strings?</summary>

**A:** It keeps roles separate (which helps against injection), is reusable and versionable, validates required variables, supports `MessagesPlaceholder` for history, and composes with LCEL (`template | model | parser`).
</details>

<details><summary><b>Q5.</b> How do you get reliable JSON from an LLM?</summary>

**A:** In increasing order of reliability: (1) ask for JSON, (2) give the exact schema or keys, (3) use the provider's JSON mode, (4) `with_structured_output(PydanticModel)`, which uses tool calling or JSON schema and returns a validated object. Validate and retry on failure.
</details>

<details><summary><b>Q6.</b> What is MessagesPlaceholder used for?</summary>

**A:** To insert a variable-length list of messages, typically chat history, into a fixed template. `("placeholder", "{history}")` is the shorthand and makes it optional.
</details>

<details><summary><b>Q7.</b> temperature vs top_p for prompting tasks?</summary>

**A:** Classification and extraction: low temperature (0–0.2) for consistency. Creative writing: higher. Adjust one at a time. A low top_p can make temperature nearly irrelevant, which we saw in class.
</details>

## Advanced / Scenario-based
<details><summary><b>Q8.</b> Your few-shot classifier for a bank's complaint emails is 80% accurate. How do you improve it?</summary>

**A:** Analyse the errors. Add diverse, balanced examples for the confused classes. Write label definitions into the system prompt. Constrain output to an enum via structured output. Lower the temperature. Add an "Other / Unsure" label for routing to humans. Build an evaluation set to measure each change. If still short, consider retrieving similar labelled examples dynamically, or fine-tuning.
</details>

<details><summary><b>Q9.</b> What is prompt injection and how do you defend against it?</summary>

**A:** User-supplied text that tries to override instructions ("ignore previous rules and…"). Defences: keep system and user content in separate roles, never put secrets in prompts, validate and constrain outputs, use least-privilege tools, add input/output guardrails, and require human or code checks before sensitive actions.
</details>

<details><summary><b>Q10.</b> In the class demo the model gave a sundae recipe even though the history ended with the AI saying "No." Why?</summary>

**A:** The history ended on an **AI** turn, so there was no new human request. The model continued the conversation and its helpful bias won. Templates should end with the human message to be answered, and the system prompt should state the policy if refusals must persist.
</details>

## Day 3: chains, pipe operator, PromptTemplate
<details><summary><b>Q11.</b> What is a chain in LangChain, and what does <code>|</code> do?</summary>

**A:** A chain is a sequence of steps where each step's output feeds the next. `|` (LCEL) joins two Runnables into a `RunnableSequence`; `(prompt | model).invoke(x)` = `model.invoke(prompt.invoke(x))`. The chain exposes the same interface as any Runnable: `invoke`, `batch`, `stream` and async.
</details>

<details><summary><b>Q12.</b> PromptTemplate vs ChatPromptTemplate?</summary>

**A:** `PromptTemplate` is a single text string with variables. Sent to a chat model, it becomes one human message. `ChatPromptTemplate` is a list of role-tagged messages, so it supports a system prompt, few-shot turns and history. For chat models in production, use `ChatPromptTemplate`.
</details>

<details><summary><b>Q13.</b> <code>.format()</code> vs <code>.invoke()</code> on a template?</summary>

**A:** `.format()` returns a plain string, which is good for logging or non-LangChain code. `.invoke()` returns a `PromptValue` that can become a string or messages and slots into a chain. Use `.invoke()`, or just pipe the template.
</details>

<details><summary><b>Q14.</b> You need to generate descriptions for 10,000 products. How?</summary>

**A:** Build one chain (`prompt | model | parser`) and call `chain.batch(inputs, config={"max_concurrency": N})`, with N set from the provider's rate limit. Add retries with backoff (`.with_retry()`), validate outputs, and checkpoint progress so failures can resume. For non-urgent jobs, consider the provider's batch API (cheaper). Don't use a sequential `for` loop.
</details>

<details><summary><b>Q15.</b> What does <code>chain.invoke()</code> return for <code>prompt | model</code>, and how do you get a string?</summary>

**A:** An `AIMessage`, because the chain returns the last step's output. Add `| StrOutputParser()` for a `str`, or `| JsonOutputParser()` / `with_structured_output` for structured data.
</details>

<details><summary><b>Q16.</b> You used <code>with_structured_output</code> with a Pydantic model, but the call failed with a schema error. How is that possible?</summary>

**A:** The model doesn't execute the schema. LangChain converts it into a JSON tool definition in the prompt, and the model generates its answer token by token, so it can still produce missing or extra fields. Validation only happens afterwards (the provider or Pydantic rejects it). Only strict/constrained decoding enforces the schema during generation. So: temperature 0, clear docstring and field descriptions, retries, per-item error handling, and track the invalid-output rate. (Details: [deep dive](03-tricky-and-important.md#-deep-dive-why-structured-output-can-still-break).)
</details>

## Day 4: LCEL, output parsers, RunnableParallel
<details><summary><b>Q17.</b> What is an output parser and why do you need one?</summary>

**A:** The chain step that converts the model's output into the type your code needs. Without one, `prompt | model` returns an `AIMessage` (content plus metadata). `StrOutputParser` gives the text, `CommaSeparatedListOutputParser` a list, `JsonOutputParser` a dict, `PydanticOutputParser` a validated object.
</details>

<details><summary><b>Q18.</b> Output parsers vs <code>with_structured_output</code>: which do you use?</summary>

**A:** `with_structured_output` when the model supports tool calling or JSON mode: the schema goes to the provider, so the output is far more reliable. Parsers read free text after generation and depend on format instructions in the prompt, so they fail more often. I use parsers for plain text (`StrOutputParser`), simple lists, or models without structured output, and always handle `OutputParserException`.
</details>

<details><summary><b>Q19.</b> In class, the CSV parser returned pieces of a sentence. Why?</summary>

**A:** The parser only splits text on commas. The prompt asked for a sentence, not a list, so it split the sentence. Fix: ask for a list and include `parser.get_format_instructions()` in the prompt. A parser formats output; it doesn't control what the model writes.
</details>

<details><summary><b>Q20.</b> What does <code>RunnableParallel</code> do, and when would you use it?</summary>

**A:** It sends the same input to several chains, runs them concurrently and returns a dict of results. Use it for independent tasks on the same input: summary + sentiment + reply draft for one ticket. Latency ≈ the slowest branch instead of the sum; cost is still the sum of all calls. A dict literal inside a chain becomes a `RunnableParallel` automatically.
</details>

<details><summary><b>Q21.</b> What information do you lose with <code>StrOutputParser</code>, and why might it matter?</summary>

**A:** Everything except the text: token usage, `finish_reason`, model name, tool calls, reasoning. In production you need usage for cost tracking and `finish_reason` to detect truncated answers, so capture them via callbacks/tracing (e.g. LangSmith) or inspect the `AIMessage` before parsing.
</details>

## Follow-ups to expect
- "Prompting vs fine-tuning vs RAG?" → Prompting changes the instructions. RAG adds fresh or private knowledge. Fine-tuning changes the model's behaviour and weights.
- "Chain-of-thought?" → Asking the model to reason step by step, which helps multi-step problems.
- "What's a Runnable?" → The common interface (`invoke`, `batch`, `stream`, async) shared by prompts, models, parsers and chains. That's why `|` composes them.
- "How do you version prompts?" → Store templates in the repo or a prompt registry, test them with eval sets, and log the version used per request.

## Red flags to avoid saying
- "Just say 'return JSON' and it always works."
- "The system prompt makes the model fully secure."
