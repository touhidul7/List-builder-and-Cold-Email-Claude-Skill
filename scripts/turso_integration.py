#!/usr/bin/env python3
"""
turso_integration.py: Real Turso cloud database integration - CORRECTED
"""

import os
import sqlite3
import requests
import json
from typing import Dict, List
from dotenv import load_dotenv

load_dotenv()

class TursoClient:
    def __init__(self):
        self.turso_url = os.getenv("TURSO_DATABASE_URL")
        self.turso_token = os.getenv("TURSO_AUTH_TOKEN")

        # Convert libsql:// to https://
        if self.turso_url and self.turso_url.startswith("libsql://"):
            self.base_url = self.turso_url.replace("libsql://", "https://")
        else:
            self.base_url = self.turso_url

    def execute_query(self, sql: str, params: List = None) -> Dict:
        """
        Execute SQL query against Turso using REST API
        Correct endpoint: /v2/pipeline
        """
        if not self.turso_url or not self.turso_token:
            return {
                "status": "error",
                "error": "Turso credentials not configured"
            }

        try:
            # Ensure base URL has no trailing slash
            base = self.base_url.rstrip("/")
            url = f"{base}/v2/pipeline"

            headers = {
                "Authorization": f"Bearer {self.turso_token}",
                "Content-Type": "application/json"
            }

            # Correct payload format for Turso REST API
            # Convert params to proper Turso format (values must be strings)
            turso_params = []
            for p in (params or []):
                if p is None:
                    turso_params.append({"type": "null", "value": None})
                elif isinstance(p, int):
                    turso_params.append({"type": "integer", "value": str(p)})
                else:
                    turso_params.append({"type": "text", "value": str(p)})

            payload = {
                "requests": [
                    {
                        "type": "execute",
                        "stmt": {
                            "sql": sql,
                            "args": turso_params
                        }
                    }
                ]
            }

            response = requests.post(url, headers=headers, json=payload, timeout=30)

            if response.status_code in [200, 201]:
                data = response.json()
                return {
                    "status": "success",
                    "data": data
                }
            else:
                return {
                    "status": "error",
                    "error": f"HTTP {response.status_code}",
                    "details": response.text[:200]
                }

        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }

    def sync_mandate(self, mandate: Dict) -> Dict:
        """Sync mandate to Turso"""
        query = """
            INSERT OR REPLACE INTO mandates
            (id, mandate_name, mandate_type, industry, geography, target_lead_count, campaign_goal, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        params = [
            mandate.get("mandate_id"),
            mandate.get("mandate_name"),
            mandate.get("mandate_type"),
            mandate.get("industry"),
            ",".join(mandate.get("geography", [])),
            mandate.get("target_lead_count"),
            mandate.get("campaign_goal"),
            mandate.get("status"),
            mandate.get("created_at")
        ]

        return self.execute_query(query, params)

    def sync_leads(self, leads: List[Dict], mandate_id: str) -> Dict:
        """Sync leads to Turso: companies first, then contacts (always)"""
        results = {
            "inserted": 0,
            "failed": 0,
            "details": []
        }

        for lead in leads:
            if not lead.get("company_name"):
                continue

            # Step 1: Insert company (no email column)
            query = """
                INSERT OR IGNORE INTO companies
                (mandate_id, company_name, website, root_domain, city, phone, source, google_place_id, fit_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """

            website = lead.get("website", "")
            root_domain = website.replace("www.", "").replace(".ca", "").replace(".com", "") if website else ""

            params = [
                mandate_id,
                lead.get("company_name"),
                website,
                root_domain,
                lead.get("city", "Toronto"),
                lead.get("phone", ""),
                lead.get("source", "apify_google_maps_sdk"),
                lead.get("google_place_id", ""),
                lead.get("fit_score", 75)
            ]

            result = self.execute_query(query, params)

            if result["status"] == "success":
                results["inserted"] += 1

                # Step 2: Always create contact record (email may be NULL initially)
                # This allows Lemlist to enrich emails later
                contact_query = """
                    INSERT OR IGNORE INTO contacts
                    (company_id, full_name, email, email_status, source)
                    SELECT id, ?, ?, ?, ? FROM companies WHERE company_name = ? LIMIT 1
                """
                contact_params = [
                    lead.get("contact_name", lead.get("company_name", "")),
                    lead.get("email", None),  # NULL if not present
                    "enrichment_pending" if not lead.get("email") else "unverified",
                    lead.get("source", "apify_google_maps_sdk"),
                    lead.get("company_name")
                ]
                self.execute_query(contact_query, contact_params)

            else:
                results["failed"] += 1
                results["details"].append({
                    "lead": lead.get("company_name"),
                    "error": result.get("error", "Unknown error")
                })

        return results

def sync_to_turso(mandate: Dict, leads: List[Dict]) -> Dict:
    """Main function: Sync mandate and leads to Turso"""
    client = TursoClient()

    print("      [Turso] Syncing mandate...")
    mandate_result = client.sync_mandate(mandate)

    if mandate_result["status"] == "success":
        print(f"        [OK] Mandate synced")
    else:
        print(f"        [Warning] {mandate_result.get('error')}")

    print("      [Turso] Syncing leads...")
    leads_result = client.sync_leads(leads, mandate["mandate_id"])
    print(f"        [OK] Inserted {leads_result['inserted']} leads")

    return {
        "mandate_sync": mandate_result,
        "leads_sync": leads_result
    }

if __name__ == "__main__":
    test_mandate = {
        "mandate_id": "test_turso_001",
        "mandate_name": "Test",
        "mandate_type": "buy-side",
        "industry": "cleaning",
        "geography": ["Ontario"],
        "target_lead_count": 10,
        "campaign_goal": "test",
        "status": "active",
        "created_at": "2026-06-16T00:00:00Z"
    }

    test_leads = [
        {
            "company_name": "Test Gym",
            "website": "testgym.ca",
            "city": "Toronto",
            "phone": "416-555-0001",
            "email": "info@testgym.ca",
            "source": "apify"
        }
    ]

    result = sync_to_turso(test_mandate, test_leads)
    print(json.dumps(result, indent=2, default=str))
