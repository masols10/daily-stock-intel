from __future__ import annotations

from datetime import datetime, timezone

from .. import crud
from ..schemas import DashboardResponse
from .market_data import (
    build_holding_snapshots,
    build_portfolio_summary,
    fetch_benchmarks,
    fetch_watchlist_candidate_metrics,
)
from .news import fetch_dashboard_news
from .recommendations import build_recommendations, build_watchlist_ideas


DISCLAIMER = (
    "Outputs include rule-based buy/sell suggestions for screening purposes only. "
    "They are not personalized financial advice; confirm with your own research, risk limits, and a licensed advisor."
)


def build_dashboard() -> DashboardResponse:
    holdings = crud.list_holdings()
    holding_snapshots = build_holding_snapshots(holdings)
    summary = build_portfolio_summary(holding_snapshots)
    benchmarks = fetch_benchmarks()
    portfolio_tickers = [item.holding.ticker for item in holding_snapshots]
    news_items = fetch_dashboard_news(portfolio_tickers)
    recommendations = build_recommendations(holding_snapshots)
    candidate_metrics = fetch_watchlist_candidate_metrics()
    watchlist = build_watchlist_ideas(candidate_metrics, owned_tickers=set(portfolio_tickers))

    return DashboardResponse(
        generated_at=datetime.now(timezone.utc).isoformat(),
        portfolio_summary=summary,
        holdings=holding_snapshots,
        benchmarks=benchmarks,
        news=news_items,
        recommendations=recommendations,
        watchlist_ideas=watchlist,
        disclaimer=DISCLAIMER,
    )
