#!/usr/bin/env python3
"""
lead-scoring skill: Score and tier all leads

Phase 1: Mock scoring algorithm
Phase 2: Real Claude-based scoring
"""

import json
import sqlite3
import random
from typing import Dict

class LeadScoringSkill:
    def __init__(self, db_path: str = "data/dealio_phase1.db"):
        self.db_path = db_path

    def score_leads(self, mandate: Dict) -> Dict:
        """
        Score all leads 0-100 and tier them:
        Tier 1: 80-100 (research + personalize)
        Tier 2: 60-79 (light research)
        Tier 3: 40-59 (store only)
        Reject: <40
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        mandate_id = mandate.get("mandate_id")

        result = {
            "mandate_id": mandate_id,
            "total_scored": 0,
            "tier_1": 0,
            "tier_2": 0,
            "tier_3": 0,
            "rejected": 0,
            "scoring_factors": {
                "icp_fit": 35,
                "geography_fit": 15,
                "company_size_fit": 15,
                "contact_quality": 10,
                "email_quality": 10,
                "source_confidence": 10,
                "strategic_relevance": 5
            }
        }

        try:
            # Get all companies for mandate
            cursor.execute("""
                SELECT id, fit_score, province FROM companies WHERE mandate_id = ?
            """, (mandate_id,))

            companies = cursor.fetchall()
            result["total_scored"] = len(companies)

            for company_id, base_fit, province in companies:
                # Get contact quality
                cursor.execute("""
                    SELECT COUNT(*), SUM(CASE WHEN email_status='valid' THEN 1 ELSE 0 END)
                    FROM contacts WHERE company_id = ?
                """, (company_id,))
                contact_count, valid_emails = cursor.fetchone()
                contact_quality = 90 if valid_emails and valid_emails > 0 else 60

                # Mock scoring (Phase 1: random with realistic distribution)
                icp_fit = base_fit if base_fit else random.randint(60, 100)
                geography_fit = random.randint(70, 100)
                size_fit = random.randint(60, 100)
                email_quality = 90 if valid_emails and valid_emails > 0 else 40
                source_confidence = random.randint(70, 100)
                strategic_relevance = random.randint(60, 100)

                # Calculate total score (0-100)
                total_score = (
                    (icp_fit * 0.35) +
                    (geography_fit * 0.15) +
                    (size_fit * 0.15) +
                    (contact_quality * 0.10) +
                    (email_quality * 0.10) +
                    (source_confidence * 0.10) +
                    (strategic_relevance * 0.05)
                )

                # Determine tier
                if total_score >= 80:
                    tier = "Tier 1"
                    result["tier_1"] += 1
                elif total_score >= 60:
                    tier = "Tier 2"
                    result["tier_2"] += 1
                elif total_score >= 40:
                    tier = "Tier 3"
                    result["tier_3"] += 1
                else:
                    tier = "Rejected"
                    result["rejected"] += 1

                # Update company with score and tier
                cursor.execute("""
                    UPDATE companies SET fit_score = ?, priority_tier = ? WHERE id = ?
                """, (int(total_score), tier, company_id))

            conn.commit()
            result["status"] = "success"
            result["note"] = f"Scored {result['total_scored']} leads: {result['tier_1']} Tier 1, {result['tier_2']} Tier 2, {result['tier_3']} Tier 3, {result['rejected']} rejected"

        except Exception as e:
            result["status"] = "error"
            result["error"] = str(e)

        finally:
            conn.close()

        return result

def skill_lead_scoring(mandate: Dict) -> Dict:
    """
    Main skill function: Score and tier all leads

    Args:
        mandate: Structured mandate

    Returns:
        Tier breakdown and scoring details
    """
    skill = LeadScoringSkill()
    return skill.score_leads(mandate)

if __name__ == "__main__":
    test_mandate = {"mandate_id": "test_001"}
    result = skill_lead_scoring(test_mandate)
    print(json.dumps(result, indent=2))
