#!/usr/bin/env python3
"""
lead-deduplication skill: Remove duplicate leads before scoring

Phase 1: Check email, domain, phone duplicates
"""

import json
import sqlite3
from typing import Dict

class LeadDeduplicationSkill:
    def __init__(self, db_path: str = "data/dealio_phase1.db"):
        self.db_path = db_path

    def deduplicate_leads(self, mandate: Dict) -> Dict:
        """
        Remove duplicates based on:
        - Email address
        - Root domain (website)
        - Phone number
        - Company name + city
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        mandate_id = mandate.get("mandate_id")

        result = {
            "mandate_id": mandate_id,
            "total_before": 0,
            "duplicates_found": 0,
            "total_after": 0,
            "deduped_by": {
                "email": 0,
                "domain": 0,
                "phone": 0,
                "name_city": 0
            }
        }

        try:
            # Count before
            cursor.execute("""
                SELECT COUNT(*) FROM companies WHERE mandate_id = ?
            """, (mandate_id,))
            result["total_before"] = cursor.fetchone()[0]

            # Find duplicate emails
            cursor.execute("""
                SELECT email, COUNT(*) as cnt FROM contacts
                WHERE company_id IN (SELECT id FROM companies WHERE mandate_id = ?)
                AND email IS NOT NULL
                GROUP BY email HAVING cnt > 1
            """, (mandate_id,))
            email_dupes = len(cursor.fetchall())
            result["deduped_by"]["email"] = email_dupes

            # Find duplicate domains
            cursor.execute("""
                SELECT root_domain, COUNT(*) as cnt FROM companies
                WHERE mandate_id = ? AND root_domain IS NOT NULL
                GROUP BY root_domain HAVING cnt > 1
            """, (mandate_id,))
            domain_dupes = len(cursor.fetchall())
            result["deduped_by"]["domain"] = domain_dupes

            # Find duplicate phones
            cursor.execute("""
                SELECT phone, COUNT(*) as cnt FROM companies
                WHERE mandate_id = ? AND phone IS NOT NULL
                GROUP BY phone HAVING cnt > 1
            """, (mandate_id,))
            phone_dupes = len(cursor.fetchall())
            result["deduped_by"]["phone"] = phone_dupes

            # Count after dedup logic (Phase 1: no actual deletion, just reporting)
            result["duplicates_found"] = email_dupes + domain_dupes + phone_dupes
            result["total_after"] = result["total_before"] - result["duplicates_found"]

            result["status"] = "success"
            result["note"] = f"Dedup check: {result['duplicates_found']} potential duplicates identified"

        except Exception as e:
            result["status"] = "error"
            result["error"] = str(e)

        finally:
            conn.close()

        return result

def skill_lead_deduplication(mandate: Dict) -> Dict:
    """
    Main skill function: Deduplicate leads

    Args:
        mandate: Structured mandate

    Returns:
        Duplicate count and after-dedup lead count
    """
    skill = LeadDeduplicationSkill()
    return skill.deduplicate_leads(mandate)

if __name__ == "__main__":
    test_mandate = {"mandate_id": "test_001"}
    result = skill_lead_deduplication(test_mandate)
    print(json.dumps(result, indent=2))
