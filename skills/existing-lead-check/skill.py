#!/usr/bin/env python3
"""
existing-lead-check skill: Check SQLite for existing leads before scraping

Phase 1: Query local database for duplicates
"""

import json
import sqlite3
from typing import Dict, List, Tuple

class ExistingLeadCheckSkill:
    def __init__(self, db_path: str = "data/dealio_phase1.db"):
        self.db_path = db_path

    def check_existing_leads(self, mandate: Dict) -> Dict:
        """
        Check SQLite database for existing leads matching mandate criteria

        Phase 1: Simple queries by industry/geography
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        mandate_id = mandate.get("mandate_id")
        industry = mandate.get("industry")
        geography = mandate.get("geography", [])

        results = {
            "mandate_id": mandate_id,
            "total_existing_records": 0,
            "by_tier": {
                "tier_1": 0,
                "tier_2": 0,
                "tier_3": 0,
                "rejected": 0
            },
            "existing_leads": [],
            "recommendation": "",
            "cost_savings": 0.00
        }

        try:
            # Query existing companies by industry/geography
            if geography:
                geo_str = "%" + geography[0] + "%"
                cursor.execute("""
                    SELECT id, company_name, city, email, fit_score, priority_tier
                    FROM (
                        SELECT c.id, co.company_name, co.city, c.email, co.fit_score, co.priority_tier
                        FROM companies co
                        LEFT JOIN contacts c ON c.company_id = co.id
                        WHERE co.industry LIKE ? AND co.province LIKE ?
                        LIMIT 100
                    )
                    GROUP BY id
                """, (f"%{industry}%", geo_str))
            else:
                cursor.execute("""
                    SELECT id, company_name, city, email, fit_score, priority_tier
                    FROM companies
                    WHERE industry LIKE ?
                    LIMIT 50
                """, (f"%{industry}%",))

            rows = cursor.fetchall()

            # Categorize by tier
            for row in rows:
                lead = {
                    "company_id": row[0],
                    "company_name": row[1],
                    "city": row[2],
                    "email": row[3],
                    "fit_score": row[4],
                    "tier": row[5]
                }
                results["existing_leads"].append(lead)

                tier = row[5] or "tier_3"
                if tier in results["by_tier"]:
                    results["by_tier"][tier] += 1

            results["total_existing_records"] = len(rows)

            # Cost savings calculation (Phase 2: real costs)
            if results["total_existing_records"] > 0:
                # Estimate: $3 per scrape, $0.50-2 per enrichment
                results["cost_savings"] = min(results["total_existing_records"] * 1.50, 50.00)
                results["recommendation"] = f"Found {results['total_existing_records']} existing records. Reuse {results['by_tier']['tier_1'] + results['by_tier']['tier_2']} high-quality leads, scrape {mandate.get('target_lead_count', 100) - (results['by_tier']['tier_1'] + results['by_tier']['tier_2'])} new ones."
            else:
                results["recommendation"] = f"No existing records found. Proceed with full scrape for {mandate.get('target_lead_count', 100)} leads."

        except sqlite3.OperationalError as e:
            results["recommendation"] = f"Database check (may be first run): {str(e)[:50]}..."
            results["error"] = str(e)

        finally:
            conn.close()

        return results

def skill_existing_lead_check(mandate: Dict) -> Dict:
    """
    Main skill function: Check existing leads

    Args:
        mandate: Structured mandate

    Returns:
        Existing lead count and recommendation to reuse or scrape new
    """
    skill = ExistingLeadCheckSkill()
    return skill.check_existing_leads(mandate)

if __name__ == "__main__":
    import sys
    test_mandate = {
        "mandate_id": "test_001",
        "industry": "commercial cleaning",
        "geography": ["Ontario"],
        "target_lead_count": 100
    }
    result = skill_existing_lead_check(test_mandate)
    print(json.dumps(result, indent=2))
