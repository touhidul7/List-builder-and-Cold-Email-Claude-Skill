#!/usr/bin/env python3
"""
mandate-intake skill: Structure advisor's mandate request

Phase 1: Ask clarifying questions, return structured mandate JSON
"""

import json
import sqlite3
import uuid
from datetime import datetime
from typing import Dict, Optional

class MandateIntakeSkill:
    def __init__(self, db_path: str = "data/dealio_phase1.db"):
        self.db_path = db_path
        self.clarifying_questions = [
            "What type of mandate is this? (acquisition targets / investor leads / seller contacts / partnership)",
            "How many leads do you need? (25, 50, 100, 500?)",
            "What's the geographic focus? (province/region/country?)",
            "Any company size preferences? (revenue range, employee count?)",
            "Who should we target? (Owner, GM, Operations Manager, CFO?)",
            "Are there any exclusions? (franchises, national chains, etc.?)",
            "What's the campaign goal? (book a call, send intro, request meeting?)",
            "Any budget constraints?"
        ]

    def structure_mandate(self, user_input: str, answers: Optional[Dict] = None) -> Dict:
        """
        Parse user input and clarifying question answers into structured mandate.

        Phase 1: Accepts flexible input, asks for clarification as needed
        """

        # Extract key info from user input (simple heuristic parsing)
        mandate = {
            "mandate_id": f"mandate_{uuid.uuid4().hex[:8]}_{datetime.now().strftime('%Y%m%d')}",
            "mandate_name": user_input[:80],  # First 80 chars as name
            "mandate_type": "buy-side",  # Default, can override
            "industry": "",
            "geography": [],
            "countries": ["Canada"],  # Default
            "target_lead_count": 100,  # Default
            "company_size": {
                "revenue_min": None,
                "revenue_max": None,
                "employees_min": None,
                "employees_max": None
            },
            "contact_titles": [],
            "exclusions": [],
            "campaign_goal": "book acquisition conversation",
            "budget_limit": None,
            "notes": "",
            "created_at": datetime.now().isoformat(),
            "status": "pending_clarification"
        }

        # Parse user input for keywords
        input_lower = user_input.lower()

        # Detect mandate type
        if "invest" in input_lower or "capital" in input_lower or "fund" in input_lower:
            mandate["mandate_type"] = "investor"
        elif "sell" in input_lower or "exit" in input_lower:
            mandate["mandate_type"] = "sell-side"
        else:
            mandate["mandate_type"] = "buy-side"

        # Detect industry (simple matching)
        industry_map = {
            "cleaning": "commercial cleaning",
            "gym": "fitness",
            "restaurant": "food service",
            "salon": "beauty services",
            "plumbing": "plumbing services",
            "hvac": "hvac services",
            "accounting": "accounting services",
            "roofing": "roofing services"
        }
        for keyword, industry in industry_map.items():
            if keyword in input_lower:
                mandate["industry"] = industry
                break

        # Detect geography
        if "ontario" in input_lower:
            mandate["geography"] = ["Ontario"]
        elif "british columbia" in input_lower or "bc" in input_lower:
            mandate["geography"] = ["British Columbia"]
        elif "vancouver" in input_lower:
            mandate["geography"] = ["Vancouver", "British Columbia"]
        elif "toronto" in input_lower:
            mandate["geography"] = ["Toronto", "Ontario"]
        elif "canada" in input_lower:
            mandate["geography"] = ["Canada"]

        # Detect target count
        import re
        numbers = re.findall(r'\d+', user_input)
        if numbers:
            count = int(numbers[0])
            if 20 <= count <= 1000:
                mandate["target_lead_count"] = count

        # Apply answers from clarifying questions if provided
        if answers:
            if "industry" in answers and answers["industry"]:
                mandate["industry"] = answers["industry"]
            if "geography" in answers and answers["geography"]:
                mandate["geography"] = answers["geography"] if isinstance(answers["geography"], list) else [answers["geography"]]
            if "target_count" in answers and answers["target_count"]:
                mandate["target_lead_count"] = int(answers["target_count"])
            if "titles" in answers and answers["titles"]:
                mandate["contact_titles"] = answers["titles"] if isinstance(answers["titles"], list) else [answers["titles"]]
            if "exclusions" in answers and answers["exclusions"]:
                mandate["exclusions"] = answers["exclusions"] if isinstance(answers["exclusions"], list) else [answers["exclusions"]]
            if "budget" in answers and answers["budget"]:
                try:
                    mandate["budget_limit"] = float(answers["budget"])
                except:
                    pass
            if "goal" in answers and answers["goal"]:
                mandate["campaign_goal"] = answers["goal"]

        # Validate
        if not mandate["industry"]:
            return {
                "status": "needs_clarification",
                "questions": ["What industry are we targeting?"],
                "partial_mandate": mandate
            }

        if not mandate["geography"]:
            return {
                "status": "needs_clarification",
                "questions": ["What geographic region?"],
                "partial_mandate": mandate
            }

        mandate["status"] = "ready"
        return mandate

    def save_mandate(self, mandate: Dict) -> str:
        """Save mandate to SQLite database, return mandate_id"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO mandates
                (id, mandate_name, mandate_type, industry, geography, target_lead_count, campaign_goal, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                mandate["mandate_id"],
                mandate["mandate_name"],
                mandate["mandate_type"],
                mandate["industry"],
                ",".join(mandate.get("geography", [])),
                mandate["target_lead_count"],
                mandate["campaign_goal"],
                mandate["status"],
                mandate["created_at"]
            ))
            conn.commit()
            conn.close()
            return mandate["mandate_id"]
        except Exception as e:
            conn.close()
            raise Exception(f"Failed to save mandate: {str(e)}")

def skill_mandate_intake(user_input: str, answers: Optional[Dict] = None) -> Dict:
    """
    Main skill function: Process user mandate request

    Args:
        user_input: User's mandate description
        answers: Dict of answers to clarifying questions

    Returns:
        Structured mandate JSON or clarifying questions needed
    """
    skill = MandateIntakeSkill()
    mandate = skill.structure_mandate(user_input, answers)

    if mandate.get("status") == "ready":
        mandate_id = skill.save_mandate(mandate)
        mandate["mandate_id"] = mandate_id
        mandate["saved"] = True

    return mandate

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        user_input = " ".join(sys.argv[1:])
        result = skill_mandate_intake(user_input)
        print(json.dumps(result, indent=2))
    else:
        print("Usage: python skill.py \"<mandate description>\"")
