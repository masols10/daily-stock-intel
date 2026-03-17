# Tutorial: Run and Use Daily Stock Intelligence

This guide walks you from first run to sending a digest email.

## 1. Start the backend

```bash
cd /home/manasa/daily-stock-intel/backend
cp .env.example .env
uv sync
uv run uvicorn app.main:app --reload --port 8000
```

Check that it is healthy:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok"}
```

## 2. Start the frontend

Open a second terminal:

```bash
cd /home/manasa/daily-stock-intel/frontend
cp .env.local.example .env.local
npm install
npm run dev
```

Open:

- `http://localhost:3000`

## 3. Add your first holdings

Use the **Add Holding** form:

- `Ticker`: e.g. `AAPL`
- `Quantity`: e.g. `10`
- `Avg Cost`: e.g. `180`
- `Notes`: optional

Click **Add**.

## 4. Refresh Intelligence

Click **Refresh Intelligence**.  
You should see:

- updated portfolio metrics
- benchmark movement
- recommendations
- watchlist ideas
- latest news summaries

## 5. Preview digest

Click **Preview Digest** to generate the email content without sending.

## 6. Send digest email (optional)

By default, SMTP is not configured, so sending will fail with a clear message.

To enable sending, edit `/home/manasa/daily-stock-intel/backend/.env`:

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
SMTP_USE_TLS=true
SMTP_FROM=your_email@gmail.com
DIGEST_DEFAULT_RECIPIENT=your_email@gmail.com
```

Restart backend after changing `.env`, then click **Send Digest**.

## 7. Common issues

### Backend starts but `/` returns 404

Expected. Use:

- `http://127.0.0.1:8000/health`
- `http://127.0.0.1:8000/docs`

### Refresh button fails

- confirm backend is running on port `8000`
- verify frontend is running on `3000`
- open browser devtools and check failed request URL

### No email received

- verify `SMTP_*` values in backend `.env`
- check spam folder
- try sending to the same address used in `SMTP_USERNAME`

## 8. Stop services

In each terminal, press `Ctrl+C`.
