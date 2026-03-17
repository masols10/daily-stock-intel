# Daily Stock Intelligence

<p align="left">
  A full-stack stock workflow app for tracking holdings, scanning market signals, and generating daily digest summaries.
</p>

<p align="left">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white">
  <img alt="Next.js 15" src="https://img.shields.io/badge/Next.js-15-black?logo=next.js">
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-Frontend-3178C6?logo=typescript&logoColor=white">
  <img alt="SQLite" src="https://img.shields.io/badge/SQLite-Local%20DB-003B57?logo=sqlite&logoColor=white">
</p>

## What it does

- Stores your portfolio holdings (ticker, quantity, average cost)
- Pulls market data with `yfinance` (no paid API key required)
- Aggregates Google News RSS for market + held tickers
- Generates rule-based recommendations: `BUY`, `HOLD`, `REDUCE`, `SELL`, `WATCH`
- Creates previewable and sendable email digests via SMTP

## Architecture

```mermaid
flowchart LR
    A[Next.js Frontend] -->|REST API| B[FastAPI Backend]
    B --> C[(SQLite)]
    B --> D[yfinance]
    B --> E[Google News RSS]
    B --> F[SMTP Server]
```

## Quick start

### 1. Prerequisites

- Python `3.11+`
- Node.js `20+`
- `uv` installed (`pipx install uv` or official installer)

### 2. Run backend

```bash
cd backend
cp .env.example .env
uv sync
uv run uvicorn app.main:app --reload --port 8000
```

Verify backend:

- `http://127.0.0.1:8000/health`
- `http://127.0.0.1:8000/docs`

### 3. Run frontend

```bash
cd frontend
cp .env.local.example .env.local
npm install
npm run dev
```

Open:

- `http://localhost:3000`

## First-use tutorial

For a guided walkthrough, open [docs/TUTORIAL.md](./docs/TUTORIAL.md).

It covers:

- adding your first holdings
- refreshing intelligence
- generating digest previews
- enabling real email delivery with SMTP

## API endpoints

### Portfolio

- `GET /portfolio`
- `POST /portfolio`
- `PUT /portfolio/{holding_id}`
- `DELETE /portfolio/{holding_id}`

### Intelligence

- `GET /intelligence/dashboard`
- `POST /intelligence/digest/preview`
- `POST /intelligence/digest/send`

## SMTP setup (for real email delivery)

Email sending is optional and disabled by default until SMTP is configured in `backend/.env`.

Example:

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
SMTP_USE_TLS=true
SMTP_FROM=your_email@gmail.com
DIGEST_DEFAULT_RECIPIENT=your_email@gmail.com
```

Then restart backend:

```bash
uv run uvicorn app.main:app --reload --port 8000
```

## Troubleshooting

- `404` at backend `/` is expected. Use `/health` or `/docs`.
- If frontend refresh fails, confirm backend is running on port `8000`.
- If digest send fails, check SMTP values in `backend/.env` and read the error banner.
- If CORS errors appear, use `localhost:3000` or `127.0.0.1:3000` and restart backend.

## Disclaimer

This project provides informational, rule-based outputs only. It is not financial advice.
