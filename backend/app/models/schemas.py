"""SQLAlchemy models for the Prism platform."""

import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Text, DateTime, Boolean, Integer, Float,
    ForeignKey, JSON, Enum as SAEnum
)
from sqlalchemy import Uuid as UUID
from sqlalchemy.orm import relationship

from app.models.database import Base


class Tenant(Base):
    """Each client gets their own tenant for data isolation."""
    __tablename__ = "tenants"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True, nullable=False)
    logo_url = Column(String(500))
    is_active = Column(Boolean, default=True)
    plan = Column(String(50), default="starter")  # starter, growth, enterprise
    created_at = Column(DateTime, default=datetime.utcnow)

    users = relationship("User", back_populates="tenant")
    competitors = relationship("Competitor", back_populates="tenant")
    reports = relationship("Report", back_populates="tenant")


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String(36), ForeignKey("tenants.id"), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    role = Column(String(50), default="client")  # admin, manager, client
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    tenant = relationship("Tenant", back_populates="users")


class Competitor(Base):
    """A competitor being tracked for a specific tenant/client."""
    __tablename__ = "competitors"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String(36), ForeignKey("tenants.id"), nullable=False)
    name = Column(String(255), nullable=False)
    instagram_handle = Column(String(255))
    linkedin_url = Column(String(500))
    website_url = Column(String(500))
    notes = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    tenant = relationship("Tenant", back_populates="competitors")
    snapshots = relationship("CompetitorSnapshot", back_populates="competitor")


class CompetitorSnapshot(Base):
    """Point-in-time snapshot of a competitor's social media metrics."""
    __tablename__ = "competitor_snapshots"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    competitor_id = Column(String(36), ForeignKey("competitors.id"), nullable=False)
    platform = Column(String(50), nullable=False)  # instagram, linkedin
    captured_at = Column(DateTime, default=datetime.utcnow)

    # Metrics
    followers = Column(Integer)
    following = Column(Integer)
    posts_count = Column(Integer)
    avg_likes = Column(Float)
    avg_comments = Column(Float)
    engagement_rate = Column(Float)

    # Content analysis (populated by AI agent)
    top_posts = Column(JSON)  # List of top-performing posts
    content_themes = Column(JSON)  # Detected themes/topics
    posting_frequency = Column(JSON)  # Posts per day/week
    hashtag_strategy = Column(JSON)  # Most used hashtags

    # Raw data
    raw_data = Column(JSON)

    competitor = relationship("Competitor", back_populates="snapshots")


class ContentSuggestion(Base):
    """AI-generated content suggestions based on competitor gaps."""
    __tablename__ = "content_suggestions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String(36), ForeignKey("tenants.id"), nullable=False)
    platform = Column(String(50), nullable=False)
    suggestion_type = Column(String(50))  # post_idea, trend_alert, gap_opportunity
    title = Column(String(500), nullable=False)
    description = Column(Text)
    suggested_date = Column(DateTime)
    priority = Column(String(20), default="medium")  # low, medium, high, urgent
    status = Column(String(20), default="new")  # new, accepted, scheduled, dismissed
    ai_reasoning = Column(Text)  # Why the AI suggested this
    extra_data = Column("metadata", JSON)
    created_at = Column(DateTime, default=datetime.utcnow)


class Report(Base):
    """Generated competitor intelligence reports."""
    __tablename__ = "reports"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String(36), ForeignKey("tenants.id"), nullable=False)
    title = Column(String(500), nullable=False)
    report_type = Column(String(50))  # weekly, monthly, ad_hoc
    status = Column(String(20), default="generating")  # generating, ready, delivered, failed
    summary = Column(Text)
    full_content = Column(JSON)  # Structured report data
    google_doc_url = Column(String(500))  # Link to exported Google Doc
    google_sheet_url = Column(String(500))  # Link to data spreadsheet
    created_at = Column(DateTime, default=datetime.utcnow)
    delivered_at = Column(DateTime)

    tenant = relationship("Tenant", back_populates="reports")


class AgentRun(Base):
    """Tracks every AI agent execution for observability."""
    __tablename__ = "agent_runs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String(36), ForeignKey("tenants.id"))
    agent_type = Column(String(100), nullable=False)  # scraper, analyst, reporter, strategist
    status = Column(String(20), default="running")  # running, completed, failed
    input_data = Column(JSON)
    output_data = Column(JSON)
    tokens_used = Column(Integer, default=0)
    cost_usd = Column(Float, default=0.0)
    error_message = Column(Text)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
