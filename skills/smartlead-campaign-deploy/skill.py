#!/usr/bin/env python3
"""
smartlead-campaign-deploy skill: Create paused Smartlead campaign

Phase 1: Mock campaign creation (paused mode)
Phase 2: Real Smartlead API
"""

import json
import sqlite3
import uuid
from typing import Dict
from datetime import datetime

class SmartleadCampaignDeploySkill:
    def __init__(self, db_path: str = "data/dealio_phase1.db"):
        self.db_path = db_path

    def create_campaign(self, mandate: Dict) -> Dict:
        """
        Create paused Smartlead campaign

        Phase 1: Mock campaign creation
        CRITICAL: Always create in PAUSED mode
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        mandate_id = mandate.get("mandate_id")
        campaign_id = f"campaign_{uuid.uuid4().hex[:8]}_{datetime.now().strftime('%Y%m%d')}"

        result = {
            "mandate_id": mandate_id,
            "campaign_id": campaign_id,
            "status": "paused",
            "phase": "1_mock",
            "leads_uploaded": 0,
            "tier_1_count": 0,
            "tier_2_count": 0,
            "requires_approval": True
        }

        try:
            # Get Tier 1 + top Tier 2 leads
            cursor.execute("""
                SELECT id, company_name FROM companies
                WHERE mandate_id = ? AND priority_tier IN ('Tier 1', 'Tier 2')
                ORDER BY fit_score DESC
                LIMIT 20
            """, (mandate_id,))

            leads = cursor.fetchall()
            tier_1 = sum(1 for lead in leads if lead[1])  # Count Tier 1
            tier_2 = len(leads) - tier_1

            result["leads_uploaded"] = len(leads)
            result["tier_1_count"] = tier_1
            result["tier_2_count"] = tier_2

            # Create campaign in database
            cursor.execute("""
                INSERT INTO campaigns
                (id, mandate_id, smartlead_campaign_id, campaign_name, campaign_status, lead_count, email_sequence_count)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                str(uuid.uuid4()),
                mandate_id,
                campaign_id,
                f"{mandate.get('mandate_name', 'Campaign')} Outreach",
                "paused",
                len(leads),
                3
            ))

            conn.commit()

            result["status"] = "success"
            result["message"] = f"Campaign created (PAUSED). Ready for approval. {len(leads)} leads queued ({tier_1} Tier 1, {tier_2} Tier 2)."
            result["warning"] = "⚠️ CRITICAL: Campaign is in PAUSED mode. Manual approval required before launch."
            result["next_step"] = "Mark must review and approve before campaign launches."

        except Exception as e:
            result["status"] = "error"
            result["error"] = str(e)

        finally:
            conn.close()

        return result

def skill_smartlead_campaign_deploy(mandate: Dict) -> Dict:
    """
    Main skill function: Create Smartlead campaign

    Args:
        mandate: Structured mandate

    Returns:
        Campaign ID and paused status (requires approval)
    """
    skill = SmartleadCampaignDeploySkill()
    return skill.create_campaign(mandate)

if __name__ == "__main__":
    test_mandate = {
        "mandate_id": "test_001",
        "mandate_name": "Test Campaign"
    }
    result = skill_smartlead_campaign_deploy(test_mandate)
    print(json.dumps(result, indent=2))
