from __future__ import annotations

from .market_data import CandidateMetrics
from ..schemas import HoldingSnapshot, Recommendation, WatchlistIdea


def build_recommendations(holdings: list[HoldingSnapshot]) -> list[Recommendation]:
    output: list[Recommendation] = []
    for item in holdings:
        ticker = item.holding.ticker
        if item.data_status != "ok" or item.current_price is None:
            output.append(
                Recommendation(
                    ticker=ticker,
                    action="WATCH",
                    confidence="LOW",
                    rationale=["Live market data unavailable for this symbol today."],
                    risk_note="Do not place trades without confirming current price and liquidity.",
                )
            )
            continue

        reasons: list[str] = []
        confidence = "MEDIUM"
        action = "HOLD"

        if item.unrealized_pnl_pct is not None:
            if item.unrealized_pnl_pct >= 25:
                reasons.append(f"Position is up {item.unrealized_pnl_pct:.1f}% versus cost basis.")
            elif item.unrealized_pnl_pct <= -12:
                reasons.append(f"Position is down {item.unrealized_pnl_pct:.1f}% versus cost basis.")

        if item.ma20 is not None and item.ma50 is not None:
            if item.current_price > item.ma20 > item.ma50:
                reasons.append("Price is above the 20-day and 50-day moving averages.")
            elif item.current_price < item.ma20 < item.ma50:
                reasons.append("Price is below the 20-day and 50-day moving averages.")

        if item.rsi14 is not None:
            if item.rsi14 >= 70:
                reasons.append(f"RSI({item.rsi14:.0f}) indicates overbought conditions.")
            elif item.rsi14 <= 30:
                reasons.append(f"RSI({item.rsi14:.0f}) indicates oversold conditions.")

        if item.rsi14 is not None and item.rsi14 <= 35 and item.current_price and item.ma20 and item.current_price >= item.ma20 * 0.97:
            action = "BUY"
            confidence = "MEDIUM"
        if item.ma20 is not None and item.ma50 is not None and item.current_price is not None:
            if item.current_price > item.ma20 > item.ma50 and (item.unrealized_pnl_pct or 0) > -5:
                action = "HOLD"
                confidence = "HIGH"
            if item.current_price < item.ma20 < item.ma50 and (item.unrealized_pnl_pct or 0) <= -8:
                action = "SELL"
                confidence = "MEDIUM"
        if item.unrealized_pnl_pct is not None and item.unrealized_pnl_pct >= 35 and item.rsi14 is not None and item.rsi14 >= 72:
            action = "REDUCE"
            confidence = "HIGH"
        if not reasons:
            reasons.append("No strong rule trigger fired; maintain watch and rebalance against your allocation plan.")
            action = "WATCH" if action == "HOLD" else action
            confidence = "LOW" if confidence == "MEDIUM" else confidence

        output.append(
            Recommendation(
                ticker=ticker,
                action=action,
                confidence=confidence,  # type: ignore[arg-type]
                rationale=reasons[:3],
                risk_note="Model output is rule-based and informational, not fiduciary investment advice.",
            )
        )
    return output


def build_watchlist_ideas(candidate_metrics: list[CandidateMetrics], owned_tickers: set[str], limit: int = 6) -> list[WatchlistIdea]:
    ideas: list[WatchlistIdea] = []
    for row in candidate_metrics:
        if row.ticker in owned_tickers:
            continue
        trend = "UPTREND" if (row.price > row.ma20 > row.ma50) else "MIXED"
        thesis = f"20-day return {row.ret20:.1f}% with momentum score {row.score:.1f}."
        if row.price > row.ma20 > row.ma50:
            thesis += " Price and moving averages are aligned upward."
        risk_flag = "Elevated volatility" if row.volatility20 > 45 else "Normal volatility"
        ideas.append(
            WatchlistIdea(
                ticker=row.ticker,
                score=row.score,
                thesis=thesis,
                trend=trend,
                risk_flag=risk_flag,
            )
        )
        if len(ideas) >= limit:
            break
    return ideas
