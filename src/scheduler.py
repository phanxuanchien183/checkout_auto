from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz
import logging

from .config import settings
from .hiwork_client import HiworkClient

logger = logging.getLogger("checkout_auto")


def job():
    client = HiworkClient()
    result = client.run_once()
    logger.info("JOB_RESULT: %s", result)


def start_scheduler():
    tz = pytz.timezone(settings.tz)
    sched = BlockingScheduler(timezone=tz)

    trigger = CronTrigger(hour=settings.run_hour, minute=settings.run_minute, timezone=tz)
    sched.add_job(
        job,
        trigger,
        id="hiwork_checkout_job",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )

    logger.info(
        "Scheduler started: daily at %02d:%02d (%s)",
        settings.run_hour,
        settings.run_minute,
        settings.tz,
    )
    sched.start()


