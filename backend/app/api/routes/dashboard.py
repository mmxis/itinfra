"""Dashboard routes — aggregated data for the client-facing dashboard."""

from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_db
from app.models.schemas import (
    Competitor, CompetitorSnapshot, ContentSuggestion, Report, AgentRun, User,
)
from app.services.auth import get_current_user

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/overview")
async def dashboard_overview(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Main dashboard overview — key metrics at a glance."""
    tenant_id = user.tenant_id

    # Competitor count
    comp_count = await db.execute(
        select(func.count(Competitor.id)).where(
            Competitor.tenant_id == tenant_id, Competitor.is_active == True
        )
    )

    # Latest report
    latest_report = await db.execute(
        select(Report)
        .where(Report.tenant_id == tenant_id, Report.status == "ready")
        .order_by(Report.created_at.desc())
        .limit(1)
    )
    report = latest_report.scalar_one_or_none()

    # Pending suggestions
    suggestions_count = await db.execute(
        select(func.count(ContentSuggestion.id)).where(
            ContentSuggestion.tenant_id == tenant_id,
            ContentSuggestion.status == "new",
        )
    )

    # Recent agent runs
    runs = await db.execute(
        select(AgentRun)
        .where(AgentRun.tenant_id == tenant_id)
        .order_by(AgentRun.started_at.desc())
        .limit(5)
    )
    recent_runs = runs.scalars().all()

    return {
        "competitors_tracked": comp_count.scalar() or 0,
        "pending_suggestions": suggestions_count.scalar() or 0,
        "latest_report": {
            "id": str(report.id) if report else None,
            "title": report.title if report else None,
            "summary": report.summary if report else None,
            "created_at": report.created_at.isoformat() if report else None,
        },
        "recent_activity": [
            {
                "agent": r.agent_type,
                "status": r.status,
                "started_at": r.started_at.isoformat() if r.started_at else None,
            }
            for r in recent_runs
        ],
    }


@router.get("/competitor-trends")
async def competitor_trends(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Follower/engagement trends over time for all tracked competitors."""
    result = await db.execute(
        select(Competitor).where(
            Competitor.tenant_id == user.tenant_id, Competitor.is_active == True
        )
    )
    competitors = result.scalars().all()

    trends = {}
    for comp in competitors:
        snaps = await db.execute(
            select(CompetitorSnapshot)
            .where(CompetitorSnapshot.competitor_id == comp.id)
            .order_by(CompetitorSnapshot.captured_at.asc())
        )
        snapshots = snaps.scalars().all()
        trends[comp.name] = [
            {
                "date": s.captured_at.isoformat(),
                "platform": s.platform,
                "followers": s.followers,
                "engagement_rate": s.engagement_rate,
            }
            for s in snapshots
        ]

    return trends
