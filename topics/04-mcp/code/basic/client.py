"""
MCP basic example — LangChain agent client for the math tools server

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

async def main(): #async means this function will run asynchronously and can use await for async operations aviod blocking the event loop
    #llm initialization
    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0
    )

    client = MultiServerMCPClient({
        "services": {
            "transport": "http",
            "url": "http://127.0.0.1:8000/mcp"
        }
    })

    all_tools = await client.get_tools()

    allowed = {
        "add_numbers",
        "subtract_numbers",
        "multiply_numbers"
    }

    tools = [t for t in all_tools if t.name in allowed]

    agent = create_agent(
        llm, tools,
        system_prompt="You are a Math AI Assistant. Use tools for calculations."
    )

    question = "Multiply 25 and 10, then add 50 and explain in easy language."

    response = await agent.ainvoke({
        "messages": [{"role": "user", "content": question}]
    })

    print(response["messages"][-1].content)

asyncio.run(main())  # notebook used top-level `await main()`, which only works in Jupyter # Run the main async function to start the client and interact with the MCP server await give user queries and get responses asynchronously
