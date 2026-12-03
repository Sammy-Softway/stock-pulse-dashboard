import os
from datetime import datetime, timedelta
from typing import Any

import requests
from dotenv import load_dotenv

load_dotenv()

FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")
if not FINNHUB_API_KEY:
    raise ValueError("Please set the FINNHUB_API_KEY environment variable.")

BASE_URL = "https://finnhub.io/api/v1"


def _make_request(endpoint: str, query_params: dict[str, Any] | None = None) -> Any:
    """Send an authenticated GET request to a Finnhub API endpoint."""
    headers = {"X-Finnhub-Token": FINNHUB_API_KEY}

    try:
        response = requests.get(
            f"{BASE_URL}/{endpoint}",
            params=query_params,
            headers=headers,
            timeout=10,
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as err:
        print(f"Finnhub API error on '{endpoint}': {err}")
        return None


def get_company_profile(symbol: str) -> dict[str, Any] | None:
    """Fetch company profile metadata for a given stock ticker."""
    data = _make_request("stock/profile2", query_params={"symbol": symbol})
    if not isinstance(data, dict) or not data:
        return None
    return data


def get_stock_quote(symbol: str) -> dict[str, Any] | None:
    """Fetch real-time price quote and validate that the ticker is active."""
    data = _make_request("quote", query_params={"symbol": symbol})
    if not isinstance(data, dict) or data.get("c", 0) <= 0:
        return None
    return data


def get_company_news(symbol: str, days_back: int = 7) -> list[dict[str, Any]]:
    """Fetch up to 5 recent news articles for a North American stock ticker."""
    to_date = datetime.now()
    from_date = to_date - timedelta(days=days_back)

    data = _make_request(
        "company-news",
        query_params={
            "symbol": symbol,
            "from": from_date.strftime("%Y-%m-%d"),
            "to": to_date.strftime("%Y-%m-%d"),
        },
    )

    if not isinstance(data, list):
        return []
    return data[:5]


def get_stock_dashboard_data(symbol: str) -> dict[str, Any] | None:
    """Aggregate profile, quote, and recent news into a single dashboard payload."""
    clean_symbol = symbol.strip().upper()
    if not clean_symbol:
        return None

    profile = get_company_profile(clean_symbol)
    quote = get_stock_quote(clean_symbol)

    if not profile or not quote:
        return None

    news = get_company_news(clean_symbol)

    return {
        "symbol": clean_symbol,
        "profile": profile,
        "quote": quote,
        "news": news,
    }


if __name__ == "__main__":
    from pprint import pprint

    for test_symbol in ["AAPL", "ZZZZZ", ""]:
        pprint(get_stock_dashboard_data(test_symbol))
