"""OrchestratorAgent — Coordinates the full intelligence pipeline.

Pipeline:  Scrape → Analyze → Strategize → Report → Deliver
"""

import uuid
from typing import Any
from datetime import datetime

import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.scraper import ScraperAgent
from app.agents.analyst import AnalystAgent
from app.agents.strategist import StrategistAgent
from app.agents.reporter import ReporterAgent
from app.models.schemas import (
    Tenant, Competitor, CompetitorSnapshot, ContentSuggestion, Report,
)

log = structlog.get_logger()


class Orchestrator:
    """Runs the full competitor intelligence pipeline for a tenant.

    Steps:
    1. Scrape all competitors' social profiles
    2. Analyze patterns and gaps
    3. Generate content strategy
    4. Compile report
    5. Store results and trigger delivery
    """

    def __init__(self, db: AsyncSession, tenant_id: str):
        self.db = db
        self.tenant_id = tenant_id

    async def run_full_pipeline(
        self,
        report_type: str = "weekly",
        planning_days: int = 14,
    ) -> dict[str, Any]:
        """Execute the complete intelligence pipeline."""
        log.info("orchestrator.pipeline.start", tenant_id=self.tenant_id)

        # Load tenant and competitors
        tenant = await self.db.get(Tenant, self.tenant_id)
        if not tenant:
            raise ValueError(f"Tenant {self.tenant_id} not found")

        result = await self.db.execute(
            select(Competitor).where(
                Competitor.tenant_id == self.tenant_id,
                Competitor.is_active == True,
            )
        )
        competitors = result.scalars().all()

        if not competitors:
            log.warning("orchestrator.no_competitors", tenant_id=self.tenant_id)
            return {"status": "skipped", "reason": "No competitors configured"}

        # ── Step 1: Scrape ──────────────────────────────────────────────
        log.info("orchestrator.step", step="scrape", competitor_count=len(competitors))
        scraper = ScraperAgent(self.db, self.tenant_id)
        scraped_data = []

        for comp in competitors:
            data = await scraper.execute({
                "competitor_id": str(comp.id),
                "competitor_name": comp.name,
                "instagram_handle": comp.instagram_handle,
                "linkedin_url": comp.linkedin_url,
            })
            scraped_data.append(data)

            # Persist snapshot
            for platform, platform_data in data.get("platforms", {}).items():
                metrics = platform_data.get("metrics", {})
                snapshot = CompetitorSnapshot(
                    id=uuid.uuid4(),
                    competitor_id=comp.id,
                    platform=platform,
                    followers=metrics.get("followers"),
                    posts_count=metrics.get("posts_count"),
                    engagement_rate=metrics.get("engagement_rate"),
                    avg_likes=metrics.get("avg_likes"),
                    avg_comments=metrics.get("avg_comments"),
                    content_themes=metrics.get("content_themes"),
                    hashtag_strategy=metrics.get("hashtag_strategy"),
                    raw_data=platform_data,
                )
                self.db.add(snapshot)

        await self.db.commit()

        # ── Step 2: Analyze ─────────────────────────────────────────────
        log.info("orchestrator.step", step="analyze")
        analyst = AnalystAgent(self.db, self.tenant_id)
        analysis = await analyst.execute({
            "tenant_name": tenant.name,
            "client_profile": {},  # TODO: populate with client's own metrics
            "competitors": scraped_data,
            "previous_analysis": None,  # TODO: load last analysis
        })

        # ── Step 3: Strategize ──────────────────────────────────────────
        log.info("orchestrator.step", step="strategize")
        strategist = StrategistAgent(self.db, self.tenant_id)
        strategy = await strategist.execute({
            "tenant_name": tenant.name,
            "analysis": analysis,
            "client_context": {
                "industry": "founder / personal brand",
                "brand_voice": "confident, authentic, data-driven",
                "goals": ["grow authority", "increase engagement", "attract partnerships"],
            },
            "planning_horizon_days": planning_days,
        })

        # Persist content suggestions
        for item in strategy.get("content_calendar", []):
            suggestion = ContentSuggestion(
                id=uuid.uuid4(),
                tenant_id=self.tenant_id,
                platform=item.get("platform", "instagram"),
                suggestion_type="post_idea",
                title=item.get("title", "Untitled"),
                description=item.get("hook", ""),
                priority=item.get("estimated_engagement", "medium"),
                ai_reasoning=item.get("competitor_gap", ""),
                extra_data=item,
            )
            self.db.add(suggestion)

        await self.db.commit()

        # ── Step 4: Generate Report ─────────────────────────────────────
        log.info("orchestrator.step", step="report")
        reporter = ReporterAgent(self.db, self.tenant_id)
        report_data = await reporter.execute({
            "tenant_name": tenant.name,
            "report_type": report_type,
            "analysis": analysis,
            "strategy": strategy,
            "competitor_snapshots": scraped_data,
            "previous_report": None,  # TODO: load last report
        })

        # Persist report
        report = Report(
            id=uuid.uuid4(),
            tenant_id=self.tenant_id,
            title=report_data.get("report_title", f"{report_type.title()} Report"),
            report_type=report_type,
            status="ready",
            summary=report_data.get("executive_summary", {}).get("headline", ""),
            full_content=report_data,
        )
        self.db.add(report)
        await self.db.commit()

        log.info("orchestrator.pipeline.complete", tenant_id=self.tenant_id, report_id=str(report.id))

        return {
            "status": "completed",
            "report_id": str(report.id),
            "analysis": analysis,
            "strategy": strategy,
            "report": report_data,
        }
