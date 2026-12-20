
import os
import sqlite3
import json

from dotenv import load_dotenv
from pymongo import MongoClient
from contextlib import closing
from mcp.server.fastmcp import FastMCP

load_dotenv()

mcp = FastMCP("SQL and MongoDB Server")

# DATABASE CONNECTIONS

SQLITE_DB = "company.db"

mongo_client = MongoClient(
    os.getenv("MONGODB_URI", "mongodb://localhost:27017/"),
    serverSelectionTimeoutMS=5000
)

mongo_db = mongo_client["company_db"]
mongo_collection = mongo_db["employees"]


# CREATE SQLITE TABLE

def create_sql_table():
    with closing(sqlite3.connect(SQLITE_DB)) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                role TEXT,
                salary REAL
            )
        """)
        conn.commit()



# 1. INSERT DATA INTO SQLITE

@mcp.tool()
def insert_sql_employee(name: str, role: str, salary: float):
    """Insert an employee into SQLite database."""

    with closing(sqlite3.connect(SQLITE_DB)) as conn:
        cursor = conn.execute(
            "INSERT INTO employees (name, role, salary) VALUES (?, ?, ?)",
            (name, role, salary)
        )
        conn.commit()

    return json.dumps({
        "message": "Employee inserted into SQLite",
        "id": cursor.lastrowid
    })


# 2. GET DATA FROM SQLITE

@mcp.tool()
def get_sql_employees():
    """Get all employees from SQLite database."""

    with closing(sqlite3.connect(SQLITE_DB)) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM employees").fetchall()

    return json.dumps([dict(row) for row in rows], default=str)


# 3. INSERT DATA INTO MONGODB

@mcp.tool()
def insert_mongodb_employee(name: str, role: str, salary: float):
    """Insert an employee into MongoDB database."""

    result = mongo_collection.insert_one({
        "name": name,
        "role": role,
        "salary": salary
    })

    return json.dumps({
        "message": "Employee inserted into MongoDB",
        "id": str(result.inserted_id)
    })


# 4. GET DATA FROM MONGODB

@mcp.tool()
def get_mongodb_employees():
    """Get all employees from MongoDB database."""

    employees = list(
        mongo_collection.find({}, {"_id": 0})
    )

    return json.dumps(employees, default=str)



# START MCP SERVER

if __name__ == "__main__":
    create_sql_table()

    mongo_client.admin.command("ping")

    print("SQL and MongoDB MCP Server Started")

    mcp.run(transport="streamable-http")