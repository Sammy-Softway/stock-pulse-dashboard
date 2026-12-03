import os
from datetime import datetime, timezone

from flask import Flask, render_template, request, flash, jsonify
from dotenv import load_dotenv

from finnhub_service import get_stock_dashboard_data

load_dotenv()

DEBUG_MODE = os.getenv("FLASK_DEBUG", "False").lower() == "true"
FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY")
if not FLASK_SECRET_KEY:
    raise ValueError("FLASK_SECRET_KEY not set")

app = Flask(__name__)
app.secret_key = FLASK_SECRET_KEY


@app.route("/", methods=["GET"])
def home() -> str:
    """Render the main stock research dashboard."""
    symbol = request.args.get("symbol", "AAPL")
    stock_data = get_stock_dashboard_data(symbol)

    if stock_data is None:
        flash(
            f"No market data found for '{symbol}'. Please enter a valid US ticker.",
            "danger",
        )

    return render_template("index.html", stock=stock_data)


@app.template_filter("format_timestamp")
def format_timestamp(unix_ts: int | float | None) -> str:
    """Convert a Unix timestamp into a readable date string (e.g., Dec 03, 2026)."""
    if not unix_ts:
        return "N/A"
    return datetime.fromtimestamp(unix_ts, tz=timezone.utc).strftime("%b %d, %Y")


@app.template_filter("format_market_cap")
def format_market_cap(cap_in_millions: int | float | None) -> str:
    """Format Finnhub market cap (in millions) into $T, $B, or $M."""
    if not cap_in_millions:
        return "N/A"
    if cap_in_millions >= 1_000_000:
        return f"${cap_in_millions / 1_000_000:.2f}T"
    if cap_in_millions >= 1_000:
        return f"${cap_in_millions / 1_000:.2f}B"
    return f"${cap_in_millions:.2f}M"


@app.route("/api/stock/<symbol>", methods=["GET"])
def api_stock_detail(symbol: str):
    """Return structured stock profile, quote, and news as a JSON REST response."""
    stock_data = get_stock_dashboard_data(symbol)

    if stock_data is None:
        return jsonify({
            "error": "Ticker symbol not found",
            "symbol": symbol.strip().upper(),
        }), 404

    return jsonify(stock_data), 200


if __name__ == "__main__":
    app.run(debug=DEBUG_MODE)
