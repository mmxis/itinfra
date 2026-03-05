"""Scheduled tasks — automated competitor scanning and report generation."""

import asyncio
import structlog
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import select

from app.config import settings
from app.models.database import async_session
from app.models.schemas import Tenant
from app.agents.orchestrator import Orchestrator

log = structlog.get_logger()

scheduler = AsyncIOScheduler()


async def run_scheduled_scan():
    """Run competitor intelligence pipeline for all active tenants."""
    log.info("scheduler.scan.start")

    async with async_session() as db:
        result = await db.execute(
            select(Tenant).where(Tenant.is_active == True)
        )
        tenants = result.scalars().all()

        for tenant in tenants:
            try:
                log.info("scheduler.scan.tenant", tenant=tenant.name)
                orchestrator = Orchestrator(db, str(tenant.id))
                await orchestrator.run_full_pipeline(report_type="weekly")
            except Exception as e:
                log.error("scheduler.scan.error", tenant=tenant.name, error=str(e))

    log.info("scheduler.scan.complete", tenant_count=len(tenants))


def start_scheduler():
    """Configure and start the APScheduler.

    Runs competitor scans on the configured schedule.
    Default: every day at 6:00 AM UTC.
    """
    day_map = {
        "monday": "mon", "tuesday": "tue", "wednesday": "wed",
        "thursday": "thu", "friday": "fri", "saturday": "sat", "sunday": "sun",
    }
    report_day = day_map.get(settings.report_generation_day.lower(), "mon")

    # Daily competitor data collection
    scheduler.add_job(
        run_scheduled_scan,
        CronTrigger(hour=6, minute=0),
        id="daily_scan",
        name="Daily competitor scan",
        replace_existing=True,
    )

    scheduler.start()
    log.info("scheduler.started", report_day=report_day)
