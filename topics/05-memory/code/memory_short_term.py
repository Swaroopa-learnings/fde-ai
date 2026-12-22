"""
Memory: no memory vs short-term memory (class notebook 1)

Plain-Python copy of the class notebook (snapshot 26749e8, 2026-12-21).
Self-contained: does not depend on the original class repo.
Markdown cells -> comments. Notebook magics (%pip, %ollama) -> commented out.
Run cell by cell (e.g. VS Code "# %%" cells) or as a script after filling .env.
"""

# %%
# pip install -U langchain langgraph langchain-groq    # run in a terminal

# %% [markdown]
# ## Below Example for without memory ##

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
from langchain.agents import create_agent

agent = create_agent(
    model=llm,
    tools=[],
    system_prompt="""
    You are an AI student mentor.

    Remember information shared by the student
    during the conversation.

    Never invent personal details.
    If information is not available, say you don't know.

    Explain concepts using practical examples.
    """,
   
)

# %%
response = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": """
                My name is Kiran.
                I have 5 years of experience.
                I know Python and AWS.
                Currently I am learning FDE.
                Explain concepts in simple English
                with practical examples.
                """
            }
        ]
    },
   
)

print(response["messages"][-1].content)

# %%
response = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "What is my name and experience?"
            }
        ]
    },
  
)

print(response["messages"][-1].content)

#create_agent() does not automatically remember your personal information from previous ChatGPT conversations.

# %% [markdown]
# ### With Memory short term##

# %%
from langchain.agents import create_agent
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.messages import HumanMessage

# Create conversation history
history = InMemoryChatMessageHistory()

# Create agent
agent = create_agent(
    model=llm,
    tools=[],
    system_prompt="""
    You are an AI student mentor.

    Remember information shared by the student.
    Never invent personal details.
    If information is not available, say you don't know.
    Explain concepts using practical examples.
    """
)

# First question
question = "My name is Veera. I know Python and AWS."

history.add_user_message(question)

response = agent.invoke({
    "messages": history.messages
})

history.add_messages(
    response["messages"][len(history.messages):]
)

print("AI:", response["messages"][-1].content)

# %%
from langchain.agents import create_agent
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.messages import HumanMessage

# Create conversation history
history = InMemoryChatMessageHistory()

# Create agent
agent = create_agent(
    model=llm,
    tools=[],
    system_prompt="""
    You are an AI student mentor.

    Remember information shared by the student.
    Never invent personal details.
    If information is not available, say you don't know.
    Explain concepts using practical examples.
    """
)

# First question
question = "My name is naresh. I know Python and AWS."

history.add_user_message(question)

response = agent.invoke({
    "messages": history.messages
})

history.add_messages(
    response["messages"][len(history.messages):]
)

print("AI:", response["messages"][-1].content)

# %%
question = "What is my name?"

history.add_user_message(question) # Add the user's question to the conversation history


response = agent.invoke({
    "messages": history.messages # Pass the conversation history to the agent
})

history.add_messages(
    response["messages"][len(history.messages):] # Add only the new messages from the agent to the conversation history
)

print("AI:", response["messages"][-1].content)

# %% [markdown]
# #### Langraph ###
