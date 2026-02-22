from __future__ import annotations

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from ..config import Settings
from .digest import build_digest
from .emailer import send_digest_email
from .intelligence import build_dashboard

_scheduler: BackgroundScheduler | None = None


def start_scheduler(settings: Settings) -> None:
    global _scheduler
    if _scheduler or not settings.daily_digest_enabled:
        return

    hour, minute = 8, 0
    try:
        h_str, m_str = settings.daily_digest_time.split(":", 1)
        hour, minute = int(h_str), int(m_str)
    except Exception:
        hour, minute = 8, 0

    scheduler = BackgroundScheduler(timezone=settings.daily_digest_timezone)

    def _job():
        dashboard = build_dashboard()
        digest = build_digest(dashboard, timezone=settings.daily_digest_timezone)
        send_digest_email(settings, None, digest)

    scheduler.add_job(
        _job,
        trigger=CronTrigger(hour=hour, minute=minute, timezone=settings.daily_digest_timezone),
        id="daily-stock-digest",
        replace_existing=True,
        coalesce=True,
    )
    scheduler.start()
    _scheduler = scheduler


def stop_scheduler() -> None:
    global _scheduler
    if _scheduler:
        _scheduler.shutdown(wait=False)
        _scheduler = None
