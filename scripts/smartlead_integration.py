#!/usr/bin/env python3
"""
smartlead_integration.py: Real Smartlead API integration - CORRECTED
"""

import os
import requests
import json
from typing import Dict, List
from dotenv import load_dotenv

# Suppress SSL warnings for Windows compatibility
import urllib3
from urllib3.exceptions import InsecureRequestWarning
urllib3.disable_warnings(InsecureRequestWarning)

# More aggressive SSL fix for Windows
import ssl
ssl._create_default_https_context = ssl._create_unverified_context

load_dotenv()

class SmartleadClient:
    def __init__(self):
        self.api_key = os.getenv("SMART_LEAD_API_KEY") or os.getenv("SMARTLEAD_API_KEY")
        # Correct Smartlead host/version. The API authenticates via an `api_key`
        # QUERY PARAMETER (not a Bearer header), so we attach it on every request.
        self.base_url = "https://server.smartlead.ai/api/v1"

        # Create session with SSL verification disabled (Windows compatibility)
        self.session = requests.Session()
        self.session.verify = False

    def _auth(self) -> Dict:
        """Smartlead auth is an api_key query parameter."""
        return {"api_key": self.api_key}

    def create_campaign(self, campaign_data: Dict) -> Dict:
        """
        Create a campaign in Smartlead.
        Correct endpoint: POST /campaigns/create with body {"name", "client_id"}.
        New campaigns have no sequence yet, so they cannot send until manually
        configured and launched — effectively paused.
        """
        if not self.api_key:
            return {
                "status": "error",
                "error": "SMARTLEAD_API_KEY not configured",
                "campaign_id": None
            }

        try:
            url = f"{self.base_url}/campaigns/create"

            payload = {
                "name": campaign_data.get("campaign_name", "Campaign"),
                "client_id": campaign_data.get("client_id"),
            }

            response = self.session.post(
                url, params=self._auth(), json=payload, timeout=30
            )

            if response.status_code in [200, 201]:
                data = response.json()
                campaign_id = data.get("id") or data.get("campaign_id")
                # Best-effort: mark campaign PAUSED so it never auto-sends.
                if campaign_id:
                    self._set_status(campaign_id, "PAUSED")
                return {
                    "status": "success",
                    "campaign_id": campaign_id,
                    "data": data
                }
            else:
                return {
                    "status": "error",
                    "error": f"HTTP {response.status_code}",
                    "campaign_id": None,
                    "details": response.text[:200]
                }

        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "campaign_id": None
            }

    def _set_status(self, campaign_id: str, status: str) -> None:
        """Best-effort campaign status update (PAUSED/START/STOPPED)."""
        try:
            self.session.post(
                f"{self.base_url}/campaigns/{campaign_id}/status",
                params=self._auth(),
                json={"status": status},
                timeout=30,
            )
        except Exception:
            pass

    def upload_leads(self, campaign_id: str, leads: List[Dict]) -> Dict:
        """Upload leads to existing Smartlead campaign"""
        if not self.api_key or not campaign_id:
            return {
                "status": "error",
                "error": "Missing API key or campaign ID",
                "uploaded": 0
            }

        try:
            url = f"{self.base_url}/campaigns/{campaign_id}/leads"

            # Format leads for Smartlead. Leads without an email are skipped —
            # Smartlead requires a deliverable email per lead.
            formatted_leads = []
            for lead in leads:
                email = (lead.get("email") or "").strip()
                if not email:
                    continue

                first_name = lead.get("first_name", "").split()[0] if lead.get("first_name") else ""
                last_name = lead.get("last_name", "") or lead.get("company_name", "").split()[-1] if lead.get("company_name") else ""

                formatted_leads.append({
                    "first_name": first_name or "Contact",
                    "last_name": last_name or "Info",
                    "email": email,
                    "company_name": lead.get("company_name", ""),
                    "phone_number": lead.get("phone", ""),
                    "custom_fields": {
                        "company_website": lead.get("website", ""),
                        "lead_notes": lead.get("research_notes", "")
                    }
                })

            if not formatted_leads:
                return {
                    "status": "success",
                    "uploaded": 0,
                    "skipped_no_email": len(leads),
                    "note": "No leads had emails; nothing uploaded."
                }

            # Smartlead expects the leads under the "lead_list" key.
            payload = {
                "lead_list": formatted_leads
            }

            response = self.session.post(url, params=self._auth(), json=payload, timeout=30)

            if response.status_code in [200, 201]:
                data = response.json()
                uploaded_count = data.get("upload_count", len(formatted_leads))
                return {
                    "status": "success",
                    "uploaded": uploaded_count,
                    "skipped_no_email": len(leads) - len(formatted_leads),
                    "data": data
                }
            else:
                return {
                    "status": "error",
                    "error": f"HTTP {response.status_code}",
                    "uploaded": 0,
                    "details": response.text[:200]
                }

        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "uploaded": 0
            }

def upload_campaign_to_smartlead(
    campaign_name: str,
    leads: List[Dict],
    sender_email: str = "",
    reply_to_email: str = ""
) -> Dict:
    """
    Main function: Create campaign and upload leads to Smartlead
    """
    client = SmartleadClient()

    print("      [Smartlead] Creating campaign...")

    campaign_data = {
        "campaign_name": campaign_name,
        "from_email": sender_email or "outreach@dealio.com",
        "reply_to_email": reply_to_email or "replies@dealio.com"
    }

    campaign_result = client.create_campaign(campaign_data)

    if campaign_result["status"] != "success":
        return campaign_result

    campaign_id = campaign_result.get("campaign_id")

    if not campaign_id:
        return {
            "status": "error",
            "error": "Failed to get campaign ID",
            "campaign_id": None,
            "leads_uploaded": 0
        }

    print(f"        [OK] Campaign: {campaign_id} (PAUSED)")

    print(f"      [Smartlead] Uploading {len(leads)} leads...")

    upload_result = client.upload_leads(campaign_id, leads)

    if upload_result["status"] == "success":
        print(f"        [OK] Uploaded {upload_result.get('uploaded')} leads")

    return {
        "status": "success",
        "campaign_id": campaign_id,
        "campaign_status": "PAUSED",
        "leads_uploaded": upload_result.get("uploaded", 0),
        "warning": "Campaign is PAUSED. Manual approval required before launch."
    }

if __name__ == "__main__":
    test_leads = [
        {
            "first_name": "John",
            "last_name": "Smith",
            "email": "john@example.com",
            "company_name": "Example Gym",
            "phone": "416-555-0001"
        }
    ]

    result = upload_campaign_to_smartlead(
        campaign_name="Test Campaign",
        leads=test_leads,
        sender_email="outreach@dealio.com",
        reply_to_email="replies@dealio.com"
    )

    print(json.dumps(result, indent=2))
