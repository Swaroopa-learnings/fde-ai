# Glossary

One line per term, alphabetical. Link to the topic where it's explained.

| Term | Meaning | Topic |
|---|---|---|
| Agent | LLM that calls tools in a loop until it can answer (`create_agent`) | [04](topics/04-mcp/01-concepts.md) |
| AIMessage | LangChain's standard model-response object (`.content`, `.text`, `.usage_metadata`) | [02](topics/02-langchain/01-concepts.md) |
| API key | Secret that authenticates calls to a provider; keep in `.env` | [01](topics/01-llm-calling/01-concepts.md) |
| bind_tools | Attaches tool definitions to a model so it can request them; runs nothing | [06](topics/06-tool-calling/01-concepts.md) |
| Chain | Steps joined so each output feeds the next; built with `\|` → `RunnableSequence` | [03](topics/03-prompting/01-concepts.md) |
| Chat history | Ordered list of messages in a conversation, re-sent so the model has context | [05](topics/05-memory/01-concepts.md) |
| ChatPromptTemplate | LangChain template of `(role, text)` messages with `{variables}` | [03](topics/03-prompting/01-concepts.md) |
| Checkpointer | LangGraph short-term memory: saves an agent's state per `thread_id` | [05](topics/05-memory/01-concepts.md) |
| Chunk | Small piece of a document that is searched and sent to the model | [07](topics/07-rag/01-concepts.md) |
| chunk_overlap | Text that may be repeated between neighbouring chunks | [07](topics/07-rag/01-concepts.md) |
| chunk_size | Maximum chunk size; characters by default, not tokens | [07](topics/07-rag/01-concepts.md) |
| Closed-weight model | Weights not public; only via vendor API (Gemini, GPT) | [01](topics/01-llm-calling/01-concepts.md) |
| Constraint-based prompting | Adding explicit rules/limits on the answer | [03](topics/03-prompting/01-concepts.md) |
| Context window | Max tokens (input + output) a model can handle per call | [01](topics/01-llm-calling/01-concepts.md) |
| Contextual prompting | Giving situation-specific facts in the prompt | [03](topics/03-prompting/01-concepts.md) |
| Document (LangChain) | What every loader returns: `page_content` + `metadata` | [07](topics/07-rag/01-concepts.md) |
| Document loader | Reads a file or source into `Document` objects (`PyPDFLoader`, `CSVLoader`…) | [07](topics/07-rag/01-concepts.md) |
| Embedding | List of numbers that represents the meaning of a text | [07](topics/07-rag/01-concepts.md) |
| Fallbacks | `.with_fallbacks([...])`: try the next model when one raises | [02](topics/02-langchain/01-concepts.md) |
| FastMCP | MCP Python SDK helper for building servers with decorators | [04](topics/04-mcp/01-concepts.md) |
| Few-shot | Prompt with several input→output examples | [03](topics/03-prompting/01-concepts.md) |
| Groq | Cloud provider serving open-weight models with very low latency; OpenAI-compatible API | [01](topics/01-llm-calling/01-concepts.md) |
| Grounding | Making the answer depend on given text, not on the model's own knowledge | [07](topics/07-rag/01-concepts.md) |
| Hugging Face | Model hub + `transformers` library to run models locally or hosted | [01](topics/01-llm-calling/01-concepts.md) |
| Human-in-the-loop | A person approves an action before the agent runs it | [06](topics/06-tool-calling/02-code.md) |
| Idempotent | Doing it twice has the same effect as once; important for retried actions | [06](topics/06-tool-calling/01-concepts.md) |
| init_chat_model | LangChain factory: one function to create a chat model for any provider | [02](topics/02-langchain/01-concepts.md) |
| LangChain | Open-source framework for building LLM apps with a standard interface | [02](topics/02-langchain/01-concepts.md) |
| LCEL | LangChain Expression Language: `prompt \| model \| parser` | [02](topics/02-langchain/01-concepts.md) |
| Long-term memory | Facts kept beyond one conversation, keyed by user | [05](topics/05-memory/01-concepts.md) |
| max_tokens / num_predict | Cap on output tokens | [01](topics/01-llm-calling/01-concepts.md) |
| MCP | Model Context Protocol: standard protocol for LLM apps to discover and call tools in servers | [04](topics/04-mcp/01-concepts.md) |
| MCP client | Connects an app to an MCP server; lists and calls its tools (`MultiServerMCPClient`) | [04](topics/04-mcp/01-concepts.md) |
| MCP server | Process exposing tools/resources/prompts over MCP (e.g. FastMCP with `@mcp.tool()`) | [04](topics/04-mcp/01-concepts.md) |
| Memory poisoning | False or malicious text saved to memory and trusted later | [05](topics/05-memory/03-tricky-and-important.md) |
| MessagesPlaceholder | Template slot for a list of messages (chat history) | [03](topics/03-prompting/01-concepts.md) |
| Ollama | Tool to download and run LLMs locally/offline | [01](topics/01-llm-calling/01-concepts.md) |
| One-shot | Prompt with exactly one example | [03](topics/03-prompting/01-concepts.md) |
| Open-weight model | Weights public & downloadable (Gemma, Qwen, gpt-oss) | [01](topics/01-llm-calling/01-concepts.md) |
| OpenAI-compatible API | Provider accepting OpenAI's request format; swap via `base_url` | [01](topics/01-llm-calling/01-concepts.md) |
| Output parser | Last chain step that turns the model's output into a `str`, list, dict or object | [03](topics/03-prompting/01-concepts.md) |
| OutputParserException | Raised when model text doesn't match what the parser expects (bad JSON, wrong format) | [03](topics/03-prompting/01-concepts.md) |
| Prompt injection | User input that tries to override the prompt's instructions | [03](topics/03-prompting/03-tricky-and-important.md) |
| PromptTemplate | Plain-text template with `{variables}`; `.format()` → str, `.invoke()` → PromptValue | [03](topics/03-prompting/01-concepts.md) |
| RAG | Retrieval-Augmented Generation: find relevant text, then let the LLM answer from it | [07](topics/07-rag/01-concepts.md) |
| RecursiveCharacterTextSplitter | Default splitter: tries paragraphs, lines, words, then characters | [07](topics/07-rag/01-concepts.md) |
| Retriever | Component that returns the best chunks for a question | [07](topics/07-rag/01-concepts.md) |
| Role-based prompting | Assigning a persona ("You are an AWS architect") | [03](topics/03-prompting/01-concepts.md) |
| Runnable | LangChain's universal interface: `invoke`, `batch`, `stream` | [02](topics/02-langchain/01-concepts.md) |
| RunnableParallel | Runs several chains on the same input concurrently; returns a dict of results | [03](topics/03-prompting/01-concepts.md) |
| SDK | Provider library wrapping HTTP, auth, retries, parsing | [01](topics/01-llm-calling/01-concepts.md) |
| session_id / thread_id | Key that says which conversation a message belongs to | [05](topics/05-memory/01-concepts.md) |
| Short-term memory | Memory of the current conversation | [05](topics/05-memory/01-concepts.md) |
| Stateless | Keeps nothing between requests; true of every LLM API call | [05](topics/05-memory/01-concepts.md) |
| Store (LangGraph) | Long-term memory: items such as user facts, readable from any thread | [05](topics/05-memory/01-concepts.md) |
| StrOutputParser | Chain step that turns an `AIMessage` into a plain `str` | [03](topics/03-prompting/01-concepts.md) |
| Structured prompting | Forcing an output format (JSON/table/CSV), ideally with a schema | [03](topics/03-prompting/01-concepts.md) |
| SummarizationMiddleware | LangChain agent add-on that replaces old messages with a summary | [05](topics/05-memory/01-concepts.md) |
| System message | Top-level instruction defining model behaviour | [03](topics/03-prompting/01-concepts.md) |
| Temperature | Randomness of token sampling (low = focused, high = creative) | [01](topics/01-llm-calling/01-concepts.md) |
| Token | Sub-word unit; unit of cost and limits | [01](topics/01-llm-calling/01-concepts.md) |
| Tool calling | The model returns a function name and arguments instead of an answer | [06](topics/06-tool-calling/01-concepts.md) |
| Tool | Function an LLM can request; your code runs it | [06](topics/06-tool-calling/01-concepts.md) |
| Tool allow-list | Explicit set of tools an agent may use; client-side, not a security boundary | [04](topics/04-mcp/01-concepts.md) |
| tool_call_id | Links a tool result to the request it answers | [06](topics/06-tool-calling/01-concepts.md) |
| ToolMessage | Message that carries a tool's result back to the model | [06](topics/06-tool-calling/01-concepts.md) |
| top_k | Sample only from the K most likely next tokens | [01](topics/01-llm-calling/01-concepts.md) |
| top_p | Sample from the smallest token set whose probability sums to P | [01](topics/01-llm-calling/01-concepts.md) |
| Transport (MCP) | How client and server talk: `stdio` (local subprocess) or streamable HTTP (URL) | [04](topics/04-mcp/01-concepts.md) |
| Vector store | Database that finds texts closest in meaning to a question | [07](topics/07-rag/01-concepts.md) |
| Zero-shot | Prompt with no examples | [03](topics/03-prompting/01-concepts.md) |
