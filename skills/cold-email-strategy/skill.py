#!/usr/bin/env python3
"""
cold-email-strategy skill: Define campaign strategy

Phase 1: Hardcoded strategy templates
"""

import json
from typing import Dict

class ColdEmailStrategySkill:
    STRATEGY_TEMPLATES = {
        "buy-side": {
            "audience": "Tier 1 + top Tier 2 leads (20-30 prospects)",
            "goal": "Book 30-minute discovery call about business growth/consolidation",
            "offer_angle": "Help regional operators build multi-unit empires",
            "cta": "I'd love to share how we've helped similar operators scale faster",
            "objections": [
                {
                    "objection": "We're not interested in acquisitions",
                    "response": "No pressure—this is for operators exploring growth strategies"
                },
                {
                    "objection": "Too busy right now",
                    "response": "Quick 20 min call, totally respect your time"
                },
                {
                    "objection": "Who are you?",
                    "response": "We've helped regional consolidators in your market"
                }
            ],
            "compliance": [
                "CASL required (Canadian recipients)",
                "Unsubscribe link mandatory",
                "Personal relationship preferred"
            ]
        },
        "investor": {
            "audience": "Tier 1 investors (family offices, HNW, PE)",
            "goal": "Introduce investment opportunity and gauge interest",
            "offer_angle": "Unique investment thesis aligned with investor focus",
            "cta": "Happy to share more details and discuss investment terms",
            "objections": [
                {
                    "objection": "Not our focus area",
                    "response": "Understand—this might not fit your mandate"
                },
                {
                    "objection": "Too early / too late",
                    "response": "We're flexible on timing"
                }
            ],
            "compliance": [
                "Accredited investor verification may be required",
                "Clear investment disclaimer",
                "NDA recommended"
            ]
        }
    }

    def build_strategy(self, mandate: Dict) -> Dict:
        """
        Build campaign strategy based on mandate type

        Phase 1: Return hardcoded template
        """
        mandate_type = mandate.get("mandate_type", "buy-side")
        industry = mandate.get("industry", "")

        template_key = "investor" if mandate_type == "investor" else "buy-side"
        strategy = self.STRATEGY_TEMPLATES[template_key].copy()

        return {
            "mandate_id": mandate.get("mandate_id"),
            "mandate_type": mandate_type,
            "campaign_strategy": strategy,
            "email_sequence_count": 3,
            "sequence_timing": {
                "email_1": "Day 0 (send)",
                "email_2": "Day 5 (follow-up)",
                "email_3": "Day 12 (final)"
            },
            "created_at": "2026-06-16T00:00:00Z"
        }

def skill_cold_email_strategy(mandate: Dict) -> Dict:
    """
    Main skill function: Build email campaign strategy

    Args:
        mandate: Structured mandate

    Returns:
        Campaign strategy with goal, angle, CTA, objections
    """
    skill = ColdEmailStrategySkill()
    return skill.build_strategy(mandate)

if __name__ == "__main__":
    test_mandate = {
        "mandate_id": "test_001",
        "mandate_type": "buy-side",
        "industry": "commercial cleaning"
    }
    result = skill_cold_email_strategy(test_mandate)
    print(json.dumps(result, indent=2))
