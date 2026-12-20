
import os
import httpx

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

mcp = FastMCP("Enterprise External Services")


# 1. WEATHER API - Open-Meteo

@mcp.tool()
def get_weather(city: str):
    """Get current weather information for any supported city."""

    with httpx.Client() as client:

        geo = client.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1},
            timeout=20
        )

        geo.raise_for_status()
        locations = geo.json().get("results", [])

        if not locations:
            return {"error": "City not found"}

        place = locations[0]

        weather = client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": (
                    "temperature_2m,relative_humidity_2m,"
                    "apparent_temperature,wind_speed_10m"
                )
            },
            timeout=20
        )

        weather.raise_for_status()
        current = weather.json()["current"]

    return {
        "city": place["name"],
        "country": place.get("country"),
        "temperature": current["temperature_2m"],
        "humidity": current["relative_humidity_2m"],
        "feels_like": current["apparent_temperature"],
        "wind_speed": current["wind_speed_10m"]
    }


# 2. RAILWAY API - RailRadar

def railway_request(url: str):
    api_key = os.getenv("RAILRADAR_API_KEY")

    if not api_key:
        return {"error": "RailRadar API key missing"}

    with httpx.Client() as client:
        response = client.get(
            url,
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=25
        )

        response.raise_for_status()
        return response.json()


@mcp.tool()
def get_live_train_status(train_number: str):
    """Get live running status of an Indian train."""

    template = os.getenv("RAILRADAR_LIVE_URL_TEMPLATE")

    if not template:
        return {"error": "Configure RailRadar live URL template"}

    url = template.format(train_number=train_number)

    return railway_request(url)


@mcp.tool()
def get_train_schedule(train_number: str):
    """Get the complete schedule of an Indian train."""

    template = os.getenv("RAILRADAR_SCHEDULE_URL_TEMPLATE")

    if not template:
        return {"error": "Configure RailRadar schedule URL template"}

    url = template.format(train_number=train_number)

    return railway_request(url)


# 3. CURRENCY API - Frankfurter

@mcp.tool()
def convert_currency(
    amount: float,
    from_currency: str,
    to_currency: str
):
    """Convert currency using reference exchange rates."""

    url = "https://api.frankfurter.dev/v1/latest"

    with httpx.Client() as client:
        response = client.get(
            url,
            params={
                "base": from_currency.upper(),
                "symbols": to_currency.upper()
            },
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

    rate = data["rates"][to_currency.upper()]

    return {
        "amount": amount,
        "from": from_currency.upper(),
        "to": to_currency.upper(),
        "exchange_rate": rate,
        "converted_amount": round(amount * rate, 2),
        "rate_date": data["date"]
    }


# 4. GITHUB API

@mcp.tool()
def get_github_repository(owner: str, repo: str):
    """Get GitHub repository information."""

    url = f"https://api.github.com/repos/{owner}/{repo}"

    with httpx.Client() as client:
        response = client.get(
            url,
            headers={"Accept": "application/vnd.github+json"},
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

    return {
        "repository": data["full_name"],
        "description": data["description"],
        "stars": data["stargazers_count"],
        "forks": data["forks_count"],
        "language": data["language"],
        "url": data["html_url"]
    }


# 5. GITHUB LATEST RELEASE

@mcp.tool()
def get_latest_github_release(owner: str, repo: str):
    """Get latest published GitHub release."""

    url = (
        f"https://api.github.com/repos/"
        f"{owner}/{repo}/releases/latest"
    )

    with httpx.Client() as client:
        response = client.get(url, timeout=20)
        response.raise_for_status()
        data = response.json()

    return {
        "tag": data["tag_name"],
        "name": data["name"],
        "published_at": data["published_at"],
        "url": data["html_url"]
    }


# 6. NEWS API

@mcp.tool()
def search_news(topic: str):
    """Search recent news articles about a topic."""

    api_key = os.getenv("NEWS_API_KEY")

    if not api_key:
        return {"error": "News API key missing"}

    with httpx.Client() as client:
        response = client.get(
            "https://newsapi.org/v2/everything",
            params={
                "q": topic,
                "sortBy": "publishedAt",
                "pageSize": 5
            },
            headers={"X-Api-Key": api_key},
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

    return [
        {
            "title": article["title"],
            "source": article["source"]["name"],
            "published": article["publishedAt"],
            "url": article["url"]
        }
        for article in data.get("articles", [])
    ]


# START MCP SERVER

if __name__ == "__main__":
    mcp.run(transport="streamable-http")