from __future__ import annotations

from html import unescape
from urllib.parse import quote_plus

import feedparser
from bs4 import BeautifulSoup

from ..schemas import NewsSummary


GOOGLE_NEWS_SEARCH_RSS = "https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"


def _clean_text(value: str | None) -> str:
    if not value:
        return ""
    text = BeautifulSoup(value, "html.parser").get_text(" ", strip=True)
    return " ".join(unescape(text).split())


def _entry_to_summary(entry, scope: str, ticker: str | None) -> NewsSummary:
    title = _clean_text(getattr(entry, "title", "Untitled"))
    description = _clean_text(getattr(entry, "summary", ""))
    source = None
    source_obj = getattr(entry, "source", None)
    if source_obj:
        source = _clean_text(getattr(source_obj, "title", "")) or None

    # Heuristic summary: keep it short and dashboard-ready without external LLM APIs.
    if description and description.lower() not in title.lower():
        summary_text = f"{title}. {description}"
    else:
        summary_text = title
    summary_text = summary_text[:280].rstrip()

    return NewsSummary(
        scope=scope,
        ticker=ticker,
        title=title,
        link=getattr(entry, "link", ""),
        source=source,
        published=getattr(entry, "published", None),
        summary=summary_text,
    )


def fetch_google_news(query: str, scope: str, ticker: str | None = None, limit: int = 3) -> list[NewsSummary]:
    url = GOOGLE_NEWS_SEARCH_RSS.format(query=quote_plus(query))
    feed = feedparser.parse(url)
    items = []
    for entry in feed.entries[:limit]:
        items.append(_entry_to_summary(entry, scope=scope, ticker=ticker))
    return items


def fetch_dashboard_news(portfolio_tickers: list[str], limit_total: int = 10) -> list[NewsSummary]:
    news_items: list[NewsSummary] = []
    news_items.extend(fetch_google_news("US stock market today", scope="market", limit=4))

    for ticker in portfolio_tickers[:5]:
        news_items.extend(fetch_google_news(f"{ticker} stock", scope="holding", ticker=ticker, limit=2))

    deduped: list[NewsSummary] = []
    seen: set[str] = set()
    for item in news_items:
        key = item.link or f"{item.scope}:{item.ticker}:{item.title}"
        if key in seen:
            continue
        seen.add(key)
        deduped.append(item)
        if len(deduped) >= limit_total:
            break
    return deduped
