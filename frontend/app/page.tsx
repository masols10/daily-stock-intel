'use client';

import { FormEvent, useEffect, useState } from 'react';
import { api, DashboardPayload, DigestPreview, Holding } from '@/lib/api';

function money(value: number | null | undefined) {
  if (value == null) return '-';
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(value);
}

function pct(value: number | null | undefined) {
  if (value == null) return '-';
  return `${value >= 0 ? '+' : ''}${value.toFixed(2)}%`;
}

export default function HomePage() {
  const [holdings, setHoldings] = useState<Holding[]>([]);
  const [dashboard, setDashboard] = useState<DashboardPayload | null>(null);
  const [digestPreview, setDigestPreview] = useState<DigestPreview | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [emailNotice, setEmailNotice] = useState<{ message: string; kind: 'info' | 'error' } | null>(null);
  const [recipientEmail, setRecipientEmail] = useState('');
  const [form, setForm] = useState({ ticker: '', quantity: '1', avg_cost: '', notes: '' });

  async function loadAll() {
    setLoading(true);
    setError(null);
    try {
      const [portfolio, intel] = await Promise.all([api.listHoldings(), api.dashboard()]);
      setHoldings(portfolio);
      setDashboard(intel);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load data');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadAll();
  }, []);

  async function onSubmitHolding(e: FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      await api.createHolding({
        ticker: form.ticker.trim().toUpperCase(),
        quantity: Number(form.quantity),
        avg_cost: Number(form.avg_cost),
        notes: form.notes || undefined,
      });
      setForm({ ticker: '', quantity: '1', avg_cost: '', notes: '' });
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to add holding');
    }
  }

  async function onDeleteHolding(id: number) {
    setError(null);
    try {
      await api.deleteHolding(id);
      await loadAll();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete holding');
    }
  }

  async function onPreviewDigest() {
    setEmailNotice(null);
    try {
      const preview = await api.previewDigest();
      setDigestPreview(preview);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to preview digest');
    }
  }

  async function onSendDigest() {
    setEmailNotice(null);
    try {
      const result = await api.sendDigest(recipientEmail || undefined);
      setEmailNotice({ message: result.message, kind: result.sent ? 'info' : 'error' });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to send digest');
    }
  }

  const summary = dashboard?.portfolio_summary;

  return (
    <main className="page-shell">
      <div className="bg-grid" aria-hidden="true" />
      <section className="hero">
        <div>
          <p className="eyebrow">Daily Stock Intelligence</p>
          <h1>Portfolio updates, market trends, and action signals in one daily workflow.</h1>
          <p className="subtle">
            Manual portfolio entry. Free no-key market and news sources. In-app dashboard plus email digest.
          </p>
        </div>
        <div className="hero-actions">
          <button className="btn btn-primary" onClick={() => void loadAll()} disabled={loading}>
            {loading ? 'Refreshing...' : 'Refresh Intelligence'}
          </button>
          <button className="btn btn-secondary" onClick={() => void onPreviewDigest()}>
            Preview Digest
          </button>
        </div>
      </section>

      {error ? <div className="alert alert-error">{error}</div> : null}
      {emailNotice ? <div className={`alert ${emailNotice.kind === 'error' ? 'alert-error' : 'alert-info'}`}>{emailNotice.message}</div> : null}

      <section className="panel panel-form">
        <h2>Add Holding</h2>
        <form onSubmit={onSubmitHolding} className="holding-form">
          <label>
            Ticker
            <input
              value={form.ticker}
              onChange={(e) => setForm((s) => ({ ...s, ticker: e.target.value }))}
              placeholder="AAPL"
              required
            />
          </label>
          <label>
            Quantity
            <input
              type="number"
              min="0"
              step="0.0001"
              value={form.quantity}
              onChange={(e) => setForm((s) => ({ ...s, quantity: e.target.value }))}
              required
            />
          </label>
          <label>
            Avg Cost
            <input
              type="number"
              min="0"
              step="0.01"
              value={form.avg_cost}
              onChange={(e) => setForm((s) => ({ ...s, avg_cost: e.target.value }))}
              placeholder="185.50"
              required
            />
          </label>
          <label>
            Notes
            <input
              value={form.notes}
              onChange={(e) => setForm((s) => ({ ...s, notes: e.target.value }))}
              placeholder="Long-term core position"
            />
          </label>
          <button className="btn btn-primary" type="submit">Add</button>
        </form>
      </section>

      <section className="card-grid">
        <article className="panel metric-card">
          <h3>Portfolio Value</h3>
          <p>{money(summary?.market_value)}</p>
        </article>
        <article className="panel metric-card">
          <h3>Invested Cost</h3>
          <p>{money(summary?.invested_cost)}</p>
        </article>
        <article className="panel metric-card">
          <h3>Unrealized P/L</h3>
          <p className={(summary?.unrealized_pnl ?? 0) >= 0 ? 'pos' : 'neg'}>
            {money(summary?.unrealized_pnl)} ({pct(summary?.unrealized_pnl_pct)})
          </p>
        </article>
        <article className="panel metric-card">
          <h3>Holdings</h3>
          <p>{summary?.holdings_count ?? 0}</p>
        </article>
      </section>

      <section className="two-col">
        <article className="panel">
          <div className="section-head">
            <h2>Portfolio Positions</h2>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Ticker</th>
                  <th>Qty</th>
                  <th>Avg Cost</th>
                  <th>Price</th>
                  <th>Day</th>
                  <th>Value</th>
                  <th>P/L</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {(dashboard?.holdings ?? []).map((row) => (
                  <tr key={row.holding.id}>
                    <td>{row.holding.ticker}</td>
                    <td>{row.holding.quantity}</td>
                    <td>{money(row.holding.avg_cost)}</td>
                    <td>{money(row.current_price)}</td>
                    <td className={(row.day_change_pct ?? 0) >= 0 ? 'pos' : 'neg'}>{pct(row.day_change_pct)}</td>
                    <td>{money(row.market_value)}</td>
                    <td className={(row.unrealized_pnl ?? 0) >= 0 ? 'pos' : 'neg'}>
                      {money(row.unrealized_pnl)} / {pct(row.unrealized_pnl_pct)}
                    </td>
                    <td>
                      <button className="btn btn-ghost" onClick={() => void onDeleteHolding(row.holding.id)}>
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
                {!dashboard?.holdings?.length ? (
                  <tr>
                    <td colSpan={8} className="empty-cell">
                      Add holdings to populate your dashboard.
                    </td>
                  </tr>
                ) : null}
              </tbody>
            </table>
          </div>
        </article>

        <article className="panel">
          <h2>Benchmarks</h2>
          <ul className="list-stack">
            {(dashboard?.benchmarks ?? []).map((b) => (
              <li key={b.symbol} className="list-row">
                <div>
                  <strong>{b.symbol}</strong>
                  <span>{b.name}</span>
                </div>
                <div className="right-block">
                  <span>{money(b.price)}</span>
                  <span className={(b.change_pct ?? 0) >= 0 ? 'pos' : 'neg'}>{pct(b.change_pct)}</span>
                </div>
              </li>
            ))}
          </ul>
        </article>
      </section>

      <section className="three-col">
        <article className="panel">
          <h2>Recommendations</h2>
          <ul className="list-stack">
            {(dashboard?.recommendations ?? []).map((rec) => (
              <li key={rec.ticker} className="rec-item">
                <div className="tag-row">
                  <span className="ticker">{rec.ticker}</span>
                  <span className={`pill pill-${rec.action.toLowerCase()}`}>{rec.action}</span>
                  <span className="pill pill-neutral">{rec.confidence}</span>
                </div>
                <p>{rec.rationale.join(' ')}</p>
              </li>
            ))}
            {!dashboard?.recommendations?.length ? <li className="empty-note">No positions yet.</li> : null}
          </ul>
        </article>

        <article className="panel">
          <h2>Watchlist Ideas</h2>
          <ul className="list-stack">
            {(dashboard?.watchlist_ideas ?? []).map((idea) => (
              <li key={idea.ticker} className="rec-item">
                <div className="tag-row">
                  <span className="ticker">{idea.ticker}</span>
                  <span className="pill pill-neutral">Score {idea.score.toFixed(1)}</span>
                  <span className="pill pill-neutral">{idea.trend}</span>
                </div>
                <p>{idea.thesis}</p>
                <small>{idea.risk_flag}</small>
              </li>
            ))}
          </ul>
        </article>

        <article className="panel">
          <h2>Email Digest</h2>
          <div className="digest-controls">
            <label>
              Recipient (optional override)
              <input
                type="email"
                value={recipientEmail}
                onChange={(e) => setRecipientEmail(e.target.value)}
                placeholder="you@example.com"
              />
            </label>
            <div className="digest-buttons">
              <button className="btn btn-secondary" onClick={() => void onPreviewDigest()}>
                Refresh Preview
              </button>
              <button className="btn btn-primary" onClick={() => void onSendDigest()}>
                Send Digest
              </button>
            </div>
          </div>
          {digestPreview ? (
            <div className="digest-preview">
              <h3>{digestPreview.subject}</h3>
              <pre>{digestPreview.text_body}</pre>
            </div>
          ) : (
            <p className="empty-note">Generate a preview to review the daily digest content.</p>
          )}
        </article>
      </section>

      <section className="panel">
        <h2>News Summaries</h2>
        <ul className="news-grid">
          {(dashboard?.news ?? []).map((item, idx) => (
            <li key={`${item.link}-${idx}`} className="news-card">
              <div className="tag-row">
                <span className="pill pill-neutral">{item.scope}</span>
                {item.ticker ? <span className="pill pill-neutral">{item.ticker}</span> : null}
              </div>
              <a href={item.link} target="_blank" rel="noreferrer">
                {item.title}
              </a>
              <p>{item.summary}</p>
              <small>{item.source ?? 'Unknown source'}</small>
            </li>
          ))}
          {!dashboard?.news?.length ? <li className="empty-note">No news items loaded.</li> : null}
        </ul>
        <p className="disclaimer">{dashboard?.disclaimer}</p>
      </section>
    </main>
  );
}
