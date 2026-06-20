#!/usr/bin/env python3
"""
apify-google-maps-scraper skill: Pull leads from Apify Google Maps

Phase 1: Mock scraper using mock_lead_generator.py
Phase 2: Real Apify API call with compass/crawler-google-places actor
"""

import json
import sqlite3
import sys
import os
from typing import Dict, List

# Add scripts to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(project_root, 'scripts'))

try:
    from mock_lead_generator import generate_mock_leads, insert_mock_leads
except Exception as e:
    generate_mock_leads = None
    insert_mock_leads = None
    # print(f"Warning: Could not import mock_lead_generator: {e}")

class ApifyGoogleMapScraperSkill:
    def __init__(self, db_path: str = "data/dealio_phase1.db"):
        self.db_path = db_path

    def scrape_leads(self, mandate: Dict, source_plan: Dict) -> Dict:
        """
        Scrape leads from Google Maps via Apify

        Phase 1: Mock scraper
        Phase 2: Real Apify API
        """
        mandate_id = mandate.get("mandate_id")
        target_count = mandate.get("target_lead_count", 100)
        industry = mandate.get("industry", "commercial cleaning")

        result = {
            "mandate_id": mandate_id,
            "source": "apify_google_maps",
            "phase": "1_mock",
            "search_queries": source_plan.get("source_plan", {}).get("search_queries", []),
            "leads_found": 0,
            "leads_inserted": 0,
            "leads": [],
            "errors": [],
            "cost": source_plan.get("source_plan", {}).get("estimated_cost", {}).get("apify", 0)
        }

        try:
            # Phase 1: Use mock generator
            if generate_mock_leads and insert_mock_leads:
                leads = generate_mock_leads("buy-side", industry, "Ontario", target_count)
                result["leads_found"] = len(leads)

                # Insert into database
                inserted = insert_mock_leads(mandate_id, leads, self.db_path)
                result["leads_inserted"] = inserted

                # Return first 5 as sample
                result["leads"] = [
                    {
                        "company_name": l["company_name"],
                        "website": l["website"],
                        "city": l["city"],
                        "contact_name": l["contact_name"],
                        "email": l["email"]
                    }
                    for l in leads[:5]
                ]

                result["status"] = "success"
                result["note"] = f"Mock scrape: {inserted} leads inserted (Phase 1)"

            else:
                result["status"] = "error"
                result["errors"].append("Mock generator not available")

        except Exception as e:
            result["status"] = "error"
            result["errors"].append(str(e))

        return result

def skill_apify_google_maps_scraper(mandate: Dict, source_plan: Dict) -> Dict:
    """
    Main skill function: Scrape Google Maps leads via Apify

    Args:
        mandate: Structured mandate
        source_plan: Source plan from lead-source-planner

    Returns:
        Leads found and inserted into database
    """
    skill = ApifyGoogleMapScraperSkill()
    return skill.scrape_leads(mandate, source_plan)

if __name__ == "__main__":
    test_mandate = {
        "mandate_id": "test_001",
        "industry": "commercial cleaning",
        "target_lead_count": 25
    }
    test_source_plan = {
        "source_plan": {
            "search_queries": ["commercial cleaning Ontario"],
            "estimated_cost": {"apify": 3.50}
        }
    }
    result = skill_apify_google_maps_scraper(test_mandate, test_source_plan)
    print(json.dumps(result, indent=2))
