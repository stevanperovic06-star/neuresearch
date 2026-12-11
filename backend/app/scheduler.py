import logging
from apscheduler.schedulers.background import BackgroundScheduler

from .config import settings
from .collector.run import collect_disease

log = logging.getLogger("neuresearch.sched")


def start_scheduler() -> BackgroundScheduler:
    sched = BackgroundScheduler(timezone="Europe/Podgorica")
    sched.add_job(
        collect_disease,
        trigger="cron",
        hour=settings.COLLECT_HOUR,
        minute=0,
        id="daily_collect",
        replace_existing=True,
    )
    sched.start()
    log.info("Scheduler pokrenut, dnevno u %02d:00", settings.COLLECT_HOUR)
    return sched
