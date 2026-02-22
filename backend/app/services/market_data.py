from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import math

import yfinance as yf

from ..schemas import BenchmarkSnapshot, HoldingRead, HoldingSnapshot, PortfolioSummary, WatchlistIdea


@dataclass
class CandidateMetrics:
    ticker: str
    price: float
    ret20: float
    ma20: float
    ma50: float
    volatility20: float
    score: float


BENCHMARKS: dict[str, str] = {
    "SPY": "S&P 500",
    "QQQ": "Nasdaq 100",
    "DIA": "Dow Jones",
    "IWM": "Russell 2000",
    "^VIX": "CBOE Volatility Index",
}

DEFAULT_TREND_UNIVERSE: list[str] = [
    "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "AMD", "AVGO", "NFLX",
    "JPM", "BAC", "GS", "XOM", "CVX", "LLY", "UNH", "COST", "WMT", "SHOP",
    "PLTR", "SNOW", "CRM", "ORCL", "UBER", "PANW", "MRVL", "ARM", "SMCI", "INTC",
]


def _safe_float(value) -> float | None:
    try:
        if value is None:
            return None
        f = float(value)
        if math.isnan(f) or math.isinf(f):
            return None
        return f
    except Exception:
        return None


def _calc_rsi(close_series, period: int = 14) -> float | None:
    if close_series is None or len(close_series) < period + 1:
        return None
    delta = close_series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(period).mean().iloc[-1]
    avg_loss = loss.rolling(period).mean().iloc[-1]
    if avg_gain is None or avg_loss is None:
        return None
    try:
        avg_gain = float(avg_gain)
        avg_loss = float(avg_loss)
    except Exception:
        return None
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return round(100 - (100 / (1 + rs)), 2)


def _fetch_history(symbol: str, period: str = "6mo"):
    ticker = yf.Ticker(symbol)
    history = ticker.history(period=period, interval="1d", auto_adjust=False)
    if history is None or history.empty:
        return None
    return history.dropna(subset=["Close"])


def build_holding_snapshots(holdings: list[HoldingRead]) -> list[HoldingSnapshot]:
    snapshots: list[HoldingSnapshot] = []
    for holding in holdings:
        symbol = holding.ticker.upper()
        try:
            history = _fetch_history(symbol, period="6mo")
            if history is None or len(history) < 2:
                snapshots.append(
                    HoldingSnapshot(
                        holding=holding,
                        data_status="no_data",
                        data_message=f"No recent market data for {symbol}",
                    )
                )
                continue

            close = history["Close"]
            current_price = _safe_float(close.iloc[-1])
            previous_close = _safe_float(close.iloc[-2])
            ma20 = _safe_float(close.rolling(20).mean().iloc[-1]) if len(close) >= 20 else None
            ma50 = _safe_float(close.rolling(50).mean().iloc[-1]) if len(close) >= 50 else None
            rsi14 = _calc_rsi(close, 14)

            market_value = current_price * holding.quantity if current_price is not None else None
            invested_cost = holding.avg_cost * holding.quantity
            unrealized_pnl = (market_value - invested_cost) if market_value is not None else None
            unrealized_pnl_pct = (
                (unrealized_pnl / invested_cost) * 100 if unrealized_pnl is not None and invested_cost > 0 else None
            )
            day_change_pct = (
                ((current_price - previous_close) / previous_close) * 100
                if current_price is not None and previous_close not in (None, 0)
                else None
            )

            snapshots.append(
                HoldingSnapshot(
                    holding=holding,
                    current_price=round(current_price, 2) if current_price is not None else None,
                    previous_close=round(previous_close, 2) if previous_close is not None else None,
                    day_change_pct=round(day_change_pct, 2) if day_change_pct is not None else None,
                    market_value=round(market_value, 2) if market_value is not None else None,
                    unrealized_pnl=round(unrealized_pnl, 2) if unrealized_pnl is not None else None,
                    unrealized_pnl_pct=round(unrealized_pnl_pct, 2) if unrealized_pnl_pct is not None else None,
                    ma20=round(ma20, 2) if ma20 is not None else None,
                    ma50=round(ma50, 2) if ma50 is not None else None,
                    rsi14=rsi14,
                )
            )
        except Exception as exc:
            snapshots.append(
                HoldingSnapshot(
                    holding=holding,
                    data_status="error",
                    data_message=str(exc),
                )
            )
    return snapshots


def build_portfolio_summary(snapshots: list[HoldingSnapshot]) -> PortfolioSummary:
    invested_cost = sum(item.holding.quantity * item.holding.avg_cost for item in snapshots)
    market_value = sum(item.market_value or 0 for item in snapshots)
    unrealized_pnl = market_value - invested_cost
    unrealized_pnl_pct = (unrealized_pnl / invested_cost * 100) if invested_cost > 0 else None
    return PortfolioSummary(
        invested_cost=round(invested_cost, 2),
        market_value=round(market_value, 2),
        unrealized_pnl=round(unrealized_pnl, 2),
        unrealized_pnl_pct=round(unrealized_pnl_pct, 2) if unrealized_pnl_pct is not None else None,
        holdings_count=len(snapshots),
    )


def fetch_benchmarks() -> list[BenchmarkSnapshot]:
    rows: list[BenchmarkSnapshot] = []
    for symbol, name in BENCHMARKS.items():
        try:
            history = _fetch_history(symbol, period="1mo")
            if history is None or len(history) < 2:
                rows.append(BenchmarkSnapshot(symbol=symbol, name=name, data_status="no_data"))
                continue
            close = history["Close"]
            current_price = _safe_float(close.iloc[-1])
            prev = _safe_float(close.iloc[-2])
            change_pct = ((current_price - prev) / prev * 100) if current_price is not None and prev not in (None, 0) else None
            rows.append(
                BenchmarkSnapshot(
                    symbol=symbol,
                    name=name,
                    price=round(current_price, 2) if current_price is not None else None,
                    change_pct=round(change_pct, 2) if change_pct is not None else None,
                )
            )
        except Exception:
            rows.append(BenchmarkSnapshot(symbol=symbol, name=name, data_status="error"))
    return rows


def _candidate_metrics(symbol: str) -> CandidateMetrics | None:
    history = _fetch_history(symbol, period="6mo")
    if history is None or len(history) < 55:
        return None
    close = history["Close"]
    returns = close.pct_change().dropna()
    price = _safe_float(close.iloc[-1])
    ma20 = _safe_float(close.rolling(20).mean().iloc[-1])
    ma50 = _safe_float(close.rolling(50).mean().iloc[-1])
    if any(v is None for v in (price, ma20, ma50)):
        return None
    ret20 = _safe_float((close.iloc[-1] / close.iloc[-21] - 1) * 100) if len(close) > 21 else None
    vol20 = _safe_float(returns.tail(20).std() * (252 ** 0.5) * 100) if len(returns) >= 20 else None
    if ret20 is None or vol20 is None:
        return None
    # Momentum adjusted for volatility and trend alignment.
    score = (ret20 * 1.2) + (4 if price > ma20 else -2) + (6 if ma20 > ma50 else -3) - (vol20 * 0.15)
    return CandidateMetrics(
        ticker=symbol,
        price=price,
        ret20=ret20,
        ma20=ma20,
        ma50=ma50,
        volatility20=vol20,
        score=round(score, 2),
    )


def fetch_watchlist_candidate_metrics(universe: Iterable[str] | None = None) -> list[CandidateMetrics]:
    symbols = list(dict.fromkeys([s.strip().upper() for s in (universe or DEFAULT_TREND_UNIVERSE) if s]))
    metrics: list[CandidateMetrics] = []
    for symbol in symbols:
        try:
            row = _candidate_metrics(symbol)
            if row:
                metrics.append(row)
        except Exception:
            continue
    return sorted(metrics, key=lambda m: m.score, reverse=True)
