#!/usr/bin/env python3
"""Seed demo data — creates a sample client tenant with competitors.

Usage:
    python scripts/seed_demo.py

Creates a demo client "Acme Founder" with 3 competitors to test the pipeline.
"""

import asyncio
import uuid
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.models.database import async_session
from app.models.schemas import Tenant, User, Competitor
from app.services.auth import hash_password


async def seed():
    async with async_session() as db:
        # Create demo tenant
        tenant = Tenant(
            id=str(uuid.uuid4()),
            name="Acme Founder",
            slug="acme",
            plan="growth",
        )
        db.add(tenant)

        # Create demo user
        user = User(
            id=str(uuid.uuid4()),
            tenant_id=tenant.id,
            email="founder@acme.com",
            hashed_password=hash_password("demo123"),
            full_name="Demo Founder",
            role="manager",
        )
        db.add(user)

        # Add competitors
        competitors = [
            Competitor(
                id=str(uuid.uuid4()),
                tenant_id=tenant.id,
                name="Gary Vaynerchuk",
                instagram_handle="garyvee",
                linkedin_url="https://linkedin.com/in/garyvaynerchuk",
            ),
            Competitor(
                id=str(uuid.uuid4()),
                tenant_id=tenant.id,
                name="Alex Hormozi",
                instagram_handle="hormozi",
                linkedin_url="https://linkedin.com/in/alexhormozi",
            ),
            Competitor(
                id=str(uuid.uuid4()),
                tenant_id=tenant.id,
                name="Steven Bartlett",
                instagram_handle="stevenbartlett",
                linkedin_url="https://linkedin.com/in/stevenbartlett",
            ),
        ]
        for c in competitors:
            db.add(c)

        await db.commit()

        print(f"Demo tenant created: {tenant.name} (slug: {tenant.slug})")
        print(f"Demo user: {user.email} / demo123")
        print(f"Competitors added: {len(competitors)}")
        print(f"\nLog in as the demo user and run an intelligence scan!")


if __name__ == "__main__":
    asyncio.run(seed())
