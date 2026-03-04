"""Google Workspace integration — Docs, Sheets, and Drive."""

import json
import structlog
from typing import Any

from google.oauth2 import service_account
from googleapiclient.discovery import build

from app.config import settings

log = structlog.get_logger()

SCOPES = [
    "https://www.googleapis.com/auth/documents",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


def _get_credentials():
    """Build Google credentials from service account JSON."""
    creds = service_account.Credentials.from_service_account_file(
        settings.google_credentials_json,
        scopes=SCOPES,
    )
    if settings.google_delegated_user:
        creds = creds.with_subject(settings.google_delegated_user)
    return creds


class GoogleDocsExporter:
    """Export Prism reports to Google Docs."""

    def __init__(self):
        creds = _get_credentials()
        self.docs_service = build("docs", "v1", credentials=creds)
        self.drive_service = build("drive", "v3", credentials=creds)

    def create_report_doc(
        self,
        title: str,
        report_data: dict[str, Any],
        share_with: list[str] | None = None,
    ) -> str:
        """Create a formatted Google Doc from a Prism report.

        Returns the URL of the created document.
        """
        # Create the document
        doc = self.docs_service.documents().create(body={"title": title}).execute()
        doc_id = doc["documentId"]

        # Build the document content
        requests = self._build_doc_requests(report_data)
        if requests:
            self.docs_service.documents().batchUpdate(
                documentId=doc_id, body={"requests": requests}
            ).execute()

        # Share with specified users
        if share_with:
            for email in share_with:
                self.drive_service.permissions().create(
                    fileId=doc_id,
                    body={
                        "type": "user",
                        "role": "reader",
                        "emailAddress": email,
                    },
                    sendNotificationEmail=True,
                ).execute()

        url = f"https://docs.google.com/document/d/{doc_id}/edit"
        log.info("google.doc.created", doc_id=doc_id, url=url)
        return url

    def _build_doc_requests(self, report_data: dict) -> list[dict]:
        """Convert report JSON to Google Docs API batch update requests."""
        requests = []
        index = 1  # Docs API uses 1-based indexing

        # Title
        title = report_data.get("report_title", "Intelligence Report")
        requests.append({
            "insertText": {"location": {"index": index}, "text": f"{title}\n\n"}
        })
        index += len(title) + 2

        # Executive Summary
        summary = report_data.get("executive_summary", {})
        if summary:
            headline = summary.get("headline", "")
            section = f"Executive Summary\n{headline}\n\n"

            for finding in summary.get("key_findings", []):
                section += f"  • {finding}\n"
            section += "\nRecommended Actions:\n"
            for action in summary.get("recommended_actions", []):
                section += f"  → {action}\n"
            section += "\n"

            requests.append({
                "insertText": {"location": {"index": index}, "text": section}
            })
            index += len(section)

        # Playbook
        playbook = report_data.get("this_weeks_playbook", [])
        if playbook:
            section = "This Week's Playbook\n"
            for item in playbook:
                section += (
                    f"  #{item.get('priority', '?')} [{item.get('platform', '')}] "
                    f"{item.get('action', '')}\n"
                    f"     Expected impact: {item.get('expected_impact', 'N/A')}\n"
                    f"     Deadline: {item.get('deadline', 'ASAP')}\n\n"
                )
            requests.append({
                "insertText": {"location": {"index": index}, "text": section}
            })
            index += len(section)

        return requests


class GoogleSheetsExporter:
    """Export competitor metrics to Google Sheets for tracking."""

    def __init__(self):
        creds = _get_credentials()
        self.sheets_service = build("sheets", "v4", credentials=creds)
        self.drive_service = build("drive", "v3", credentials=creds)

    def create_metrics_sheet(
        self,
        title: str,
        snapshots: list[dict],
        share_with: list[str] | None = None,
    ) -> str:
        """Create a Google Sheet with competitor metrics data."""
        spreadsheet = self.sheets_service.spreadsheets().create(
            body={
                "properties": {"title": title},
                "sheets": [
                    {"properties": {"title": "Metrics"}},
                    {"properties": {"title": "Trends"}},
                ],
            }
        ).execute()
        sheet_id = spreadsheet["spreadsheetId"]

        # Populate header row
        headers = [
            "Competitor", "Platform", "Date", "Followers", "Posts",
            "Avg Likes", "Avg Comments", "Engagement Rate"
        ]
        rows = [headers]

        for snap in snapshots:
            for platform, pdata in snap.get("platforms", {}).items():
                metrics = pdata.get("metrics", {})
                rows.append([
                    snap.get("competitor_name", ""),
                    platform,
                    snap.get("captured_at", ""),
                    metrics.get("followers", ""),
                    metrics.get("posts_count", ""),
                    metrics.get("avg_likes", ""),
                    metrics.get("avg_comments", ""),
                    metrics.get("engagement_rate", ""),
                ])

        self.sheets_service.spreadsheets().values().update(
            spreadsheetId=sheet_id,
            range="Metrics!A1",
            valueInputOption="USER_ENTERED",
            body={"values": rows},
        ).execute()

        if share_with:
            for email in share_with:
                self.drive_service.permissions().create(
                    fileId=sheet_id,
                    body={"type": "user", "role": "reader", "emailAddress": email},
                    sendNotificationEmail=True,
                ).execute()

        url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/edit"
        log.info("google.sheet.created", sheet_id=sheet_id, url=url)
        return url
