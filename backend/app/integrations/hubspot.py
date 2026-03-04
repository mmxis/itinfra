"""HubSpot CRM integration — sync clients, deals, and activity."""

import structlog
from typing import Any
from hubspot import HubSpot
from hubspot.crm.contacts import SimplePublicObjectInputForCreate

from app.config import settings

log = structlog.get_logger()


class HubSpotSync:
    """Two-way sync between Prism tenants and HubSpot contacts/deals."""

    def __init__(self):
        self.client = HubSpot(access_token=settings.hubspot_access_token)

    def sync_tenant_to_contact(
        self,
        tenant_name: str,
        email: str,
        plan: str,
        custom_props: dict[str, str] | None = None,
    ) -> str:
        """Create or update a HubSpot contact for a Prism tenant.

        Returns the HubSpot contact ID.
        """
        properties = {
            "email": email,
            "company": tenant_name,
            "lifecyclestage": "customer",
            "prism_plan": plan,
        }
        if custom_props:
            properties.update(custom_props)

        try:
            # Try to find existing contact
            contact = self.client.crm.contacts.basic_api.get_by_id(
                contact_id=email,
                id_property="email",
            )
            # Update existing
            self.client.crm.contacts.basic_api.update(
                contact_id=contact.id,
                simple_public_object_input={"properties": properties},
            )
            log.info("hubspot.contact.updated", email=email)
            return contact.id
        except Exception:
            # Create new
            contact = self.client.crm.contacts.basic_api.create(
                simple_public_object_input_for_create=SimplePublicObjectInputForCreate(
                    properties=properties
                )
            )
            log.info("hubspot.contact.created", email=email, contact_id=contact.id)
            return contact.id

    def log_report_delivery(
        self,
        contact_id: str,
        report_title: str,
        report_url: str,
    ) -> None:
        """Log a note on the HubSpot contact when a report is delivered."""
        self.client.crm.objects.notes.basic_api.create(
            simple_public_object_input_for_create=SimplePublicObjectInputForCreate(
                properties={
                    "hs_timestamp": str(int(__import__("time").time() * 1000)),
                    "hs_note_body": (
                        f"<p><strong>Prism Report Delivered:</strong> {report_title}</p>"
                        f'<p><a href="{report_url}">View Report</a></p>'
                    ),
                },
                associations=[{
                    "to": {"id": contact_id},
                    "types": [{"associationCategory": "HUBSPOT_DEFINED", "associationTypeId": 202}],
                }],
            )
        )
        log.info("hubspot.note.created", contact_id=contact_id)

    def create_deal_for_upsell(
        self,
        contact_id: str,
        deal_name: str,
        amount: float,
        pipeline: str = "default",
        stage: str = "appointmentscheduled",
    ) -> str:
        """Create a HubSpot deal when Prism identifies an upsell opportunity."""
        deal = self.client.crm.deals.basic_api.create(
            simple_public_object_input_for_create=SimplePublicObjectInputForCreate(
                properties={
                    "dealname": deal_name,
                    "amount": str(amount),
                    "pipeline": pipeline,
                    "dealstage": stage,
                },
                associations=[{
                    "to": {"id": contact_id},
                    "types": [{"associationCategory": "HUBSPOT_DEFINED", "associationTypeId": 3}],
                }],
            )
        )
        log.info("hubspot.deal.created", deal_id=deal.id, amount=amount)
        return deal.id

    def get_client_interactions(self, contact_id: str) -> list[dict]:
        """Pull recent interactions for a contact to feed into AI context."""
        notes = self.client.crm.objects.notes.basic_api.get_page(limit=20)
        interactions = []
        for note in notes.results:
            interactions.append({
                "type": "note",
                "timestamp": str(note.properties.get("hs_timestamp", "")),
                "body": note.properties.get("hs_note_body", ""),
            })
        return interactions
