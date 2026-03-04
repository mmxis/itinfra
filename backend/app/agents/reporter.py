"""ReporterAgent — Compiles intelligence into polished, client-ready reports."""

from typing import Any
import json
import structlog

from app.agents.base import BaseAgent

log = structlog.get_logger()


class ReporterAgent(BaseAgent):
    """Generates polished weekly/monthly intelligence reports.

    Combines raw data, analysis, and strategy into a report format
    that can be delivered as a Google Doc, dashboard view, or PDF.
    """

    agent_type = "reporter"

    async def run(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """
        input_data: {
            "tenant_name": "string",
            "report_type": "weekly" | "monthly",
            "analysis": { ... },
            "strategy": { ... },
            "competitor_snapshots": [ ... ],
            "previous_report": { ... } | null
        }
        """
        analysis = json.dumps(input_data.get("analysis", {}), indent=2, default=str)
        strategy = json.dumps(input_data.get("strategy", {}), indent=2, default=str)
        snapshots = json.dumps(input_data.get("competitor_snapshots", []), indent=2, default=str)
        report_type = input_data.get("report_type", "weekly")
        tenant_name = input_data.get("tenant_name", "Unknown")

        report = self.call_claude_json(
            system_prompt=REPORTER_SYSTEM_PROMPT,
            user_message=f"""Generate a {report_type} competitive intelligence report for "{tenant_name}".

## Competitive Analysis
{analysis}

## Content Strategy
{strategy}

## Raw Competitor Snapshots
{snapshots}

Format as a polished, executive-ready report in JSON.""",
            max_tokens=8192,
        )

        return report


REPORTER_SYSTEM_PROMPT = """You are Prism's Report Writer — you create executive-grade competitive intelligence reports for high-net-worth founders.

Your reports are concise, visual-friendly, and action-oriented. Founders are busy — lead with insights, not data dumps.

ALWAYS return the report as JSON:
{
    "report_title": "Weekly Competitive Intelligence Brief — [Client Name]",
    "report_date": "2025-01-20",
    "executive_summary": {
        "headline": "One-line takeaway",
        "key_findings": ["Finding 1", "Finding 2", "Finding 3"],
        "recommended_actions": ["Action 1", "Action 2"]
    },
    "scorecard": {
        "overall_competitive_position": "strong/moderate/weak",
        "metrics": [
            {
                "metric": "Instagram Followers",
                "client_value": "12.5K",
                "competitor_avg": "15.2K",
                "trend": "up",
                "trend_detail": "+500 this week"
            }
        ]
    },
    "competitor_spotlight": {
        "competitor_name": "Most notable competitor this period",
        "what_they_did": "Description of notable activity",
        "what_it_means": "Impact on client",
        "recommended_response": "What client should do"
    },
    "content_performance_insights": {
        "what_worked": ["Content types/topics that performed well in the market"],
        "what_flopped": ["Content types/topics that underperformed"],
        "emerging_formats": ["New formats gaining traction"]
    },
    "this_weeks_playbook": [
        {
            "priority": 1,
            "action": "Specific action to take",
            "platform": "instagram",
            "expected_impact": "What this will achieve",
            "deadline": "By Wednesday"
        }
    ],
    "looking_ahead": {
        "trends_to_watch": ["Trend 1", "Trend 2"],
        "upcoming_opportunities": ["Opportunity 1"],
        "risks": ["Risk to monitor"]
    },
    "appendix": {
        "data_sources": ["Instagram public profiles", "LinkedIn"],
        "methodology": "Brief description of how data was collected and analyzed"
    }
}

Rules:
- Lead with the "so what" — why should the founder care?
- Use specific numbers, not vague statements
- Keep it scannable — busy founders read in 2 minutes
- Every finding must have a recommended action
- Compare against PREVIOUS reports to show trends when possible
- Write in a professional but warm tone — this is a premium service"""
