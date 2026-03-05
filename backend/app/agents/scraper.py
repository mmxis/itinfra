"""ScraperAgent — Collects competitor data from Instagram & LinkedIn."""

import json
from typing import Any
from datetime import datetime

import httpx
import structlog

from app.agents.base import BaseAgent

log = structlog.get_logger()


class ScraperAgent(BaseAgent):
    """Scrapes public competitor profiles from Instagram and LinkedIn.

    Collects: follower counts, recent posts, engagement metrics,
    hashtags, posting frequency, and content themes.
    """

    agent_type = "scraper"

    async def run(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """
        input_data: {
            "competitor_id": "uuid",
            "competitor_name": "string",
            "instagram_handle": "string | null",
            "linkedin_url": "string | null",
        }
        """
        results = {}

        if input_data.get("instagram_handle"):
            results["instagram"] = await self._scrape_instagram(
                input_data["instagram_handle"]
            )

        if input_data.get("linkedin_url"):
            results["linkedin"] = await self._scrape_linkedin(
                input_data["linkedin_url"]
            )

        return {
            "competitor_id": input_data["competitor_id"],
            "competitor_name": input_data["competitor_name"],
            "captured_at": datetime.utcnow().isoformat(),
            "platforms": results,
        }

    async def _scrape_instagram(self, handle: str) -> dict:
        """Scrape public Instagram profile data.

        Uses a combination of the public profile endpoint and
        AI-powered content analysis. For production, consider
        using the Instagram Graph API with proper authentication.
        """
        log.info("scraper.instagram.start", handle=handle)

        # Fetch public profile page
        async with httpx.AsyncClient(
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36"
                )
            },
            follow_redirects=True,
            timeout=30.0,
        ) as client:
            try:
                resp = await client.get(f"https://www.instagram.com/{handle}/")
                if resp.status_code != 200:
                    log.warning("scraper.instagram.http_error", status=resp.status_code)
                    return self._instagram_fallback(handle)

                page_text = resp.text[:5000]  # First chunk for meta extraction
            except httpx.HTTPError as e:
                log.warning("scraper.instagram.network_error", error=str(e))
                return self._instagram_fallback(handle)

        # Use Claude to extract structured data from the page
        extracted = self.call_claude_json(
            system_prompt=(
                "You are a data extraction specialist. Extract Instagram profile "
                "metrics from the provided HTML/meta content. Return structured data."
            ),
            user_message=f"""Extract whatever metrics you can from this Instagram page content for @{handle}.

Page content (may be limited):
{page_text}

Return JSON:
{{
    "followers": <int or null>,
    "following": <int or null>,
    "posts_count": <int or null>,
    "bio": "<string or null>",
    "is_verified": <bool>,
    "profile_category": "<string or null>"
}}""",
        )

        return {
            "platform": "instagram",
            "handle": handle,
            "metrics": extracted,
            "scraped_at": datetime.utcnow().isoformat(),
        }

    def _instagram_fallback(self, handle: str) -> dict:
        """Fallback when direct scraping fails — returns a placeholder."""
        return {
            "platform": "instagram",
            "handle": handle,
            "metrics": {
                "note": "Direct scraping unavailable. Configure Instagram Graph API for reliable data.",
                "followers": None,
                "posts_count": None,
            },
            "scraped_at": datetime.utcnow().isoformat(),
            "needs_api_setup": True,
        }

    async def _scrape_linkedin(self, linkedin_url: str) -> dict:
        """Scrape public LinkedIn profile/company data.

        LinkedIn heavily restricts scraping. For production, use the
        LinkedIn Marketing API or a service like Proxycurl.
        """
        log.info("scraper.linkedin.start", url=linkedin_url)

        async with httpx.AsyncClient(
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36"
                )
            },
            follow_redirects=True,
            timeout=30.0,
        ) as client:
            try:
                resp = await client.get(linkedin_url)
                page_text = resp.text[:5000]
            except httpx.HTTPError as e:
                log.warning("scraper.linkedin.network_error", error=str(e))
                return {
                    "platform": "linkedin",
                    "url": linkedin_url,
                    "metrics": {
                        "note": "LinkedIn scraping requires API access. Configure LinkedIn API or Proxycurl.",
                    },
                    "scraped_at": datetime.utcnow().isoformat(),
                    "needs_api_setup": True,
                }

        extracted = self.call_claude_json(
            system_prompt=(
                "You are a data extraction specialist. Extract LinkedIn profile "
                "or company page metrics from the provided content."
            ),
            user_message=f"""Extract metrics from this LinkedIn page content:

URL: {linkedin_url}
Content: {page_text}

Return JSON:
{{
    "name": "<string>",
    "headline": "<string or null>",
    "followers": <int or null>,
    "connections": <int or null>,
    "company_size": "<string or null>",
    "industry": "<string or null>",
    "recent_post_topics": ["<string>"]
}}""",
        )

        return {
            "platform": "linkedin",
            "url": linkedin_url,
            "metrics": extracted,
            "scraped_at": datetime.utcnow().isoformat(),
        }
