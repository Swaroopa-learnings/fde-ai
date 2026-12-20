# 2. Code — MCP

[← Back to topic](README.md)

**Code (self-contained, in this repo):** [`code/`](code/) · [`code/requirements.txt`](code/requirements.txt)

| Example | Server | Client (`.py` · notebook) | Tools |
|---|---|---|---|
| Basic | [`basic/mcp_server.py`](code/basic/mcp_server.py) | [`client.py`](code/basic/client.py) · [`.ipynb`](code/basic/client.ipynb) | 10 small tools: math, text, date |
| External APIs | [`external-apis/mcp_server.py`](code/external-apis/mcp_server.py) | [`mcp_client.py`](code/external-apis/mcp_client.py) · [`.ipynb`](code/external-apis/mcp_client.ipynb) | Weather, trains, currency, GitHub, news |
| SQL + MongoDB | [`sql-mongodb/app.py`](code/sql-mongodb/app.py) | [`db_client.py`](code/sql-mongodb/db_client.py) · [`.ipynb`](code/sql-mongodb/db.ipynb) | Insert/list employees in SQLite and MongoDB |
| Comparison | — | [`mcp-vs-langchain-tools.ipynb`](code/mcp-vs-langchain-tools.ipynb) | "Without vs with MCP" table (in [Concepts](01-concepts.md)) |

<sub>Original: [GEN-AI › MCP](https://github.com/CloudTechDevOps/GEN-AI/tree/main/MCP) @ `4775ac8`, reference only (may become private). The `.py` clients are the notebooks with `await main()` replaced by `asyncio.run(main())` so they run as scripts.</sub>

## How to run any example
Every server listens on the same address (`127.0.0.1:8000`), so run **one server at a time**.
```bash
pip install -r topics/04-mcp/code/requirements.txt
```
Terminal 1, start the server and leave it running:
```bash
cd topics/04-mcp/code/basic && python mcp_server.py
```
Terminal 2, run the client:
```bash
cd topics/04-mcp/code/basic && python client.py
```
If the client fails with `httpx.ConnectError: All connection attempts failed`, the server isn't running. That's exactly what happened in the class notebook for the basic example.

---
## 1. Basic server: 10 tools with FastMCP
```python
from mcp.server.fastmcp import FastMCP
mcp = FastMCP("My 10 Tools Server")          # server name shown to clients

@mcp.tool()
def add_numbers(a: int, b: int) -> int:
    """Add two numbers."""                    # ← the model reads this as the tool description
    return a + b

@mcp.tool()
def divide_numbers(a: float, b: float) -> float:
    """Divide two numbers."""
    if b == 0:
        return "Cannot divide by zero"        # ⚠️ returns a str although the type hint says float
    return a / b
# ... subtract, multiply, greeting, date, word count, uppercase, reverse, celsius_to_fahrenheit

if __name__ == "__main__":
    mcp.run(transport="streamable-http")      # serves http://127.0.0.1:8000/mcp
```
**Key idea:** a normal Python function + `@mcp.tool()` = a tool any MCP client can discover. The name, docstring and type hints become the tool schema.

## 2. Basic client: LangChain agent using MCP tools
```python
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

async def main():
    llm = ChatGroq(model="openai/gpt-oss-20b", api_key=os.getenv("GROQ_API_KEY"), temperature=0)

    client = MultiServerMCPClient({
        "services": {"transport": "http", "url": "http://127.0.0.1:8000/mcp"},   # name → connection
    })
    all_tools = await client.get_tools()            # discover tools → LangChain tools

    allowed = {"add_numbers", "subtract_numbers", "multiply_numbers"}
    tools = [t for t in all_tools if t.name in allowed]   # allow-list: the agent sees only these

    agent = create_agent(llm, tools, system_prompt="You are a Math AI Assistant. Use tools for calculations.")
    response = await agent.ainvoke({"messages": [{"role": "user",
        "content": "Multiply 25 and 10, then add 50 and explain in easy language."}]})
    print(response["messages"][-1].content)         # last message = final answer

asyncio.run(main())     # notebook: `await main()`
```
**Expected flow:** `multiply_numbers(25, 10)` → 250 → `add_numbers(250, 50)` → 300 → explanation.
**Observed in class:** `httpx.ConnectError: All connection attempts failed`, because the server wasn't running when the client ran.

## 3. External-APIs server: real services behind MCP tools
```python
@mcp.tool()
def get_weather(city: str):
    """Get current weather information for any supported city."""
    with httpx.Client() as client:
        geo = client.get("https://geocoding-api.open-meteo.com/v1/search",
                         params={"name": city, "count": 1}, timeout=20)
        geo.raise_for_status()
        locations = geo.json().get("results", [])
        if not locations:
            return {"error": "City not found"}         # error as data: the model can explain it
        ...                                             # second call: forecast by lat/long
    return {"city": ..., "temperature": ..., "humidity": ..., "wind_speed": ...}
```
| Tool | API | Key needed (`.env`) |
|---|---|---|
| `get_weather` | Open-Meteo | No |
| `convert_currency` | Frankfurter | No |
| `get_github_repository`, `get_latest_github_release` | GitHub REST | No (rate-limited without a token) |
| `get_live_train_status`, `get_train_schedule` | RailRadar | `RAILRADAR_API_KEY` + URL templates |
| `search_news` | NewsAPI | `NEWS_API_KEY` |

Patterns worth copying: `timeout=` on every request, `raise_for_status()`, keys from env, a missing key returns `{"error": ...}` instead of crashing, and only the useful fields are returned (not the whole API response).

## 4. External-APIs client
Same client as the basic example; only the allow-list, system prompt and question change:
```python
allowed = {"get_weather", "get_live_train_status", "get_train_schedule", "convert_currency", "get_github_repository"}
agent = create_agent(llm, tools, system_prompt="You are a Travel AI Assistant. Use tools to get real information.")
question = "can you give github repo info CloudTechDevOps/FDE-Python-practice?"
```
**Observed:** the agent called `get_github_repository(owner="CloudTechDevOps", repo="FDE-Python-practice")` and answered with a table: 18 stars, 88 forks, language Jupyter Notebook.
Note the server has 7 tools but the agent saw 5: `search_news` and `get_latest_github_release` were not in the allow-list.

## 5. SQL + MongoDB server: tools that write data
```python
SQLITE_DB = "company.db"                          # relative path: created in the folder you start the server from
mongo_client = MongoClient(os.getenv("MONGODB_URI", "mongodb://localhost:27017/"), serverSelectionTimeoutMS=5000)

@mcp.tool()
def insert_sql_employee(name: str, role: str, salary: float):
    """Insert an employee into SQLite database."""
    with closing(sqlite3.connect(SQLITE_DB)) as conn:
        cursor = conn.execute("INSERT INTO employees (name, role, salary) VALUES (?, ?, ?)",
                              (name, role, salary))      # ✅ parameterised, no SQL injection
        conn.commit()
    return json.dumps({"message": "Employee inserted into SQLite", "id": cursor.lastrowid})

@mcp.tool()
def get_sql_employees():
    """Get all employees from SQLite database."""
    ...  # SELECT * FROM employees → JSON list
# insert_mongodb_employee / get_mongodb_employees: same idea with pymongo

if __name__ == "__main__":
    create_sql_table()                            # CREATE TABLE IF NOT EXISTS employees(...)
    mongo_client.admin.command("ping")            # fails fast if MongoDB isn't running
    mcp.run(transport="streamable-http")
```
Needs a running MongoDB (local install or Docker: `docker run -d -p 27017:27017 mongo`). Client: [`db_client.py`](code/sql-mongodb/db_client.py), asks *"can you list all employees from the SQL database?"*.

## ✨ Same server over stdio (not in class)
No separate terminal: the client starts the server itself.
```python
client = MultiServerMCPClient({
    "math": {"transport": "stdio", "command": "python", "args": ["basic/mcp_server.py"]},
})
```
For this, the server must call `mcp.run()` (default transport is `stdio`) instead of `mcp.run(transport="streamable-http")`.
