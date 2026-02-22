from __future__ import annotations

from datetime import datetime

from .db import get_conn
from .schemas import HoldingCreate, HoldingRead, HoldingUpdate


DATETIME_FMT = "%Y-%m-%d %H:%M:%S"


def _parse_row(row) -> HoldingRead:
    return HoldingRead(
        id=row["id"],
        ticker=row["ticker"],
        quantity=row["quantity"],
        avg_cost=row["avg_cost"],
        notes=row["notes"],
        created_at=datetime.strptime(row["created_at"], DATETIME_FMT),
        updated_at=datetime.strptime(row["updated_at"], DATETIME_FMT),
    )


def list_holdings() -> list[HoldingRead]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM portfolio_holdings ORDER BY ticker ASC, id ASC"
        ).fetchall()
    return [_parse_row(row) for row in rows]


def create_holding(payload: HoldingCreate) -> HoldingRead:
    ticker = payload.ticker.strip().upper()
    with get_conn() as conn:
        cursor = conn.execute(
            """
            INSERT INTO portfolio_holdings (ticker, quantity, avg_cost, notes)
            VALUES (?, ?, ?, ?)
            """,
            (ticker, payload.quantity, payload.avg_cost, payload.notes),
        )
        row = conn.execute(
            "SELECT * FROM portfolio_holdings WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
        conn.commit()
    return _parse_row(row)


def get_holding(holding_id: int) -> HoldingRead | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM portfolio_holdings WHERE id = ?", (holding_id,)
        ).fetchone()
    return _parse_row(row) if row else None


def update_holding(holding_id: int, payload: HoldingUpdate) -> HoldingRead | None:
    current = get_holding(holding_id)
    if not current:
        return None

    updated = current.model_dump()
    patch = payload.model_dump(exclude_unset=True)
    if "ticker" in patch and patch["ticker"] is not None:
        patch["ticker"] = patch["ticker"].strip().upper()
    updated.update(patch)

    with get_conn() as conn:
        conn.execute(
            """
            UPDATE portfolio_holdings
            SET ticker = ?, quantity = ?, avg_cost = ?, notes = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                updated["ticker"],
                updated["quantity"],
                updated["avg_cost"],
                updated.get("notes"),
                holding_id,
            ),
        )
        row = conn.execute(
            "SELECT * FROM portfolio_holdings WHERE id = ?", (holding_id,)
        ).fetchone()
        conn.commit()
    return _parse_row(row)


def delete_holding(holding_id: int) -> bool:
    with get_conn() as conn:
        cursor = conn.execute(
            "DELETE FROM portfolio_holdings WHERE id = ?", (holding_id,)
        )
        conn.commit()
    return cursor.rowcount > 0
