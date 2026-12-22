"""
Memory: long-term memory in SQLite (class notebook 2)

Plain-Python copy of the class notebook (snapshot 26749e8, 2026-12-21).
Self-contained: does not depend on the original class repo.
Markdown cells -> comments. Notebook magics (%pip, %ollama) -> commented out.
Run cell by cell (e.g. VS Code "# %%" cells) or as a script after filling .env.
"""

# %%
# pip install -U langchain langchain-groq langchain-community    # run in a terminal

# %%
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
load_dotenv()

llm = init_chat_model(
    "openai/gpt-oss-20b",
    model_provider="groq",
    temperature=0
)

# %%
from langchain_community.chat_message_histories import SQLChatMessageHistory
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage


history = SQLChatMessageHistory(
    session_id="student-101",
    connection="sqlite:///student_memory.db"
)
#"Create or retrieve conversation history associated with student-101."

# %%
question = """
My name is sai, kiran.
I have 5 years of experience.
I know Python and AWS.
Currently, I am learning Generative AI.
My career goal is to become a Forward Deployed Engineer.
"""

messages = [
    SystemMessage(content="You are an AI Student Mentor."),
    *history.messages,
    HumanMessage(content=question)
]

response = llm.invoke(messages)

history.add_messages([
    HumanMessage(content=question),
    AIMessage(content=response.content)
])
#Save conversation into SQLite

print("AI:", response.content)

# %%
question = "What is my name?"

messages = [
    SystemMessage(content="You are an AI Student Mentor."),
    *history.messages,
    HumanMessage(content=question)
]

response = llm.invoke(messages)

history.add_messages([
    HumanMessage(content=question),
    AIMessage(content=response.content)
])

print("AI:", response.content)
