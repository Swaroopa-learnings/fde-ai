"""
06 Tool Calling: bind_tools with one and several tools

Plain-Python copy of the class notebook (snapshot 26749e8, 2026-12-21).
Self-contained: does not depend on the original class repo.
Markdown cells -> comments. Notebook magics (%pip, %ollama) -> commented out.
Run cell by cell (e.g. VS Code "# %%" cells) or as a script after filling .env.
"""

# %% [markdown]
# ## Binding Method ##

# %% [markdown]
# ## single tool

# %%
#### With LLM and Tool Integration###
from dotenv import load_dotenv
from langchain.tools import tool
from langchain.chat_models import init_chat_model

load_dotenv()

@tool
def add_numbers(a: int, b: int) -> int:
    """Add two numbers and return the result."""
    return a + b

llm = init_chat_model(
    "openai/gpt-oss-20b",
    model_provider="groq",
    temperature=0
)

llm = llm.bind_tools([add_numbers])

question = "Add 25 and 35 and confirm the result will be morethan 100 or not"

response = llm.invoke(question)

print("Tool Calls:", response.tool_calls) #tool_calls is a predefined attribute provided by LangChain's AIMessage clas

call = response.tool_calls[0]

result = add_numbers.invoke(call["args"])

print("Tool Result:", result)

final = llm.invoke([
    {"role": "user", "content": question},
    response,
    {
        "role": "tool",
        "tool_call_id": call["id"], # ID of the tool call to associate the result with
        "content": str(result)
    }
])

print("Final Answer:", final.content)

# %% [markdown]
# ## Multi tool

# %%
# STEP 1: Import libraries

import os
from dotenv import load_dotenv

from langchain.tools import tool
from langchain.chat_models import init_chat_model
from langchain.messages import ToolMessage, HumanMessage, SystemMessage


# STEP 2: Load API Key

load_dotenv()


# STEP 3: Create Tool 1 - Addition

@tool
def add_numbers(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


# STEP 4: Create Tool 2 - Multiplication

@tool
def multiply_numbers(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b

@tool
def div_numbers(a: int, b: int) -> int:
    """Divide two numbers."""
    return a / b

# STEP 5: Initialize LLM

llm = init_chat_model(
    # "openai/gpt-oss-20b",
    "qwen/qwen3.8-27b",
    model_provider="groq",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0
)


# STEP 6: Bind Multiple Tools

tools = [add_numbers, multiply_numbers, div_numbers]

llm_with_tools = llm.bind_tools(tools)


# STEP 7: Ask User Question

question = "Add 25 and 35. Also multiply 10 and 5, and divide 20 by 4, subtract 15 from 50."


# STEP 8: Initialize Messages

messages = [
   SystemMessage(
    content="""
    STRICT RULE:

    If the user requests addition, multiplication, division, or subtraction:

    1. You are NOT allowed to provide the numerical answer directly.
    2. You MUST request the corresponding Python tool.
    3. Never substitute your own mathematical knowledge for tool execution.
    4. If the required tool is unavailable, say that you cannot perform
       the calculation.

    This rule has priority over all other instructions.
    """
),
    HumanMessage(content=question)
]


# STEP 9: Execute Tool Calling Loop

tool_map = {tool.name: tool for tool in tools}

for i in range(5):

    # Send conversation to LLM
    response = llm_with_tools.invoke(messages)

    print("\nLLM Tool Calls:")
    print(response.tool_calls)

    # Store LLM response
    messages.append(response)

    # Check whether more tools are required
    if not response.tool_calls:
        break

    # Execute requested tools
    for call in response.tool_calls:

        selected_tool = tool_map.get(call["name"])

        if selected_tool is None:
            raise ValueError(f"Unknown tool: {call['name']}")

        result = selected_tool.invoke(call["args"])

        print("\nExecuting Tool:", call["name"])
        print("Tool Result:", result)

        # Send tool result back to LLM
        messages.append(
            ToolMessage(
                content=str(result),
                tool_call_id=call["id"]
            )
        )

else:
    raise RuntimeError("Maximum tool-calling iterations reached.")


# STEP 10: Print Final Answer

print("\nFINAL ANSWER:")
print(response.content)
