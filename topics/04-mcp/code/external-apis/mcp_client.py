"""
MCP example 2 — agent client for the external-APIs server

Plain-Python copy of the class notebook (snapshot 2026-12-19, commit 4775ac8).
Self-contained: does not depend on the original class repo.
Markdown cells -> comments. Notebook magics (%pip, %ollama) -> commented out.
Run cell by cell (e.g. VS Code "# %%" cells) or as a script after filling .env.
"""

# %%
import os
import asyncio

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()


async def main():

    # 1. Initialize LLM
    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0
    )

    # 2. Connect to MCP Server
    client = MultiServerMCPClient({
        "enterprise_services": {
            "transport": "http",
            "url": "http://127.0.0.1:8000/mcp"
        }
    })

    # 3. Get MCP Tools
    all_tools = await client.get_tools()

    # 4. Select Travel Tools
    allowed = {
        "get_weather",
        "get_live_train_status",
        "get_train_schedule",
        "convert_currency",
        "get_github_repository"
    }

    tools = [tool for tool in all_tools if tool.name in allowed]

    print("Available Tools:")
    for tool in tools:
        print(tool.name)

    # 5. Create Agent
    agent = create_agent(
        llm,
        tools,
        system_prompt="You are a Travel AI Assistant. Use tools to get real information."
    )

    # 6. Direct Question
    question = "can you give github repo info CloudTechDevOps/FDE-Python-practice?"

    # 7. Invoke Agent
    response = await agent.ainvoke({
        "messages": [{"role": "user", "content": question}]
    })

    print("\nQUESTION:", question)
    print("\nAI RESPONSE:")
    print(response["messages"][-1].content)


asyncio.run(main())  # notebook used top-level `await main()`, which only works in Jupyter
