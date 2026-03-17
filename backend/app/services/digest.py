from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from ..schemas import DashboardResponse, DigestPreview


def build_digest(dashboard: DashboardResponse, timezone: str = "America/New_York") -> DigestPreview:
    now = datetime.now(ZoneInfo(timezone))
    subject = f"Daily Stock Intelligence - {now.strftime('%Y-%m-%d')}"

    summary = dashboard.portfolio_summary
    lines = [
        subject,
        "",
        f"Portfolio market value: ${summary.market_value:,.2f}",
        f"Unrealized P/L: ${summary.unrealized_pnl:,.2f} ({(summary.unrealized_pnl_pct or 0):.2f}%)",
        "",
        "Top Recommendations:",
    ]
    for rec in dashboard.recommendations[:5]:
        lines.append(f"- {rec.ticker}: {rec.action} ({rec.confidence}) | {'; '.join(rec.rationale)}")

    lines.append("")
    lines.append("Watchlist Ideas:")
    for idea in dashboard.watchlist_ideas[:5]:
        lines.append(f"- {idea.ticker}: {idea.trend} | score {idea.score:.1f} | {idea.thesis}")

    lines.append("")
    lines.append("News:")
    for item in dashboard.news[:6]:
        prefix = f"[{item.ticker}] " if item.ticker else ""
        lines.append(f"- {prefix}{item.title} ({item.source or 'Unknown source'})")

    lines.append("")
    lines.append(dashboard.disclaimer)

    text_body = "\n".join(lines)

    recommendation_items = "".join(
        f"<li><strong>{rec.ticker}</strong>: {rec.action} ({rec.confidence}) - {'; '.join(rec.rationale)}</li>"
        for rec in dashboard.recommendations[:5]
    )
    watchlist_items = "".join(
        f"<li><strong>{idea.ticker}</strong>: {idea.trend} - score {idea.score:.1f} - {idea.thesis}</li>"
        for idea in dashboard.watchlist_ideas[:5]
    )
    news_items = "".join(
        f'<li>{("[" + item.ticker + "] ") if item.ticker else ""}<a href="{item.link}">{item.title}</a> ({item.source or "Unknown source"})</li>'
        for item in dashboard.news[:6]
    )

    html_body = f"""
    <html>
      <body style=\"font-family:Arial,sans-serif;line-height:1.45;color:#111\">
        <h2>{subject}</h2>
        <p><strong>Portfolio value:</strong> ${summary.market_value:,.2f}<br/>
        <strong>Unrealized P/L:</strong> ${summary.unrealized_pnl:,.2f} ({(summary.unrealized_pnl_pct or 0):.2f}%)</p>
        <h3>Top Recommendations</h3>
        <ul>
          {recommendation_items}
        </ul>
        <h3>Watchlist Ideas</h3>
        <ul>
          {watchlist_items}
        </ul>
        <h3>News</h3>
        <ul>
          {news_items}
        </ul>
        <p style=\"font-size:12px;color:#555\">{dashboard.disclaimer}</p>
      </body>
    </html>
    """.strip()

    return DigestPreview(subject=subject, text_body=text_body, html_body=html_body)
