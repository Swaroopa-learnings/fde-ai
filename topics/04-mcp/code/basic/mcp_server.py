
from mcp.server.fastmcp import FastMCP
from datetime import datetime


## Initialize MCP Server
mcp = FastMCP("My 10 Tools Server")


# 1. Addition
@mcp.tool()
def add_numbers(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


# 2. Subtraction
@mcp.tool()
def subtract_numbers(a: int, b: int) -> int:
    """Subtract two numbers."""
    return a - b


# 3. Multiplication
@mcp.tool()
def multiply_numbers(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b


# 4. Division
@mcp.tool()
def divide_numbers(a: float, b: float) -> float:
    """Divide two numbers."""
    if b == 0:
        return "Cannot divide by zero"
    return a / b


# 5. Greeting
@mcp.tool()
def get_greeting(name: str) -> str:
    """Generate a greeting."""
    return f"Hello {name}, welcome to MCP!"


# 6. Current Date
@mcp.tool()
def get_current_date() -> str:
    """Get today's date."""
    return datetime.now().strftime("%d-%m-%Y")


# 7. Word Count
@mcp.tool()
def count_words(text: str) -> int:
    """Count words in a sentence."""
    return len(text.split())


# 8. Uppercase
@mcp.tool()
def uppercase_text(text: str) -> str:
    """Convert text to uppercase."""
    return text.upper()


# 9. Reverse Text
@mcp.tool()
def reverse_text(text: str) -> str:
    """Reverse a text string."""
    return text[::-1]


# 10. Celsius to Fahrenheit
@mcp.tool()
def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert Celsius to Fahrenheit."""
    return (celsius * 9/5) + 32


# Start MCP Server
if __name__ == "__main__":
    mcp.run(transport="streamable-http")