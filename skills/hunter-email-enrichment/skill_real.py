#!/usr/bin/env python3
"""
hunter-email-enrichment skill: Real Lemlist API integration - CORRECTED
"""

import json
import requests
import os
import sqlite3
from typing import Dict, List
from dotenv import load_dotenv

load_dotenv()

class LemlistEmailEnrichmentSkill:
    def __init__(self, db_path: str = "data/dealio_phase1.db"):
        self.lemlist_api_key = os.getenv("LEMLIST_API_KEY")
        self.base_url = "https://api.lemlist.com/api/v1"
        self.db_path = db_path

    def find_email(self, company_website: str, first_name: str = "", last_name: str = "") -> str:
        """
        Find email using Lemlist email finder API

        Correct endpoint: /email-finder
        """
        if not self.lemlist_api_key or not company_website:
            return ""

        try:
            # Extract domain from website
            domain = company_website.replace("www.", "").replace("http://", "").replace("https://", "").split("/")[0]

            if not domain:
                return ""

            # Correct Lemlist endpoint
            url = f"{self.base_url}/email-finder"

            headers = {
                "X-API-Key": self.lemlist_api_key,
                "Content-Type": "application/json"
            }

            payload = {
                "domain": domain,
                "firstName": first_name or "",
                "lastName": last_name or ""
            }

            # Lemlist email-finder uses GET not POST
            response = requests.get(url, params=payload, headers=headers, timeout=15)

            if response.status_code == 200:
                data = response.json()
                email = data.get("email") or data.get("data", {}).get("email")
                return email if email else ""

            elif response.status_code == 429:
                print(f"      [Rate Limited] Lemlist API")
                return ""

        except Exception as e:
            print(f"      [Lemlist Error] {str(e)}")

        return ""

    def enrich_missing_emails(self, mandate: Dict) -> Dict:
        """
        Enrich missing emails for Tier 1 leads using Lemlist
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        mandate_id = mandate.get("mandate_id")

        result = {
            "mandate_id": mandate_id,
            "enriched": 0,
            "failed": 0,
            "skipped": 0,
            "enrichment_details": []
        }

        try:
            # Get contacts missing emails - check both NULL and 'enrichment_pending' status
            cursor.execute("""
                SELECT c.id, c.full_name, co.company_name, co.website
                FROM contacts c
                JOIN companies co ON c.company_id = co.id
                WHERE co.mandate_id = ?
                AND (c.email IS NULL OR c.email = '' OR c.email_status = 'enrichment_pending')
                LIMIT 50
            """, (mandate_id,))

            missing_email_contacts = cursor.fetchall()

            print(f"      [Lemlist] Finding {len(missing_email_contacts)} missing emails...")

            for contact_id, contact_name, company_name, website in missing_email_contacts:
                if not website:
                    result["skipped"] += 1
                    continue

                # Parse name
                name_parts = (contact_name or "").split()
                first_name = name_parts[0] if name_parts else ""
                last_name = name_parts[1] if len(name_parts) > 1 else ""

                email = self.find_email(website, first_name, last_name)

                if email:
                    cursor.execute(
                        "UPDATE contacts SET email = ?, email_status = 'verified' WHERE id = ?",
                        (email, contact_id)
                    )
                    result["enriched"] += 1
                    result["enrichment_details"].append({
                        "contact": contact_name,
                        "company": company_name,
                        "email": email,
                        "status": "found"
                    })
                    print(f"        [Found] {email}")
                else:
                    cursor.execute(
                        "UPDATE contacts SET email_status = 'not_found' WHERE id = ?",
                        (contact_id,)
                    )
                    result["failed"] += 1

            conn.commit()
            result["status"] = "success"
            result["note"] = f"Enriched {result['enriched']}, failed {result['failed']}, skipped {result['skipped']}"

        except Exception as e:
            result["status"] = "error"
            result["error"] = str(e)
            print(f"      [Error] {str(e)}")

        finally:
            conn.close()

        return result

def skill_lemlist_email_enrichment(mandate: Dict) -> Dict:
    """Real Lemlist email enrichment"""
    skill = LemlistEmailEnrichmentSkill()
    return skill.enrich_missing_emails(mandate)
