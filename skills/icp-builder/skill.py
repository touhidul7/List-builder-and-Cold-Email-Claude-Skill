#!/usr/bin/env python3
"""
icp-builder skill: Define ideal customer profile

Phase 1: Return hardcoded realistic ICPs based on mandate
"""

import json
from typing import Dict

class ICPBuilderSkill:
    # Hardcoded ICP profiles for Phase 1
    ICP_TEMPLATES = {
        "commercial cleaning": {
            "primary_icp": {
                "industry": "commercial cleaning, janitorial, facility services",
                "revenue_min": 2000000,
                "revenue_max": 50000000,
                "employees_min": 10,
                "employees_max": 100,
                "years_in_business": 5,
                "geography": "Ontario, Canada",
                "structure": "owner-operated, private company",
                "stage": "established, stable growth"
            },
            "decision_makers": {
                "titles": ["Owner", "General Manager", "Operations Manager", "Director of Operations"],
                "authority": "budget approval, acquisition discussions",
                "pain_points": [
                    "Operational complexity",
                    "Scaling challenges",
                    "Exit strategy planning",
                    "Multi-location management"
                ]
            },
            "buying_signals": [
                "Multiple locations / expansion attempts",
                "Recent hiring spree or consolidation",
                "Local market player (not national chain)",
                "Service areas expanding beyond home base"
            ],
            "secondary_icps": [
                "Multi-unit, family-owned operators",
                "Regional consolidators with acquisition plans",
                "Private equity backed businesses"
            ],
            "exclusions": [
                "Franchises (complex ownership structure)",
                "One-person operations (too small)",
                "Residential-only cleaning (different economics)",
                "National chains (unlikely to sell)"
            ],
            "search_keywords": [
                "commercial cleaning companies Ontario",
                "facility services Ontario",
                "janitorial companies Ontario",
                "building maintenance Ontario",
                "cleaning contractor Ontario"
            ]
        },
        "roofing": {
            "primary_icp": {
                "industry": "roofing contractors, roofing companies, roofers",
                "revenue_min": 1000000,
                "revenue_max": 10000000,
                "employees_min": 5,
                "employees_max": 50,
                "years_in_business": 5,
                "geography": "British Columbia, Canada",
                "structure": "owner-operated, independent contractor",
                "stage": "stable growth, profitable"
            },
            "decision_makers": {
                "titles": ["Owner", "General Manager", "Project Manager", "Operations Manager"],
                "authority": "business expansion, equipment investment, acquisition discussions",
                "pain_points": [
                    "Seasonal revenue fluctuation",
                    "Finding reliable crews",
                    "Equipment maintenance costs",
                    "Scaling operations"
                ]
            },
            "buying_signals": [
                "Recently expanded service area",
                "Adding new equipment or crews",
                "Multiple project bids in planning",
                "Active local marketing"
            ],
            "exclusions": [
                "One-person shops (too small)",
                "National chains",
                "Residential-only roofers"
            ],
            "search_keywords": [
                "roofing contractors British Columbia",
                "roofing companies Vancouver",
                "roofers BC",
                "commercial roofing contractors",
                "roof repair contractors"
            ]
        },
        "fitness": {
            "primary_icp": {
                "industry": "gyms, fitness centers, wellness clubs",
                "revenue_min": 500000,
                "revenue_max": 5000000,
                "employees_min": 5,
                "employees_max": 50,
                "years_in_business": 3,
                "geography": "Ontario, Canada",
                "structure": "owner-operated, independent",
                "stage": "growth stage, profitable"
            },
            "decision_makers": {
                "titles": ["Owner", "General Manager", "Founder"],
                "authority": "business strategy, partnership decisions",
                "pain_points": [
                    "Member acquisition",
                    "Retention challenges",
                    "Facility expansion",
                    "Technology integration"
                ]
            },
            "buying_signals": [
                "Recently expanded or renovated",
                "High member churn",
                "Multiple location growth",
                "Social media / online marketing presence"
            ],
            "exclusions": [
                "Corporate fitness chains",
                "Franchise locations",
                "Non-profitable operations"
            ],
            "search_keywords": [
                "gyms Ontario",
                "fitness centers Ontario",
                "personal training studios",
                "wellness clubs Ontario"
            ]
        },
        "investor": {
            "primary_icp": {
                "investor_type": "family offices, private capital, angel investors, HNW individuals",
                "geography": "Ontario, Toronto, GTA",
                "investment_range_min": 500000,
                "investment_range_max": 50000000,
                "focus_industries": [
                    "real estate",
                    "technology",
                    "consumer goods",
                    "business services"
                ],
                "investment_stage": "seed, series a, growth, acquisition"
            },
            "decision_makers": {
                "titles": ["Managing Partner", "Investment Director", "Principal", "Family Office Manager"],
                "authority": "capital deployment, investment decisions",
                "pain_points": [
                    "Deal sourcing",
                    "Due diligence complexity",
                    "Portfolio diversification",
                    "Exit opportunities"
                ]
            },
            "buying_signals": [
                "Active in recent transactions",
                "Speaks at investment conferences",
                "Published investment thesis",
                "Multiple portfolio companies"
            ],
            "exclusions": [
                "Passive investors (no capital to deploy)",
                "Negative investment history",
                "Misaligned investment criteria"
            ],
            "search_keywords": [
                "family offices Toronto",
                "private capital Ontario",
                "angel investors GTA",
                "venture capital Toronto",
                "PE firms Ontario"
            ]
        }
    }

    def build_icp(self, mandate: Dict) -> Dict:
        """
        Build ICP based on mandate type and industry

        Phase 1: Return hardcoded profiles
        """
        industry = mandate.get("industry", "").lower()
        mandate_type = mandate.get("mandate_type", "buy-side")

        # Select ICP template
        if mandate_type == "investor":
            icp_key = "investor"
        elif "roofing" in industry:
            icp_key = "roofing"
        elif "cleaning" in industry or "janitorial" in industry:
            icp_key = "commercial cleaning"
        elif "gym" in industry or "fitness" in industry:
            icp_key = "fitness"
        else:
            icp_key = "commercial cleaning"  # Default fallback

        template = self.ICP_TEMPLATES.get(icp_key, self.ICP_TEMPLATES["commercial cleaning"])

        # Build response
        icp = {
            "mandate_id": mandate.get("mandate_id"),
            "industry": industry,
            "mandate_type": mandate_type,
            "primary_icp": template["primary_icp"],
            "decision_makers": template["decision_makers"],
            "buying_signals": template["buying_signals"],
            "secondary_icps": template.get("secondary_icps", []),
            "exclusions": template["exclusions"],
            "search_keywords": template["search_keywords"],
            "notes": f"ICP built for {icp_key} mandate type",
            "created_at": "2026-06-16T00:00:00Z"
        }

        return icp

def skill_icp_builder(mandate: Dict) -> Dict:
    """
    Main skill function: Build ICP from mandate

    Args:
        mandate: Structured mandate from mandate-intake skill

    Returns:
        ICP profile with decision makers, signals, exclusions, search keywords
    """
    skill = ICPBuilderSkill()
    return skill.build_icp(mandate)

if __name__ == "__main__":
    import sys
    test_mandate = {
        "mandate_id": "test_001",
        "mandate_name": "Cleaning Company Acquisition",
        "mandate_type": "buy-side",
        "industry": "commercial cleaning",
        "geography": ["Ontario"],
        "target_lead_count": 100
    }
    result = skill_icp_builder(test_mandate)
    print(json.dumps(result, indent=2))
