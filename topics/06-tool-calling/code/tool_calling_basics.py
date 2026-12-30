"""
06 Tool Calling: basics (plain functions, @tool, real APIs, first agent)

Plain-Python copy of the class notebook (snapshot 26749e8, 2026-12-21).
Self-contained: does not depend on the original class repo.
Markdown cells -> comments. Notebook magics (%pip, %ollama) -> commented out.
Run cell by cell (e.g. VS Code "# %%" cells) or as a script after filling .env.
"""

# %% [markdown]
# ## Tool calling ####
# ### Langchain tool is fucntion that can AI moel call external access 
#
# #### Quck weather
# #### google maps
# #### Query DB 
# #### Gmail
# #### organization level endpints

# %%
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
load_dotenv() #load environment variables from .env file
model = init_chat_model (
    "openai/gpt-oss-20b",
    model_provider="groq"
)
response = model.invoke("what is aws in two lines?")
print(response.content) #print the content of the response

# %%
from langchain.tools import tool
@tool
def add_numbers(a: int, b: int) -> int:
    """Add two numbers and return the result."""
    return a + b
#invoking without LLM 
result = add_numbers.invoke({
    "a": 25,
    "b": 35
})
print(result)

# %% [markdown]
# ## Weather tool calling

# %%
### Weather calling without langchain tool without LLM###
import requests
def get_weather(city: str) -> dict:
    """Get current temperature, feels-like temperature and weather conditions."""

    url = f"https://wttr.in/{city}?format=j1"

    response = requests.get(url, timeout=15)

    data = response.json()

    current = data["current_condition"][0]

    return {
        "city": city,
        "temperature": current["temp_C"],
        "feels_like": current["FeelsLikeC"],
        "weather": current["weatherDesc"][0]["value"]
    }


# Execute normal Python function
result = get_weather("Hyderabad")

print(result)

# %% [markdown]
# ## Example calling public RailRadar API's ##

# %% [markdown]
# ### Live Train Status ###

# %%
import requests
import os
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.railradar.in/v1"

headers = {
    "Authorization": f"Bearer {os.getenv('RAILRADAR_API_KEY')}"
}

url = f"{BASE_URL}/trains/17411/live"

response = requests.get(url, headers=headers, timeout=20)

print(response.status_code)
print(response.json())

# %% [markdown]
# ## PNR Status ##

# %%
import requests
import os
from dotenv import load_dotenv

load_dotenv()

pnr = "0000000000"   # real PNR removed: it identifies a passenger

url = f"https://api.railradar.in/v1/pnr/{pnr}"

headers = {
    "Authorization": f"Bearer {os.getenv('RAILRADAR_API_KEY')}"
}

response = requests.get(url, headers=headers, timeout=20)

print("Status Code:", response.status_code)
print("Response:", response.json())

# %% [markdown]
# ## Train Schedule ##

# %%
import requests
import os
from dotenv import load_dotenv
from langchain.tools import tool

load_dotenv(override=True)

@tool
def get_train_schedule(train_number: str) -> dict:
    """Get the complete timetable of an Indian railway train."""

    url = f"https://api.railradar.in/v1/trains/{train_number}"

    headers = {
        "Authorization": f"Bearer {os.getenv('RAILRADAR_API_KEY')}"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as e:
        return {"error": str(e)}


# Execute the tool
result = get_train_schedule.invoke({
    "train_number": "12738"
})

print(result)

# %%
import requests
import os
from dotenv import load_dotenv
from langchain.tools import tool

load_dotenv(override=True)

@tool
def search_trains(source: str, destination: str) -> dict:
    """Find trains between two railway stations."""

    url = f"https://api.railradar.in/v1/trains/between/{source}/{destination}"

    headers = {
        "Authorization": f"Bearer {os.getenv('RAILRADAR_API_KEY')}"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as e:
        return {"error": str(e)}


# Execute the tool
source = "Hyderabad"
destination = "kakinada"

result = search_trains.invoke({
    "source": source,
    "destination": destination
})

print("Source:", source)
print("Destination:", destination)
print("Train Details:", result)

# %% [markdown]
# ### Multiple Tool Invoking ###

# %% [markdown]
# ## LangChain Agent example Create Agent method without bind tool ##

# %%

# STEP 1: Import libraries

from langchain.tools import tool
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent


# STEP 2: Create Python Tools

@tool
def add_numbers(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


@tool
def multiply_numbers(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b


# STEP 3: Initialize LLM

llm = init_chat_model(
    "openai/gpt-oss-20b",
    model_provider="groq",
    temperature=0
)


# STEP 4: Create Agent
agent = create_agent(
    llm,
    [add_numbers, multiply_numbers],
    system_prompt="You are a Math Assistant. Always use tools for calculations."
)


# STEP 5: Ask Question

response = agent.invoke({
    "messages": [
        {"role": "user", "content": "Add 25 and 35, then multiply 10 and 5."}
    ]
})


# STEP 6: Print Final Answer

print(response["messages"][-1].content)

# %% [markdown]
# #### MCP ###

# %% [markdown]
# - Without MCP, you need to integrate them separately into each AI application.
# - With MCP, you expose them through an MCP server, and compatible clients can discover and use them through the MCP protocol.
