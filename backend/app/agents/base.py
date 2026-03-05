"""Base agent class with Claude API integration and observability."""

import uuid
import time
import structlog
from datetime import datetime
from abc import ABC, abstractmethod
from typing import Any

import anthropic
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.schemas import AgentRun

log = structlog.get_logger()


class BaseAgent(ABC):
    """Base class for all Prism AI agents."""

    agent_type: str = "base"

    def __init__(self, db: AsyncSession, tenant_id: str | None = None):
        self.db = db
        self.tenant_id = tenant_id
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.anthropic_model
        self.run_id: str | None = None

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Run the agent with full observability tracking."""
        run = AgentRun(
            id=uuid.uuid4(),
            tenant_id=self.tenant_id,
            agent_type=self.agent_type,
            status="running",
            input_data=input_data,
            started_at=datetime.utcnow(),
        )
        self.db.add(run)
        await self.db.commit()
        self.run_id = str(run.id)

        log.info("agent.started", agent=self.agent_type, run_id=self.run_id)
        start = time.time()

        try:
            result = await self.run(input_data)
            run.status = "completed"
            run.output_data = result
            run.completed_at = datetime.utcnow()
            log.info(
                "agent.completed",
                agent=self.agent_type,
                run_id=self.run_id,
                duration=round(time.time() - start, 2),
            )
        except Exception as e:
            run.status = "failed"
            run.error_message = str(e)
            run.completed_at = datetime.utcnow()
            log.error("agent.failed", agent=self.agent_type, run_id=self.run_id, error=str(e))
            raise
        finally:
            await self.db.commit()

        return result

    @abstractmethod
    async def run(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Override in subclasses with the actual agent logic."""
        ...

    def call_claude(
        self,
        system_prompt: str,
        user_message: str,
        max_tokens: int = 4096,
        temperature: float = 0.3,
    ) -> str:
        """Make a Claude API call with the agent's configuration."""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )
        return response.content[0].text

    def call_claude_json(
        self,
        system_prompt: str,
        user_message: str,
        max_tokens: int = 4096,
    ) -> dict:
        """Call Claude and parse the response as JSON."""
        import json

        system_prompt += (
            "\n\nIMPORTANT: Respond ONLY with valid JSON. "
            "No markdown, no code fences, no explanation."
        )
        raw = self.call_claude(system_prompt, user_message, max_tokens, temperature=0.1)
        # Strip any accidental markdown fences
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1]
        if raw.endswith("```"):
            raw = raw.rsplit("```", 1)[0]
        return json.loads(raw.strip())
