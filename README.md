# StockPulse — Real-Time Equity Research & Market Snapshot Dashboard

A full-stack financial research web application and RESTful JSON API built with **Python**, **Flask**, and the **Finnhub REST API**. StockPulse aggregates real-time US stock quotes, company fundamentals, and recent company news into a clean, responsive dashboard while exposing a structured JSON endpoint for programmatic consumption.

### Live Demo
- **Web Dashboard:** [https://stock-pulse-dashboard.onrender.com/](https://stock-pulse-dashboard.onrender.com/)
- **Sample JSON API Endpoint:** [https://stock-pulse-dashboard.onrender.com/api/stock/AAPL](https://stock-pulse-dashboard.onrender.com/api/stock/AAPL)

*(Note: Hosted on Render's free tier—initial requests after 15 minutes of inactivity may take ~30–50 seconds while the server wakes up.)*

---

## Key Features

- **Real-Time Stock Quotes:** Displays live trading price, daily dollar/percentage change badges, open, intraday high/low, and previous close.
- **Company Profile & Fundamentals:** Fetches exchange details, industry classification, company logo, official website link, and formatted market capitalization (`$T` / `$B` / `$M`).
- **Curated Company News Feed:** Dynamically queries the past 7 days of company-specific news headlines, summaries, sources, and UTC-formatted publication dates.
- **RESTful JSON API Endpoint (`/api/stock/<symbol>`):** Exposes aggregated market data as structured JSON with proper HTTP status codes (`200 OK` and `404 Not Found`).
- **Defensive Error Handling:** Gracefully handles invalid/delisted ticker symbols, missing upstream fields, API rate limits, and network timeouts without crashing the server.

---

## Architecture & Engineering Practices

This project follows production-minded backend design principles:

- **Separation of Concerns:** All external HTTP requests, payload validation, and data aggregation live inside an isolated service module (`finnhub_service.py`), keeping Flask route handlers (`app.py`) thin and focused strictly on HTTP request/response flow.
- **Secure Header Authentication:** Passes the Finnhub API key via the `X-Finnhub-Token` HTTP request header rather than exposing credentials in URL query strings.
- **Fail-Fast Configuration:** Validates required environment variables (`FINNHUB_API_KEY`, `FLASK_SECRET_KEY`) at startup and documents configuration templates via `.env.example`.
- **Custom Jinja2 Template Filters:** Encapsulates presentation formatting (`format_market_cap`, `format_timestamp`) in reusable template filters rather than cluttering HTML views with raw math.
- **RESTful Search Semantics:** Uses HTTP `GET` query parameters (`/?symbol=AAPL`) for search operations so ticker views are bookmarkable, shareable, and idempotent.

---

## Project Structure

```text
stock-pulse-dashboard/
├── app.py                  # Flask routes (HTML dashboard & JSON API) and Jinja2 filters
├── finnhub_service.py      # Decoupled Finnhub REST API client and data validation layer
├── requirements.txt        # Pinned Python dependencies
├── .env.example            # Environment variable template for local setup
├── .gitignore              # Excludes secrets (.env), virtual environments, and cache files
├── templates/
│   ├── base.html           # Base HTML5 layout with Bootstrap 5
│   └── index.html          # Main dashboard UI and search interface
└── static/
    └── css/
        └── styles.css      # Custom styling for company logos and layout polish
```

---

## Local Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/Sammy-Softway/stock-pulse-dashboard.git
cd stock-pulse-dashboard
```

### 2. Create and Activate a Virtual Environment
**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env` and add your free API key from [Finnhub](https://finnhub.io):
```bash
cp .env.example .env
```

Update `.env` with your credentials:
```env
FINNHUB_API_KEY=your_finnhub_api_key_here
FLASK_SECRET_KEY=your_random_secret_key_here
FLASK_DEBUG=True
```

### 5. Run the Application
```bash
python app.py
```
- **Web Dashboard:** Open `http://127.0.0.1:5000` in your browser.
- **JSON API Example:** Open `http://127.0.0.1:5000/api/stock/AAPL` to inspect the raw JSON response.

---

## API Reference

### `GET /api/stock/<symbol>`
Returns aggregated company profile, real-time quote, and recent news for a given US equity ticker.

**Example Request:**
```bash
curl http://127.0.0.1:5000/api/stock/AAPL
```

**Responses:**
- `200 OK`: JSON object containing `symbol`, `profile`, `quote`, and `news`.
- `404 Not Found`: JSON error payload (`{"error": "Ticker symbol not found", "symbol": "..."}`) when an invalid or inactive ticker is queried.

---

## Tech Stack

- **Backend:** Python 3, Flask, Requests, Python-Dotenv
- **Frontend:** Jinja2, HTML5, CSS3, Bootstrap 5
- **External Data Provider:** Finnhub Stock API



## Project Reflection

### 1. What was easy?
**Answer:**
Once I separated the external API logic into its own dedicated service file (`finnhub_service.py`), wiring up the Flask routes (`app.py`) and rendering the data with Jinja2 templates felt surprisingly straightforward. Because the service layer already cleaned, validated, and structured the JSON data into predictable Python dictionaries, building both the web dashboard and the `/api/stock/<symbol>` JSON endpoint required very little extra code.

### 2. What was hard?
**Answer:**
Reading external API documentation closely and translating raw specifications into defensive Python code was the hardest part. At first, I hit `JSONDecodeError` issues when calling the root URL instead of the full `/api/v1` endpoint path, and I quickly realized that Finnhub doesn't return a standard `404` error for invalid tickers—it returns `200 OK` with empty dictionaries or `0` values. Figuring out how to catch those edge cases safely, handle `requests.exceptions.RequestException` without crashing the server, and clean up Git tracking after initializing the repo before creating `.gitignore` took real focus.

### 3. How I might improve for the next project? / What I would do differently?
**Answer:**
Next time, I will always set up my `.gitignore` and environment files *before* initializing a local Git repository so IDE configuration files never get tracked by accident. Technically, I would also add automated unit tests using `pytest` (mocking external API calls so tests run offline without hitting rate limits) and implement simple caching so repeated searches for the same stock ticker don't make unnecessary network requests.

### 4. What was my biggest learning from today?
**Answer:**
My biggest takeaway is that writing production-ready backend code is about much more than just making a script run on the happy path. I learned how to decouple business logic from web routes, authenticate securely using HTTP headers (`X-Finnhub-Token`), inspect API edge cases before trusting the payload, and maintain clean, atomic Git commits at every milestone.
