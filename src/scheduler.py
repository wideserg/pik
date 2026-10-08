"""Background price update scheduler using APScheduler."""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Callable

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

logger = logging.getLogger(__name__)


class PriceRefreshScheduler:
    """Manages scheduled price refreshes."""

    def __init__(self, on_refresh: Callable[[], None]) -> None:
        """
        Initialize the scheduler.

        Args:
            on_refresh: Callback function to call when refresh is triggered.
        """
        self.on_refresh = on_refresh
        self.scheduler = BackgroundScheduler()
        self._setup_jobs()

    def _setup_jobs(self) -> None:
        """Setup scheduled refresh jobs."""
        # Daily refresh at 08:00
        self.scheduler.add_job(
            self._refresh_job,
            trigger=CronTrigger(hour=8, minute=0),
            id="daily_refresh",
            name="Daily price refresh at 08:00",
            replace_existing=True,
        )
        logger.info("Scheduled daily refresh at 08:00")

    def _refresh_job(self) -> None:
        """Execute the refresh job."""
        logger.info(f"[{datetime.now().isoformat()}] Triggering scheduled price refresh")
        try:
            self.on_refresh()
        except Exception as exc:
            logger.error(f"Scheduled refresh failed: {exc}", exc_info=True)

    def start(self) -> None:
        """Start the scheduler."""
        if not self.scheduler.running:
            self.scheduler.start()
            logger.info("Price refresh scheduler started")

    def stop(self) -> None:
        """Stop the scheduler."""
        if self.scheduler.running:
            self.scheduler.shutdown(wait=False)
            logger.info("Price refresh scheduler stopped")

    def trigger_now(self) -> None:
        """Trigger a refresh immediately (separate from scheduled jobs)."""
        self._refresh_job()
