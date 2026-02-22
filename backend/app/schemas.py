from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class HoldingBase(BaseModel):
    ticker: str = Field(min_length=1, max_length=12, description="Ticker symbol")
    quantity: float = Field(ge=0)
    avg_cost: float = Field(ge=0)
    notes: str | None = Field(default=None, max_length=300)


class HoldingCreate(HoldingBase):
    pass


class HoldingUpdate(BaseModel):
    ticker: str | None = Field(default=None, min_length=1, max_length=12)
    quantity: float | None = Field(default=None, ge=0)
    avg_cost: float | None = Field(default=None, ge=0)
    notes: str | None = Field(default=None, max_length=300)


class HoldingRead(HoldingBase):
    id: int
    created_at: datetime
    updated_at: datetime


class HoldingSnapshot(BaseModel):
    holding: HoldingRead
    current_price: float | None = None
    previous_close: float | None = None
    day_change_pct: float | None = None
    market_value: float | None = None
    unrealized_pnl: float | None = None
    unrealized_pnl_pct: float | None = None
    ma20: float | None = None
    ma50: float | None = None
    rsi14: float | None = None
    data_status: str = "ok"
    data_message: str | None = None


class PortfolioSummary(BaseModel):
    invested_cost: float
    market_value: float
    unrealized_pnl: float
    unrealized_pnl_pct: float | None
    holdings_count: int


class BenchmarkSnapshot(BaseModel):
    symbol: str
    name: str
    price: float | None = None
    change_pct: float | None = None
    data_status: str = "ok"


class NewsSummary(BaseModel):
    scope: str
    ticker: str | None = None
    title: str
    link: str
    source: str | None = None
    published: str | None = None
    summary: str


class Recommendation(BaseModel):
    ticker: str
    action: Literal["BUY", "HOLD", "REDUCE", "SELL", "WATCH"]
    confidence: Literal["LOW", "MEDIUM", "HIGH"]
    rationale: list[str]
    risk_note: str


class WatchlistIdea(BaseModel):
    ticker: str
    score: float
    thesis: str
    trend: str
    risk_flag: str


class DashboardResponse(BaseModel):
    generated_at: str
    portfolio_summary: PortfolioSummary
    holdings: list[HoldingSnapshot]
    benchmarks: list[BenchmarkSnapshot]
    news: list[NewsSummary]
    recommendations: list[Recommendation]
    watchlist_ideas: list[WatchlistIdea]
    disclaimer: str


class DigestRequest(BaseModel):
    recipient_email: str | None = None


class DigestPreview(BaseModel):
    subject: str
    text_body: str
    html_body: str


class DigestSendResult(BaseModel):
    sent: bool
    recipient_email: str | None = None
    message: str
