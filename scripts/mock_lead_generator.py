#!/usr/bin/env python3
"""
Phase 1: Generate mock leads for testing without API charges
Simulates Apify, Apollo, Consulti, Hunter responses
"""

import sqlite3
import random
import json
from datetime import datetime
from typing import List, Dict

# Mock company data for Canada (cleaning, gyms, garden centres)
MOCK_COMPANIES = {
    "cleaning": [
        {"name": "Premier Cleaning Solutions", "city": "Toronto", "province": "ON", "website": "premierclean.ca"},
        {"name": "Sparkling Clean Services", "city": "Ottawa", "province": "ON", "website": "sparklingclean.ca"},
        {"name": "EcoClean Ontario", "city": "Hamilton", "province": "ON", "website": "ecoclean-on.ca"},
        {"name": "Industrial Maintenance Corp", "city": "Mississauga", "province": "ON", "website": "indmaint.ca"},
        {"name": "Professional Building Care", "city": "London", "province": "ON", "website": "procarebuilding.ca"},
        {"name": "Metro Cleaning Systems", "city": "Brampton", "province": "ON", "website": "metroclean.ca"},
        {"name": "Pure Solutions Janitorial", "city": "Kitchener", "province": "ON", "website": "pure-janitorial.ca"},
        {"name": "SmartClean Services", "city": "Windsor", "province": "ON", "website": "smartclean-windsor.ca"},
        {"name": "CleanFirst Commercial", "city": "Waterloo", "province": "ON", "website": "cleanfirst.ca"},
        {"name": "Total Facility Services", "city": "Oakville", "province": "ON", "website": "totalfacility.ca"},
    ],
    "gym": [
        {"name": "FitHub Toronto", "city": "Toronto", "province": "ON", "website": "fithubtoronto.ca"},
        {"name": "Peak Performance Fitness", "city": "Mississauga", "province": "ON", "website": "peakfitness.ca"},
        {"name": "Strength & Wellness Club", "city": "Brampton", "province": "ON", "website": "strengthwellness.ca"},
        {"name": "Elite Athletic Center", "city": "Hamilton", "province": "ON", "website": "eliteathletic.ca"},
        {"name": "Community Fitness Hub", "city": "London", "province": "ON", "website": "communityfitness.ca"},
    ]
}

MOCK_TITLES = [
    "Owner", "General Manager", "Managing Director", "Operations Manager",
    "Vice President", "Director of Operations", "President", "CEO"
]

MOCK_FIRST_NAMES = ["John", "Sarah", "Michael", "Emma", "David", "Lisa", "James", "Patricia"]
MOCK_LAST_NAMES = ["Smith", "Johnson", "Brown", "Williams", "Davis", "Miller", "Wilson", "Moore"]

def generate_mock_leads(mandate_type: str, industry: str, geography: str, count: int) -> List[Dict]:
    """Generate mock leads based on mandate"""
    leads = []

    # Map industry to mock data key
    industry_lower = industry.lower()
    if "gym" in industry_lower or "fitness" in industry_lower or "wellness" in industry_lower:
        company_pool = MOCK_COMPANIES.get("gym", [])
    else:
        company_pool = MOCK_COMPANIES.get(industry_lower, MOCK_COMPANIES.get("cleaning", []))

    if not company_pool:
        company_pool = list(MOCK_COMPANIES.values())[0]

    # Expand pool if needed
    multiplier = max(1, (count // len(company_pool)) + 2)
    base_pool = company_pool * multiplier

    for i in range(min(count, len(base_pool))):
        company = base_pool[i].copy()
        contact_first = random.choice(MOCK_FIRST_NAMES)
        contact_last = random.choice(MOCK_LAST_NAMES)

        lead = {
            "company_name": company["name"],
            "website": company["website"],
            "root_domain": company["website"].replace("www.", "").replace(".ca", ""),
            "city": company["city"],
            "province": company["province"],
            "country": "Canada",
            "industry": industry,
            "phone": f"(+1) {random.randint(200, 900)}-{random.randint(200, 900)}-{random.randint(1000, 9999)}",
            "contact_name": f"{contact_first} {contact_last}",
            "contact_title": random.choice(MOCK_TITLES),
            "email": f"{contact_first.lower()}.{contact_last.lower()}@{company['website'].replace('www.', '')}",
            "source": random.choice(["apify_google_maps", "mock_directory", "consultation"]),
            "fit_score": random.randint(60, 100),
            "confidence_score": random.randint(70, 100),
        }
        leads.append(lead)

    return leads[:count]

def insert_mock_leads(mandate_id: str, leads: List[Dict], db_path: str = "data/dealio_phase1.db"):
    """Insert mock leads into SQLite database"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    inserted = 0
    for lead in leads:
        try:
            # Insert company
            cursor.execute("""
                INSERT OR IGNORE INTO companies
                (mandate_id, company_name, website, root_domain, industry, city, province, country, phone, source, fit_score, confidence_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                mandate_id,
                lead["company_name"],
                lead["website"],
                lead["root_domain"],
                lead["industry"],
                lead["city"],
                lead["province"],
                lead["country"],
                lead["phone"],
                lead["source"],
                lead["fit_score"],
                lead["confidence_score"],
            ))

            # Get company ID
            cursor.execute("SELECT id FROM companies WHERE root_domain = ?", (lead["root_domain"],))
            company_id = cursor.fetchone()[0]

            # Insert contact
            cursor.execute("""
                INSERT INTO contacts
                (company_id, full_name, title, email, email_status, source)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                company_id,
                lead["contact_name"],
                lead["contact_title"],
                lead["email"],
                random.choice(["valid", "risky", "unknown"]),  # Phase 1: mock verification
                lead["source"],
            ))

            inserted += 1
        except sqlite3.IntegrityError:
            pass  # Skip duplicates

    conn.commit()
    conn.close()
    return inserted

def score_leads(mandate_id: str, db_path: str = "data/dealio_phase1.db"):
    """Score all leads and tier them"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # In Phase 1, we use random scores; in Phase 2 use real scoring
    cursor.execute("""
        SELECT c.id, c.email_status, co.fit_score
        FROM contacts c
        JOIN companies co ON c.company_id = co.id
        WHERE co.mandate_id = ?
    """, (mandate_id,))

    contacts = cursor.fetchall()

    for contact_id, email_status, base_fit in contacts:
        # Mock scoring: 0-100
        icp_fit = base_fit  # 35%
        geography_fit = random.randint(70, 100)  # 15%
        size_fit = random.randint(60, 100)  # 15%
        contact_quality = 90 if email_status == "valid" else 60  # 10%
        email_quality = 90 if email_status == "valid" else 40  # 10%
        source_confidence = random.randint(70, 100)  # 10%
        strategic_relevance = random.randint(60, 100)  # 5%

        total_score = (
            (icp_fit * 0.35) +
            (geography_fit * 0.15) +
            (size_fit * 0.15) +
            (contact_quality * 0.10) +
            (email_quality * 0.10) +
            (source_confidence * 0.10) +
            (strategic_relevance * 0.05)
        )

        if total_score >= 80:
            tier = "Tier 1"
        elif total_score >= 60:
            tier = "Tier 2"
        else:
            tier = "Tier 3"

        # In Phase 1, we just show scores; Phase 2 stores them
        cursor.execute("""
            UPDATE companies SET fit_score = ? WHERE id = (SELECT company_id FROM contacts WHERE id = ?)
        """, (int(total_score), contact_id))

    conn.commit()
    conn.close()

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python mock_lead_generator.py <mandate_id> [industry] [count]")
        sys.exit(1)

    mandate_id = sys.argv[1]
    industry = sys.argv[2] if len(sys.argv) > 2 else "cleaning"
    count = int(sys.argv[3]) if len(sys.argv) > 3 else 25

    print(f"Generating {count} mock leads for {industry}...")
    leads = generate_mock_leads("acquisition", industry, "Ontario", count)
    inserted = insert_mock_leads(mandate_id, leads)
    score_leads(mandate_id)
    print(f"✓ Inserted {inserted} leads into database")
