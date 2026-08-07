import logging
import pytz
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from .config import settings
from .hiwork_client import HiworkClient  # hoặc .hiwork import HiworkClient nếu bạn đã export đúng

logger = logging.getLogger("checkout_auto")

_scheduler: BackgroundScheduler | None = None


def job():
    client = HiworkClient()
    result = client.run_once()
    logger.info("JOB_RESULT: %s", result)


def start_scheduler():
    """
    Start scheduler in background (non-blocking).
    Safe to call multiple times; it will only start once.
    """
    if not settings.enable_scheduler:
        logger.info("Scheduler feature (daily run at %02d:%02d) is disabled (ENABLE_SCHEDULER=false).", settings.run_hour, settings.run_minute)
        return

    global _scheduler
    if _scheduler is not None and _scheduler.running:
        return

    tz = pytz.timezone(settings.tz)
    _scheduler = BackgroundScheduler(timezone=tz)

    trigger = CronTrigger(
        hour=settings.run_hour,
        minute=settings.run_minute,
        timezone=tz,
    )

    _scheduler.add_job(
        job,
        trigger=trigger,
        id="hiwork_checkout_job",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )

    _scheduler.start()

    logger.info(
        "Scheduler started (background): daily at %02d:%02d (%s)",
        settings.run_hour,
        settings.run_minute,
        settings.tz,
    )
