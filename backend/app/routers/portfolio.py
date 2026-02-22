from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from .. import crud
from ..schemas import HoldingCreate, HoldingRead, HoldingUpdate

router = APIRouter(prefix="/portfolio", tags=["portfolio"])


@router.get("", response_model=list[HoldingRead])
def list_portfolio() -> list[HoldingRead]:
    return crud.list_holdings()


@router.post("", response_model=HoldingRead, status_code=status.HTTP_201_CREATED)
def add_holding(payload: HoldingCreate) -> HoldingRead:
    return crud.create_holding(payload)


@router.put("/{holding_id}", response_model=HoldingRead)
def edit_holding(holding_id: int, payload: HoldingUpdate) -> HoldingRead:
    item = crud.update_holding(holding_id, payload)
    if not item:
        raise HTTPException(status_code=404, detail="Holding not found")
    return item


@router.delete("/{holding_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_holding(holding_id: int) -> None:
    deleted = crud.delete_holding(holding_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Holding not found")
