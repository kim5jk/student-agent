"""
Scheduler -- APScheduler integration for proactive check-ins.

Runs as a background task within the FastAPI process.
No separate worker needed (unlike Celery).
"""

from __future__ import annotations
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from agents.checkin_agent import run_checkin_cycle

logger = logging.getLogger(__name__)

_scheduler: AsyncIOScheduler | None = None


def get_scheduler() -> AsyncIOScheduler:
    global _scheduler
    if _scheduler is None:
        _scheduler = AsyncIOScheduler()
    return _scheduler


def start_scheduler() -> None:
    """Initialize and start the background scheduler."""
    scheduler = get_scheduler()

    # Run check-in cycle every 15 minutes.
    # The cycle itself checks per-user preferences to decide who
    # actually gets a message, so running frequently is safe.
    scheduler.add_job(
        _run_checkin_wrapper,
        trigger=IntervalTrigger(minutes=15),
        id="checkin_cycle",
        name="Proactive Check-in Cycle",
        replace_existing=True,
    )

    scheduler.start()
    logger.info("Scheduler started -- check-in cycle every 15 minutes")


async def _run_checkin_wrapper() -> None:
    """Wrapper that logs results from the check-in cycle."""
    try:
        results = await run_checkin_cycle()
        sent = sum(1 for r in results if r["status"] == "sent")
        errors = sum(1 for r in results if r["status"] == "error")
        if sent or errors:
            logger.info(f"Check-in cycle: {sent} sent, {errors} errors")
    except Exception as e:
        logger.error(f"Check-in cycle failed: {e}", exc_info=True)


def shutdown_scheduler() -> None:
    """Gracefully shut down the scheduler."""
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("Scheduler shut down")
    _scheduler = None
