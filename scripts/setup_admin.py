#!/usr/bin/env python3
"""Setup script — creates the first admin tenant and user.

Usage:
    python scripts/setup_admin.py

This is meant to run once after initial deployment.
"""

import asyncio
import uuid
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.models.database import engine, async_session, Base
from app.models.schemas import Tenant, User
from app.services.auth import hash_password


async def setup():
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Database tables created.")

    async with async_session() as db:
        # Create admin tenant
        tenant = Tenant(
            id=str(uuid.uuid4()),
            name="Admin Agency",
            slug="admin",
            plan="enterprise",
        )
        db.add(tenant)

        # Create admin user
        admin = User(
            id=str(uuid.uuid4()),
            tenant_id=tenant.id,
            email="admin@prism.local",
            hashed_password=hash_password("changeme123"),
            full_name="Prism Admin",
            role="admin",
        )
        db.add(admin)
        await db.commit()

        print(f"\nAdmin tenant created: {tenant.name} (slug: {tenant.slug})")
        print(f"Admin user created:   {admin.email}")
        print(f"Password:             changeme123")
        print(f"\nChange the password immediately after first login!")


if __name__ == "__main__":
    asyncio.run(setup())
