#!/usr/bin/env python3
"""
best-lead-research skill: Research Tier 1 leads

Phase 1: Mock research notes
Phase 2: Real Claude-based research
"""

import json
import sqlite3
import random
from typing import Dict

class BestLeadResearchSkill:
    RESEARCH_TEMPLATES = [
        {
            "founding": "2010-2015",
            "employees": "30-50",
            "revenue": "$5M-$10M",
            "news": "Expanded operations to 2-3 locations in past 2 years",
            "angle": "Regional consolidation opportunity",
            "fit_reason": "Growing regional player, owner-operated, acquisition-ready profile"
        },
        {
            "founding": "2008-2012",
            "employees": "20-40",
            "revenue": "$3M-$8M",
            "news": "Recent hiring for management positions",
            "angle": "Multi-unit platform build",
            "fit_reason": "Scaling operations, likely exploring growth strategies"
        },
        {
            "founding": "2012-2018",
            "employees": "15-35",
            "revenue": "$2M-$6M",
            "news": "New service lines or geographic markets",
            "angle": "Market expansion partnership",
            "fit_reason": "Diversifying service offerings, ready for scale"
        },
        {
            "founding": "2005-2010",
            "employees": "40-60",
            "revenue": "$8M-$15M",
            "news": "Leadership team expansion",
            "angle": "Acquisition and consolidation",
            "fit_reason": "Mature, professional operation, likely thinking about exit"
        }
    ]

    def __init__(self, db_path: str = "data/dealio_phase1.db"):
        self.db_path = db_path

    def research_leads(self, mandate: Dict) -> Dict:
        """
        Research only Tier 1 leads

        Phase 1: Mock research from templates
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        mandate_id = mandate.get("mandate_id")

        result = {
            "mandate_id": mandate_id,
            "tier_1_researched": 0,
            "research_completed": [],
            "status": "success"
        }

        try:
            # Get Tier 1 leads only
            cursor.execute("""
                SELECT id, company_name FROM companies
                WHERE mandate_id = ? AND priority_tier = 'Tier 1'
                ORDER BY fit_score DESC
                LIMIT 20
            """, (mandate_id,))

            tier_1_leads = cursor.fetchall()
            result["tier_1_researched"] = len(tier_1_leads)

            for company_id, company_name in tier_1_leads:
                # Select random research template
                research = random.choice(self.RESEARCH_TEMPLATES).copy()
                research["company"] = company_name
                research["company_id"] = company_id

                # Save research notes
                cursor.execute("""
                    INSERT OR REPLACE INTO personalization
                    (contact_id, research_notes)
                    SELECT id, ? FROM contacts WHERE company_id = ?
                """, (json.dumps(research), company_id))

                result["research_completed"].append({
                    "company": company_name,
                    "notes": research
                })

            conn.commit()
            result["note"] = f"Researched {result['tier_1_researched']} Tier 1 leads"

        except Exception as e:
            result["status"] = "error"
            result["error"] = str(e)

        finally:
            conn.close()

        return result

def skill_best_lead_research(mandate: Dict) -> Dict:
    """
    Main skill function: Research Tier 1 leads

    Args:
        mandate: Structured mandate

    Returns:
        Research notes for Tier 1 leads
    """
    skill = BestLeadResearchSkill()
    return skill.research_leads(mandate)

if __name__ == "__main__":
    test_mandate = {"mandate_id": "test_001"}
    result = skill_best_lead_research(test_mandate)
    print(json.dumps(result, indent=2, default=str))
