#!/usr/bin/env python3
"""
email-verification skill: Verify emails before campaign

Phase 1: Mock verification (random status)
Phase 2: Real Consulti/MillionVerifier API
"""

import json
import sqlite3
import random
from typing import Dict, List

class EmailVerificationSkill:
    def __init__(self, db_path: str = "data/dealio_phase1.db"):
        self.db_path = db_path
        self.statuses = ["valid", "catch_all", "risky", "invalid", "unknown"]
        self.weights = [0.7, 0.1, 0.1, 0.05, 0.05]  # Realistic distribution

    def verify_emails(self, mandate: Dict) -> Dict:
        """
        Verify all emails for a mandate

        Phase 1: Mock verification with random realistic status distribution
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        mandate_id = mandate.get("mandate_id")

        result = {
            "mandate_id": mandate_id,
            "verification_source": "consulti_mock",
            "phase": "1_mock",
            "total_emails": 0,
            "verified": 0,
            "status_breakdown": {
                "valid": 0,
                "catch_all": 0,
                "risky": 0,
                "invalid": 0,
                "unknown": 0
            },
            "campaign_eligible": 0,
            "excluded": 0
        }

        try:
            # Get all contacts for this mandate
            cursor.execute("""
                SELECT c.id, c.email FROM contacts c
                JOIN companies co ON c.company_id = co.id
                WHERE co.mandate_id = ?
            """, (mandate_id,))

            contacts = cursor.fetchall()
            result["total_emails"] = len(contacts)

            # Verify each email (Phase 1: mock with realistic distribution)
            for contact_id, email in contacts:
                status = random.choices(self.statuses, self.weights)[0]

                # Update in database
                cursor.execute("""
                    UPDATE contacts SET email_status = ? WHERE id = ?
                """, (status, contact_id))

                result["status_breakdown"][status] += 1
                result["verified"] += 1

                # Determine campaign eligibility
                if status == "valid":
                    result["campaign_eligible"] += 1
                elif status in ["catch_all", "risky"]:
                    result["excluded"] += 1  # Excluded unless manually reviewed
                else:  # invalid, unknown
                    result["excluded"] += 1

            conn.commit()
            result["status"] = "success"
            result["note"] = f"Mock verification: {result['verified']} emails verified, {result['campaign_eligible']} eligible for campaign"

        except Exception as e:
            result["status"] = "error"
            result["error"] = str(e)

        finally:
            conn.close()

        return result

def skill_email_verification(mandate: Dict) -> Dict:
    """
    Main skill function: Verify all emails

    Args:
        mandate: Structured mandate

    Returns:
        Verification results and campaign-eligible email count
    """
    skill = EmailVerificationSkill()
    return skill.verify_emails(mandate)

if __name__ == "__main__":
    test_mandate = {"mandate_id": "test_001"}
    result = skill_email_verification(test_mandate)
    print(json.dumps(result, indent=2))
