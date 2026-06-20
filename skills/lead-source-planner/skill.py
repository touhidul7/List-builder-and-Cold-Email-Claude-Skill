#!/usr/bin/env python3
"""
lead-source-planner skill: Decide which lead source to use

Phase 1: Return hardcoded source recommendations based on mandate type
"""

import json
from typing import Dict

class LeadSourcePlannerSkill:
    SOURCE_LOGIC = {
        ("buy-side", "commercial cleaning"): {
            "primary_source": "apify_google_maps",
            "apify_actor": "compass/crawler-google-places",
            "search_queries": [
                "commercial cleaning companies Ontario",
                "janitorial services Ontario",
                "facility cleaning Ontario",
                "building maintenance Ontario"
            ],
            "expected_results": "100-300",
            "email_enrichment_source": "lemlist",
            "email_enrichment_triggers": {
                "use_when": "Google Maps result has no email",
                "skip_for": "Tier 3 leads (not worth the cost)"
            },
            "email_verification_source": "consulti",
            "backup_verification": "millionverifier",
            "estimated_cost": {
                "apify": 3.50,
                "email_enrichment": 15.00,
                "email_verification": 10.00,
                "total": 28.50
            }
        },
        ("buy-side", "fitness"): {
            "primary_source": "apify_google_maps",
            "apify_actor": "compass/crawler-google-places",
            "search_queries": [
                "gyms Ontario",
                "fitness centers Ontario",
                "personal training studios",
                "wellness clubs Ontario"
            ],
            "expected_results": "50-150",
            "email_enrichment_source": "lemlist",
            "email_enrichment_triggers": {
                "use_when": "Google Maps result has no email",
                "skip_for": "Tier 3 leads"
            },
            "email_verification_source": "consulti",
            "backup_verification": "millionverifier",
            "estimated_cost": {
                "apify": 3.50,
                "email_enrichment": 10.00,
                "email_verification": 8.00,
                "total": 21.50
            }
        },
        ("buy-side", "roofing services"): {
            "primary_source": "apify_google_maps",
            "apify_actor": "compass/crawler-google-places",
            "search_queries": [
                "roofing contractors British Columbia",
                "roofing companies Vancouver",
                "roofers BC",
                "commercial roofing contractors",
                "roof repair contractors"
            ],
            "expected_results": "50-150",
            "email_enrichment_source": "lemlist",
            "email_enrichment_triggers": {
                "use_when": "Google Maps result has no email",
                "skip_for": "Tier 3 leads"
            },
            "email_verification_source": "consulti",
            "backup_verification": "millionverifier",
            "estimated_cost": {
                "apify": 3.50,
                "email_enrichment": 12.00,
                "email_verification": 10.00,
                "total": 25.50
            }
        },
        ("investor", None): {
            "primary_source": "google_search_mining",
            "secondary_source": "apify_google_search",
            "search_queries": [
                "family offices Toronto",
                "private capital Ontario",
                "angel investors GTA",
                "venture capital Toronto",
                "real estate investors Ontario"
            ],
            "expected_results": "100-500",
            "email_enrichment_source": "consulti",
            "email_enrichment_triggers": {
                "use_when": "High fit score and website available",
                "skip_for": "Low fit investors"
            },
            "email_verification_source": "consulti",
            "backup_verification": "millionverifier",
            "estimated_cost": {
                "apify": 5.00,
                "email_enrichment": 20.00,
                "email_verification": 15.00,
                "total": 40.00
            }
        },
        ("buy-side", "default"): {
            "primary_source": "apify_google_maps",
            "apify_actor": "compass/crawler-google-places",
            "search_queries": ["default search query"],
            "expected_results": "50-200",
            "email_enrichment_source": "lemlist",
            "email_verification_source": "consulti",
            "backup_verification": "millionverifier",
            "estimated_cost": {
                "apify": 3.50,
                "email_enrichment": 12.00,
                "email_verification": 10.00,
                "total": 25.50
            }
        }
    }

    def plan_sources(self, mandate: Dict, icp: Dict) -> Dict:
        """
        Plan which sources to use based on mandate and ICP

        Phase 1: Return from hardcoded logic
        """
        mandate_type = mandate.get("mandate_type", "buy-side")
        industry = mandate.get("industry", "").lower()

        # Find matching source logic
        key = (mandate_type, industry if industry else None)
        if key not in self.SOURCE_LOGIC:
            if mandate_type == "investor":
                key = ("investor", None)
            else:
                key = ("buy-side", "default")

        source_plan = self.SOURCE_LOGIC[key].copy()

        return {
            "mandate_id": mandate.get("mandate_id"),
            "source_plan": source_plan,
            "phase_1_mode": "mock_all_sources",
            "notes": "Phase 1: All sources mocked, no real API calls",
            "created_at": "2026-06-16T00:00:00Z"
        }

def skill_lead_source_planner(mandate: Dict, icp: Dict) -> Dict:
    """
    Main skill function: Plan lead sources

    Args:
        mandate: Structured mandate
        icp: ICP profile

    Returns:
        Source plan with queries, expected results, cost estimates
    """
    skill = LeadSourcePlannerSkill()
    return skill.plan_sources(mandate, icp)

if __name__ == "__main__":
    import sys
    test_mandate = {
        "mandate_id": "test_001",
        "mandate_type": "buy-side",
        "industry": "commercial cleaning",
        "target_lead_count": 100
    }
    test_icp = {"industry": "commercial cleaning"}
    result = skill_lead_source_planner(test_mandate, test_icp)
    print(json.dumps(result, indent=2))
