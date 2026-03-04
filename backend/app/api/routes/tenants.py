"""Tenant management routes — admin-only CRUD for client organizations."""

import uuid
from pydantic import BaseModel
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_db
from app.models.schemas import Tenant, User
from app.services.auth import require_admin

router = APIRouter(prefix="/tenants", tags=["tenants"])


class TenantCreate(BaseModel):
    name: str
    slug: str
    logo_url: Optional[str] = None
    plan: str = "starter"


class TenantResponse(BaseModel):
    id: str
    name: str
    slug: str
    plan: str
    is_active: bool

    model_config = {"from_attributes": True}


@router.get("/", response_model=list[TenantResponse])
async def list_tenants(
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    result = await db.execute(select(Tenant).order_by(Tenant.created_at.desc()))
    tenants = result.scalars().all()
    return [
        TenantResponse(id=str(t.id), name=t.name, slug=t.slug, plan=t.plan, is_active=t.is_active)
        for t in tenants
    ]


@router.post("/", response_model=TenantResponse)
async def create_tenant(
    req: TenantCreate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    existing = await db.execute(select(Tenant).where(Tenant.slug == req.slug))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Slug already taken")

    tenant = Tenant(id=uuid.uuid4(), name=req.name, slug=req.slug, logo_url=req.logo_url, plan=req.plan)
    db.add(tenant)
    await db.commit()

    return TenantResponse(id=str(tenant.id), name=tenant.name, slug=tenant.slug, plan=tenant.plan, is_active=tenant.is_active)
