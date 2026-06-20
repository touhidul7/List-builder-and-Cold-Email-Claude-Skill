#!/usr/bin/env python3
"""
cold-email-copywriting skill: Write email sequence

Phase 1: Mock template-based sequences
Phase 2: Real Claude-based personalized copy
"""

import json
from typing import Dict

class ColdEmailCopywritingSkill:
    TEMPLATES = {
        "buy-side": {
            "email_1": {
                "subject_a": "Quick question about {company}'s growth plans",
                "subject_b": "Opportunity for {company} to consolidate in {region}",
                "body": """Hi {first_name},

I noticed {company} has expanded to multiple locations across {region}. That kind of growth suggests you're thinking about scale.

We work with regional operators like you on consolidation strategies—not as investors, just advisors.

Would you have 20 minutes this week to chat about what's working in your market right now?

Best,
[Your Name]""",
                "unsubscribe": "[Unsubscribe](#unsubscribe)"
            },
            "email_2": {
                "subject": "Re: {company} growth strategy",
                "body": """Hi {first_name},

Just following up in case the first email got buried. No pressure—just wanted to make sure you saw it.

We've worked with similar operators in {region}, and I'd love to share one case study when you have a moment.

Let me know if this is a good time to chat.

Best,
[Your Name]""",
                "unsubscribe": "[Unsubscribe](#unsubscribe)"
            },
            "email_3": {
                "subject": "Last message—no hard feelings",
                "body": """Hi {first_name},

One last outreach. I realize you might not be in acquisition/consolidation mode right now, and that's totally fine.

If anything changes, feel free to reach out. Happy to help however we can.

Best,
[Your Name]""",
                "unsubscribe": "[Unsubscribe](#unsubscribe)"
            }
        }
    }

    def write_sequence(self, mandate: Dict) -> Dict:
        """
        Write email sequence

        Phase 1: Use templates
        """
        mandate_type = mandate.get("mandate_type", "buy-side")
        industry = mandate.get("industry", "")

        template_key = "buy-side"  # Simplify for Phase 1
        templates = self.TEMPLATES.get(template_key, self.TEMPLATES["buy-side"])

        return {
            "mandate_id": mandate.get("mandate_id"),
            "sequence": {
                "email_1": {
                    "day": 0,
                    "subject_variants": [
                        templates["email_1"]["subject_a"],
                        templates["email_1"]["subject_b"]
                    ],
                    "body": templates["email_1"]["body"],
                    "cta": "Book a call"
                },
                "email_2": {
                    "day": 5,
                    "subject": templates["email_2"]["subject"],
                    "body": templates["email_2"]["body"],
                    "cta": "Schedule a follow-up"
                },
                "email_3": {
                    "day": 12,
                    "subject": templates["email_3"]["subject"],
                    "body": templates["email_3"]["body"],
                    "cta": "One last message"
                }
            },
            "personalization_fields": [
                "{first_name}",
                "{company}",
                "{region}",
                "{title}"
            ],
            "compliance": {
                "casl_compliant": True,
                "unsubscribe_required": True,
                "requires_personal_relationship": True
            },
            "created_at": "2026-06-16T00:00:00Z"
        }

def skill_cold_email_copywriting(mandate: Dict) -> Dict:
    """
    Main skill function: Write email sequence

    Args:
        mandate: Structured mandate

    Returns:
        3-email sequence with subject lines and body copy
    """
    skill = ColdEmailCopywritingSkill()
    return skill.write_sequence(mandate)

if __name__ == "__main__":
    test_mandate = {
        "mandate_id": "test_001",
        "mandate_type": "buy-side"
    }
    result = skill_cold_email_copywriting(test_mandate)
    print(json.dumps(result, indent=2))
