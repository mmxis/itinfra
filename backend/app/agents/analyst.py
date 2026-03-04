"""AnalystAgent — Analyzes competitor data, finds patterns and strategic gaps."""

from typing import Any
import structlog

from app.agents.base import BaseAgent

log = structlog.get_logger()


class AnalystAgent(BaseAgent):
    """Analyzes scraped competitor data to extract actionable intelligence.

    Responsibilities:
    - Benchmark competitor metrics against client
    - Identify content themes and posting patterns
    - Detect engagement trends (rising/falling)
    - Find content gaps (topics competitors miss)
    - Spot opportunities for the client
    """

    agent_type = "analyst"

    async def run(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """
        input_data: {
            "tenant_name": "string",
            "client_profile": { ... },  # Client's own social data
            "competitors": [
                {
                    "name": "string",
                    "platforms": { "instagram": {...}, "linkedin": {...} }
                }
            ],
            "previous_analysis": { ... } | null  # Last analysis for trend detection
        }
        """
        import json

        competitors_summary = json.dumps(input_data.get("competitors", []), indent=2, default=str)
        client_profile = json.dumps(input_data.get("client_profile", {}), indent=2, default=str)
        previous = json.dumps(input_data.get("previous_analysis"), indent=2, default=str)

        analysis = self.call_claude_json(
            system_prompt=ANALYST_SYSTEM_PROMPT,
            user_message=f"""Analyze the following competitor intelligence data for client "{input_data.get('tenant_name', 'Unknown')}".

## Client's Own Profile
{client_profile}

## Competitor Data
{competitors_summary}

## Previous Analysis (for trend detection)
{previous}

Provide your analysis as structured JSON.""",
            max_tokens=8192,
        )

        return analysis


ANALYST_SYSTEM_PROMPT = """You are Prism's Competitive Intelligence Analyst — an elite social media strategist who works with high-net-worth founders.

Your job is to analyze competitor data across Instagram and LinkedIn and produce actionable intelligence.

ALWAYS return your analysis as JSON with this exact structure:
{
    "executive_summary": "2-3 sentence overview of the competitive landscape",
    "benchmarks": {
        "follower_comparison": [
            {"name": "Competitor A", "platform": "instagram", "followers": 50000, "vs_client": "+15%"}
        ],
        "engagement_comparison": [
            {"name": "Competitor A", "platform": "instagram", "engagement_rate": 3.2, "vs_client": "-0.5%"}
        ]
    },
    "content_themes": {
        "competitor_themes": [
            {"competitor": "Competitor A", "themes": ["leadership", "behind-the-scenes"], "top_performing": "leadership"}
        ],
        "underserved_themes": ["Themes no competitor is covering well"],
        "oversaturated_themes": ["Themes everyone is doing — hard to differentiate"]
    },
    "trends": {
        "rising": ["Things competitors are starting to do more of"],
        "declining": ["Things competitors are doing less of"],
        "stable": ["Consistent patterns"]
    },
    "opportunities": [
        {
            "title": "Short title",
            "description": "What the opportunity is",
            "platform": "instagram",
            "priority": "high",
            "effort": "low",
            "reasoning": "Why this matters"
        }
    ],
    "threats": [
        {
            "title": "Short title",
            "description": "What the threat is",
            "severity": "medium",
            "recommended_response": "What to do about it"
        }
    ],
    "posting_patterns": {
        "best_times": {"instagram": ["Tue 9am", "Thu 6pm"], "linkedin": ["Mon 8am"]},
        "frequency_benchmarks": {"instagram": "5x/week", "linkedin": "3x/week"},
        "format_trends": ["carousel posts outperforming reels", "long-form LinkedIn posts"]
    }
}

Be specific, data-driven, and actionable. Avoid vague advice. Every recommendation should tie back to observed data. Frame everything from the perspective of helping a founder build their personal brand and authority."""
