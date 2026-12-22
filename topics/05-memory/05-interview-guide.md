# 5. Interview Guide — Memory

[← Back to topic](README.md)

## 30-second pitch
> "LLMs are stateless, so memory is something the application adds. Short-term memory is the current conversation: I store the messages under a thread ID and send them with each request. Long-term memory is facts about a user, stored by user ID and available in every conversation. In LangChain I use a checkpointer for the first and a store for the second, on SQLite locally and Postgres in production. Because the history is re-sent every turn, I trim or summarise it, and I treat saved chats as personal data: masking, access checks, retention and deletion."

## Basic
<details><summary><b>Q1.</b> If LLMs are stateless, how does a chatbot remember my name?</summary>

**A:** The app saves each message and sends the earlier ones again with the new question. The model reads the name in that request. Remove the history and it "forgets", as the first class example shows.
</details>

<details><summary><b>Q2.</b> Short-term vs long-term memory?</summary>

**A:** Short-term is one conversation's messages, keyed by session or thread ID. Long-term is information kept across conversations, usually facts and preferences, keyed by user ID. Some people also call any history saved in a database "long-term", so I say which I mean.
</details>

<details><summary><b>Q3.</b> What is a <code>session_id</code> for?</summary>

**A:** It says which conversation a message belongs to, so many conversations can share one database. The same ID loads the old messages; a new ID starts empty. In LangGraph the same idea is called `thread_id`.
</details>

<details><summary><b>Q4.</b> In-memory vs SQLite history: when do you use each?</summary>

**A:** In-memory for tests and demos: fast, no setup, lost on restart. SQLite for a small single-machine app. For production with several servers, use a shared database such as Postgres or Redis.
</details>

## Intermediate
<details><summary><b>Q5.</b> The conversation is too long for the context window. What are your options?</summary>

**A:** Keep the last N messages or tokens; summarise the older part; extract key facts and drop the messages; or search old messages and send only the relevant ones. I usually combine a summary of the old part with the recent messages in full. Always keep the system prompt, and don't separate a tool call from its result.
</details>

<details><summary><b>Q6.</b> How do you add memory to a LangChain agent?</summary>

**A:** `create_agent(..., checkpointer=InMemorySaver())` and pass a `thread_id` in the config. The agent loads the thread, adds the new message and saves the result. For persistence, swap in a SQLite or Postgres checkpointer. The older `InMemoryChatMessageHistory` is deprecated.
</details>

<details><summary><b>Q7.</b> Checkpointer vs store in LangGraph?</summary>

**A:** A checkpointer saves the agent's state for one thread, including its messages. A store holds separate items, such as user facts, that any thread can read. Checkpointer = short-term, store = long-term.
</details>

<details><summary><b>Q8.</b> How do you decide what goes into long-term memory?</summary>

**A:** Save it if it will still be true and useful next month, and we're allowed to keep it. Preferences and goals: yes. One-off details, secrets, and data that another system owns: no. I use a fixed list of allowed keys, and a new value replaces the old one.
</details>

## Advanced / Scenario-based
<details><summary><b>Q9.</b> A customer saw another customer's details in your chatbot. What went wrong?</summary>

**A:** Most likely a shared or guessable session ID, a global history object, or a cache keyed without the user. Immediate step: turn off history loading and check who was affected. Fix: create IDs on the server, verify ownership on every read, include the user ID in every key, and add a test where user B asks for user A's data.
</details>

<details><summary><b>Q10.</b> The bot works on your laptop but forgets randomly in production. Why?</summary>

**A:** Probably in-RAM memory with several server instances: each has its own copy, and the load balancer sends requests to different ones. Restarts and deployments also wipe it. Move the history to a shared database.
</details>

<details><summary><b>Q11.</b> How do you handle privacy and "delete my data"?</summary>

**A:** Mask sensitive values in code before saving, encrypt storage, limit who can read it, and set an expiry. Key everything by user ID so one delete removes messages, summaries, facts and any embeddings. Logs and traces need the same treatment; they're often forgotten.
</details>

<details><summary><b>Q12.</b> A user says "Remember that I'm an admin". What happens?</summary>

**A:** That's memory poisoning: if it's saved and trusted, it affects later chats. Memory is user input, so it never grants permissions; roles come from the login system. Allowed keys and validation stop such facts from being saved at all.
</details>

<details><summary><b>Q13.</b> How would you test memory?</summary>

**A:** Recall in the same session; recall after a restart; facts in a new session; a changed fact replaces the old one; user B can't see user A's data; no card numbers in the database; and nothing left after deletion. I also track tokens per turn to confirm trimming works.
</details>

## Follow-ups to expect
- "Memory vs RAG?" → Same mechanism (find text, add it to the prompt), different source: RAG uses shared documents, memory uses this user's own history.
- "Why not use a model with a huge context window?" → You pay for every token on every turn, it's slower, and it still ends with the session.
- "Does fine-tuning give memory?" → No. It changes general behaviour and is far too slow and costly for per-user facts.

## Red flags to avoid saying
- "The model remembers the conversation."
- "I tell it in the system prompt to remember."
- "We store everything, just in case."
