"""Intelligence routes — trigger pipelines, view reports, get suggestions."""

from pydantic import BaseModel
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_db
from app.models.schemas import Report, ContentSuggestion, User
from app.services.auth import get_current_user
from app.agents.orchestrator import Orchestrator

router = APIRouter(prefix="/intelligence", tags=["intelligence"])


class RunPipelineRequest(BaseModel):
    report_type: str = "weekly"
    planning_days: int = 14


class ReportResponse(BaseModel):
    id: str
    title: str
    report_type: Optional[str]
    status: str
    summary: Optional[str]
    google_doc_url: Optional[str]
    created_at: str

    model_config = {"from_attributes": True}


class SuggestionResponse(BaseModel):
    id: str
    platform: str
    suggestion_type: Optional[str]
    title: str
    description: Optional[str]
    priority: Optional[str]
    status: str
    ai_reasoning: Optional[str]
    metadata: Optional[dict]

    model_config = {"from_attributes": True}


@router.post("/run")
async def run_pipeline(
    req: RunPipelineRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Trigger the full competitor intelligence pipeline.

    Runs scraping, analysis, strategy generation, and report creation.
    For admin/manager use — runs in the background.
    """
    if user.role not in ("admin", "manager"):
        raise HTTPException(status_code=403, detail="Only admins/managers can trigger pipelines")

    orchestrator = Orchestrator(db, str(user.tenant_id))

    # Run synchronously for now; move to Celery for production
    result = await orchestrator.run_full_pipeline(
        report_type=req.report_type,
        planning_days=req.planning_days,
    )

    return {
        "status": "completed",
        "report_id": result.get("report_id"),
        "message": "Pipeline completed successfully. Check reports for results.",
    }


@router.get("/reports", response_model=list[ReportResponse])
async def list_reports(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Report)
        .where(Report.tenant_id == user.tenant_id)
        .order_by(Report.created_at.desc())
        .limit(20)
    )
    reports = result.scalars().all()
    return [
        ReportResponse(
            id=str(r.id), title=r.title, report_type=r.report_type,
            status=r.status, summary=r.summary, google_doc_url=r.google_doc_url,
            created_at=r.created_at.isoformat(),
        )
        for r in reports
    ]


@router.get("/reports/{report_id}")
async def get_report(
    report_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    report = await db.get(Report, report_id)
    if not report or str(report.tenant_id) != str(user.tenant_id):
        raise HTTPException(status_code=404, detail="Report not found")

    return {
        "id": str(report.id),
        "title": report.title,
        "report_type": report.report_type,
        "status": report.status,
        "summary": report.summary,
        "full_content": report.full_content,
        "google_doc_url": report.google_doc_url,
        "created_at": report.created_at.isoformat(),
    }


@router.get("/suggestions", response_model=list[SuggestionResponse])
async def list_suggestions(
    status_filter: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = select(ContentSuggestion).where(
        ContentSuggestion.tenant_id == user.tenant_id
    )
    if status_filter:
        query = query.where(ContentSuggestion.status == status_filter)
    query = query.order_by(ContentSuggestion.created_at.desc()).limit(50)

    result = await db.execute(query)
    suggestions = result.scalars().all()
    return [
        SuggestionResponse(
            id=str(s.id), platform=s.platform, suggestion_type=s.suggestion_type,
            title=s.title, description=s.description, priority=s.priority,
            status=s.status, ai_reasoning=s.ai_reasoning, metadata=s.extra_data,
        )
        for s in suggestions
    ]


@router.patch("/suggestions/{suggestion_id}/status")
async def update_suggestion_status(
    suggestion_id: str,
    new_status: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    suggestion = await db.get(ContentSuggestion, suggestion_id)
    if not suggestion or str(suggestion.tenant_id) != str(user.tenant_id):
        raise HTTPException(status_code=404, detail="Suggestion not found")

    if new_status not in ("new", "accepted", "scheduled", "dismissed"):
        raise HTTPException(status_code=400, detail="Invalid status")

    suggestion.status = new_status
    await db.commit()
    return {"status": "updated"}
