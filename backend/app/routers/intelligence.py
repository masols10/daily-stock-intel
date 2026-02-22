from __future__ import annotations

from fastapi import APIRouter, Depends

from ..config import Settings, get_settings
from ..schemas import DashboardResponse, DigestPreview, DigestRequest, DigestSendResult
from ..services.digest import build_digest
from ..services.emailer import send_digest_email
from ..services.intelligence import build_dashboard

router = APIRouter(prefix="/intelligence", tags=["intelligence"])


@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard() -> DashboardResponse:
    return build_dashboard()


@router.post("/digest/preview", response_model=DigestPreview)
def preview_digest(settings: Settings = Depends(get_settings)) -> DigestPreview:
    dashboard = build_dashboard()
    return build_digest(dashboard, timezone=settings.daily_digest_timezone)


@router.post("/digest/send", response_model=DigestSendResult)
def send_digest(payload: DigestRequest, settings: Settings = Depends(get_settings)) -> DigestSendResult:
    dashboard = build_dashboard()
    digest = build_digest(dashboard, timezone=settings.daily_digest_timezone)
    return send_digest_email(settings, payload.recipient_email, digest)
