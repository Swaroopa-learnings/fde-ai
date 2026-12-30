"""
06 Tool Calling: the same with create_agent

Plain-Python copy of the class notebook (snapshot 26749e8, 2026-12-21).
Self-contained: does not depend on the original class repo.
Markdown cells -> comments. Notebook magics (%pip, %ollama) -> commented out.
Run cell by cell (e.g. VS Code "# %%" cells) or as a script after filling .env.
"""

# %% [markdown]
# # AI Agent Method #

# %% [markdown]
# ## Singel Tool Example

# %%
from dotenv import load_dotenv
from langchain.tools import tool
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent

load_dotenv()

# STEP 1: Create a Tool
@tool
def add_numbers(a: int, b: int) -> int: #Function is expected to return an integer.
    """Add two numbers and return the result."""
    return a + b


# STEP 2: Initialize LLM
llm = init_chat_model(
    "openai/gpt-oss-20b",
    model_provider="groq",
    temperature=0
)


# STEP 3: list tools 
tools = [add_numbers]



# STEP 4: Ask a Question
question = "Add 25 and 35, and explain in general english"

## creation agent ##
agent = create_agent(
    llm,
    tools,
    system_prompt="You are a helpful assistant use only the provided tools to give answer"
)

response = agent.invoke({
    "messages": [
        {"role": "user", "content": question}
    ]
})

print(response["messages"][-1].content)

# %% [markdown]
# ## Weather calling example ##

# %%
### with LangChain tools and weather API integration with LLM invoke ###
import requests
from dotenv import load_dotenv
from langchain.tools import tool
from langchain.messages import ToolMessage
from langchain.chat_models import init_chat_model

load_dotenv()

@tool
def get_weather(city: str) -> dict:
    """Get current temperature, feels-like temperature and weather conditions."""

    url = f"https://wttr.in/{city}?format=j1"

    response = requests.get(url, timeout=15)
    response.raise_for_status()

    data = response.json()
    current = data["current_condition"][0]

    return {
        "city": city,
        "temperature": current["temp_C"],
        "feels_like": current["FeelsLikeC"],
        "weather": current["weatherDesc"][0]["value"]
    }
    
    ## Initialize LLM
llm = init_chat_model(
    "qwen/qwen3.8-27b", #open weight model
    model_provider="groq",
    temperature=0
)
## tool calling 
tools = [get_weather]

## user query
question = "what is my current location"
### Creation agent 
agent = create_agent(
    llm,
    tools,
    system_prompt="""
    You are a Weather Assistant.
    Always use the weather tool to get current weather information.
    Explain the weather conditions in simple language.
    """
)

response = agent.invoke({
    "messages": [
        {"role": "user", "content": question}
    ]
})
print(response["messages"][-1].content)
