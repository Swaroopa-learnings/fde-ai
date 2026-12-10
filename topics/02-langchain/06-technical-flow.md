# 6. Technical Flow — LangChain

[← Back to topic](README.md)

## Big picture
```mermaid
flowchart LR
    App[Your code] -->|init_chat_model<br/>model, provider| F{Factory}
    F -->|groq| G[ChatGroq<br/>langchain-groq]
    F -->|openai| O[ChatOpenAI<br/>langchain-openai]
    F -->|google-genai| Gm[ChatGoogleGenerativeAI<br/>langchain-google-genai]
    G --> GA[(Groq API)]
    O --> OA[(OpenAI API)]
    Gm --> GmA[(Gemini API)]
    GA --> AIM[AIMessage<br/>content · text · usage_metadata]
    OA --> AIM
    GmA --> AIM
    AIM --> App
```

## Step-by-step flow (`model.invoke("...")`)
| Step | Component | What happens (technical) | Input → Output |
|---|---|---|---|
| 1 | `load_dotenv()` | Env vars available (`GROQ_API_KEY`…) | `.env` → `os.environ` |
| 2 | `init_chat_model` | Resolves `model_provider` → imports the integration class → instantiates it with model + params; reads the key from env | strings → `BaseChatModel` |
| 3 | `.invoke(input)` | Converts input to messages: `str` → `[HumanMessage]`; PromptValue → its messages | str → `list[BaseMessage]` |
| 4 | Integration class | Translates LangChain messages and params to the provider's request format | messages → provider JSON |
| 5 | Provider SDK / HTTP | Sends the request (with the class's retries/timeout) | JSON → HTTPS |
| 6 | Provider | Auth → inference → response | → provider JSON |
| 7 | Integration class | Normalises into an `AIMessage` (+ `usage_metadata`, `response_metadata`) | JSON → `AIMessage` |
| 8 | Callbacks/tracing | Start/end events emitted (LangSmith if enabled) | → traces |
| 9 | App | Reads `.text` / `.content` | `AIMessage` → string |

## Fallback sequence
```mermaid
sequenceDiagram
    participant App
    participant FB as RunnableWithFallbacks
    participant P as Gemini (primary)
    participant S as GPT (secondary)
    participant T as Groq/Qwen (tertiary)
    App->>FB: invoke("What is Python?")
    FB->>P: invoke
    alt primary OK
        P-->>FB: AIMessage (content = list of blocks)
    else primary raises (429 / 5xx / auth)
        P--xFB: Exception
        FB->>S: invoke (same input)
        alt secondary OK
            S-->>FB: AIMessage (content = str)
        else secondary raises
            S--xFB: Exception
            FB->>T: invoke
            T-->>FB: AIMessage or Exception (re-raised to App)
        end
    end
    FB-->>App: AIMessage
```

## Failure paths & handling
| Failure point | What happens | Handling |
|---|---|---|
| Integration package missing | `ImportError` at `init_chat_model` | `pip install langchain-<provider>`; pin in requirements |
| Key missing | Auth error on first `invoke` | Validate env at startup |
| Primary rate-limited | Exception → fallback | Low `max_retries` on primary; alert on fallback rate |
| All models fail | Last exception raised | `try/except` → friendly message + alert |
| Response shape differs | `TypeError` in parsing | Use `.text` / structured output |

## Where it fits in a production stack
```
UI / API  →  Prompt template  →  LangChain model (with fallbacks)  →  Output parser  →  App logic
                     ↑                       ↓
               memory / RAG          tracing (LangSmith), cost (usage_metadata)
```
- Next layers this course will likely build on: **prompt templates → output parsers → memory → RAG → agents (LangGraph)**.
