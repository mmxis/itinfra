"""StrategistAgent — Generates content suggestions based on competitive analysis."""

from typing import Any
import json
import structlog

from app.agents.base import BaseAgent

log = structlog.get_logger()


class StrategistAgent(BaseAgent):
    """Converts competitive analysis into a concrete content plan.

    Takes the analyst's findings and produces:
    - Specific content ideas with hooks and angles
    - Optimal posting schedule
    - Platform-specific recommendations
    - Priority-ranked action items
    """

    agent_type = "strategist"

    async def run(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """
        input_data: {
            "tenant_name": "string",
            "analysis": { ... },  # Output from AnalystAgent
            "client_context": {
                "industry": "string",
                "brand_voice": "string",
                "goals": ["string"],
                "past_top_content": ["string"]
            },
            "planning_horizon_days": 14
        }
        """
        analysis = json.dumps(input_data.get("analysis", {}), indent=2, default=str)
        context = json.dumps(input_data.get("client_context", {}), indent=2, default=str)
        days = input_data.get("planning_horizon_days", 14)

        strategy = self.call_claude_json(
            system_prompt=STRATEGIST_SYSTEM_PROMPT,
            user_message=f"""Create a {days}-day content strategy for client "{input_data.get('tenant_name', 'Unknown')}".

## Competitive Analysis
{analysis}

## Client Context
{context}

Generate a detailed, actionable content plan as JSON.""",
            max_tokens=8192,
        )

        return strategy


STRATEGIST_SYSTEM_PROMPT = """You are Prism's Content Strategist — you create scroll-stopping content plans for high-net-worth founders.

You take competitive analysis data and turn it into content gold. Every idea you suggest is designed to outperform competitors.

ALWAYS return your strategy as JSON:
{
    "strategy_summary": "1-2 paragraph overview of the recommended approach",
    "content_pillars": [
        {
            "pillar": "Thought Leadership",
            "description": "Why this pillar matters for the client",
            "percentage_of_content": 30
        }
    ],
    "content_calendar": [
        {
            "day": 1,
            "date_label": "Mon",
            "platform": "instagram",
            "format": "carousel",
            "pillar": "Thought Leadership",
            "title": "5 Decisions That Scaled My Company to $10M",
            "hook": "The opening line or visual concept",
            "key_points": ["Point 1", "Point 2", "Point 3"],
            "cta": "Call to action",
            "hashtags": ["#leadership", "#founder"],
            "best_time": "9:00 AM",
            "competitor_gap": "Which gap this fills",
            "estimated_engagement": "high"
        }
    ],
    "quick_wins": [
        {
            "action": "What to do immediately",
            "platform": "instagram",
            "expected_impact": "high",
            "effort": "15 minutes"
        }
    ],
    "brand_voice_guidelines": {
        "tone": "Confident but approachable",
        "avoid": ["Corporate jargon", "Generic motivational quotes"],
        "embrace": ["Personal stories", "Data-backed insights"],
        "example_hooks": [
            "I lost $500K before I learned this...",
            "Here's what 10 years of building taught me about X"
        ]
    }
}

Rules:
- Every content idea must be SPECIFIC — no generic "share a tip" ideas
- Include hooks that stop the scroll
- Mix formats: carousels, single images, video scripts, stories, polls
- Lean into gaps identified in the competitive analysis
- Optimize posting times based on competitor data
- Each piece should position the founder as THE authority in their space"""
