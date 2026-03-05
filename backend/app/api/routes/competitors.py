"""Competitor management routes — CRUD and snapshot viewing."""

import uuid
from pydantic import BaseModel
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_db
from app.models.schemas import Competitor, CompetitorSnapshot, User
from app.services.auth import get_current_user

router = APIRouter(prefix="/competitors", tags=["competitors"])


class CompetitorCreate(BaseModel):
    name: str
    instagram_handle: Optional[str] = None
    linkedin_url: Optional[str] = None
    website_url: Optional[str] = None
    notes: Optional[str] = None


class CompetitorResponse(BaseModel):
    id: str
    name: str
    instagram_handle: Optional[str]
    linkedin_url: Optional[str]
    website_url: Optional[str]
    is_active: bool

    model_config = {"from_attributes": True}


class SnapshotResponse(BaseModel):
    id: str
    platform: str
    captured_at: str
    followers: Optional[int]
    engagement_rate: Optional[float]
    content_themes: Optional[list]

    model_config = {"from_attributes": True}


@router.get("/", response_model=list[CompetitorResponse])
async def list_competitors(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Competitor)
        .where(Competitor.tenant_id == user.tenant_id)
        .order_by(Competitor.name)
    )
    competitors = result.scalars().all()
    return [
        CompetitorResponse(
            id=str(c.id), name=c.name, instagram_handle=c.instagram_handle,
            linkedin_url=c.linkedin_url, website_url=c.website_url, is_active=c.is_active,
        )
        for c in competitors
    ]


@router.post("/", response_model=CompetitorResponse)
async def add_competitor(
    req: CompetitorCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    comp = Competitor(
        id=uuid.uuid4(),
        tenant_id=user.tenant_id,
        name=req.name,
        instagram_handle=req.instagram_handle,
        linkedin_url=req.linkedin_url,
        website_url=req.website_url,
        notes=req.notes,
    )
    db.add(comp)
    await db.commit()
    return CompetitorResponse(
        id=str(comp.id), name=comp.name, instagram_handle=comp.instagram_handle,
        linkedin_url=comp.linkedin_url, website_url=comp.website_url, is_active=comp.is_active,
    )


@router.get("/{competitor_id}/snapshots", response_model=list[SnapshotResponse])
async def get_snapshots(
    competitor_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    # Verify competitor belongs to user's tenant
    comp = await db.get(Competitor, competitor_id)
    if not comp or str(comp.tenant_id) != str(user.tenant_id):
        raise HTTPException(status_code=404, detail="Competitor not found")

    result = await db.execute(
        select(CompetitorSnapshot)
        .where(CompetitorSnapshot.competitor_id == competitor_id)
        .order_by(CompetitorSnapshot.captured_at.desc())
        .limit(50)
    )
    snaps = result.scalars().all()
    return [
        SnapshotResponse(
            id=str(s.id), platform=s.platform, captured_at=s.captured_at.isoformat(),
            followers=s.followers, engagement_rate=s.engagement_rate,
            content_themes=s.content_themes,
        )
        for s in snaps
    ]


@router.delete("/{competitor_id}")
async def remove_competitor(
    competitor_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    comp = await db.get(Competitor, competitor_id)
    if not comp or str(comp.tenant_id) != str(user.tenant_id):
        raise HTTPException(status_code=404, detail="Competitor not found")
    comp.is_active = False
    await db.commit()
    return {"status": "removed"}
