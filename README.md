# Daily Stock Intelligence

Personalized web app for daily portfolio tracking, market/news trend monitoring, and rule-based buy/sell suggestions.

## Stack

- Backend: FastAPI + SQLite
- Frontend: Next.js (React)
- Market data: `yfinance` (no API key)
- News: Google News RSS via `feedparser` (no API key)
- Email digest: SMTP (optional)

## Features (MVP)

- Manual portfolio entry (ticker, quantity, average cost)
- In-app dashboard with portfolio valuation and benchmark moves
- News summaries for market + held tickers
- Watchlist ideas based on momentum and trend scoring
- Rule-based BUY / HOLD / REDUCE / SELL suggestions
- Email digest preview and send endpoint (SMTP optional)

## Run locally

### Backend

```bash
cd backend
cp .env.example .env
uv sync
uv run uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Set `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000` in `frontend/.env.local` if needed.

## Notes

- Suggestions are rule-based and informational only, not financial advice.
- `yfinance` and RSS sources are convenient and free, but data quality/availability can vary.
