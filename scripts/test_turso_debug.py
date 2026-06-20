#!/usr/bin/env python3
"""
Debug Turso connectivity and test lead insertion
"""

import os
import sys
import requests
import json
from dotenv import load_dotenv

load_dotenv()

turso_url = os.getenv("TURSO_DATABASE_URL")
turso_token = os.getenv("TURSO_AUTH_TOKEN")

if not turso_url or not turso_token:
    print("[ERROR] Turso credentials missing")
    print(f"  TURSO_DATABASE_URL: {turso_url[:20]}..." if turso_url else "  TURSO_DATABASE_URL: NOT SET")
    print(f"  TURSO_AUTH_TOKEN: {turso_token[:20]}..." if turso_token else "  TURSO_AUTH_TOKEN: NOT SET")
    sys.exit(1)

# Convert libsql:// to https://
if turso_url.startswith("libsql://"):
    base_url = turso_url.replace("libsql://", "https://")
else:
    base_url = turso_url

print("="*80)
print("TURSO CONNECTIVITY DEBUG")
print("="*80)
print(f"\nDatabase URL: {base_url[:50]}...")
print(f"Token: {turso_token[:30]}...")

# Test 1: Simple SELECT query
print("\n[Test 1] Simple SELECT query")
try:
    url = f"{base_url.rstrip('/')}/v2/pipeline"

    headers = {
        "Authorization": f"Bearer {turso_token}",
        "Content-Type": "application/json"
    }

    payload = {
        "requests": [
            {
                "type": "execute",
                "stmt": {
                    "sql": "SELECT COUNT(*) as count FROM companies",
                    "args": []
                }
            }
        ]
    }

    response = requests.post(url, headers=headers, json=payload, timeout=30)
    print(f"  Status: {response.status_code}")

    if response.status_code in [200, 201]:
        data = response.json()
        print(f"  [OK] Response: {str(data)[:200]}")
    else:
        print(f"  [ERROR] {response.text[:300]}")

except Exception as e:
    print(f"  [ERROR] {str(e)[:200]}")

# Test 2: INSERT a test lead
print("\n[Test 2] INSERT test lead")
try:
    url = f"{base_url.rstrip('/')}/v2/pipeline"

    headers = {
        "Authorization": f"Bearer {turso_token}",
        "Content-Type": "application/json"
    }

    turso_args = [
        {"type": "text", "value": "test_mandate_001"},
        {"type": "text", "value": "Test Gym Toronto"},
        {"type": "text", "value": "https://testgym.ca"},
        {"type": "text", "value": "testgym"},
        {"type": "text", "value": "Toronto"},
        {"type": "text", "value": "416-555-0001"},
        {"type": "text", "value": "test_source"},
        {"type": "text", "value": "test_place_id_001"},
        {"type": "integer", "value": "75"}
    ]

    payload = {
        "requests": [
            {
                "type": "execute",
                "stmt": {
                    "sql": """
                        INSERT OR IGNORE INTO companies
                        (mandate_id, company_name, website, root_domain, city, phone, source, google_place_id, fit_score)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    "args": turso_args
                }
            }
        ]
    }

    response = requests.post(url, headers=headers, json=payload, timeout=30)
    print(f"  Status: {response.status_code}")

    if response.status_code in [200, 201]:
        data = response.json()
        print(f"  [OK] INSERT successful: {str(data)[:200]}")
    else:
        print(f"  [ERROR] {response.text[:500]}")

except Exception as e:
    print(f"  [ERROR] {str(e)[:200]}")

# Test 3: Check actual lead data to see what might fail
print("\n[Test 3] Sample lead from Apify")
sample_leads = [
    {
        "company_name": "GoodLife Fitness North York",
        "website": "https://www.goodlifefitness.com/clubs/club.186.html",
        "phone": "+1 416-222-9500",
        "city": "Toronto",
        "source": "apify_google_maps_sdk",
        "google_place_id": "ChIJdUz-cQ4tK4gRNOd2FAwWR1w",
        "fit_score": 75
    }
]

for lead in sample_leads:
    print(f"\n  Lead: {lead['company_name']}")
    print(f"  Website: {lead.get('website', 'N/A')}")
    print(f"  Phone: {lead.get('phone', 'N/A')}")

    try:
        url = f"{base_url.rstrip('/')}/v2/pipeline"

        headers = {
            "Authorization": f"Bearer {turso_token}",
            "Content-Type": "application/json"
        }

        website = lead.get("website", "")
        root_domain = website.replace("www.", "").replace(".ca", "").replace(".com", "") if website else ""

        turso_args = [
            {"type": "text", "value": "test_mandate_phase2"},
            {"type": "text", "value": lead.get("company_name")},
            {"type": "text", "value": website},
            {"type": "text", "value": root_domain},
            {"type": "text", "value": lead.get("city", "Toronto")},
            {"type": "text", "value": lead.get("phone", "")},
            {"type": "text", "value": lead.get("source", "apify")},
            {"type": "text", "value": lead.get("google_place_id", "")},
            {"type": "integer", "value": str(lead.get("fit_score", 75))}
        ]

        payload = {
            "requests": [
                {
                    "type": "execute",
                    "stmt": {
                        "sql": """
                            INSERT OR IGNORE INTO companies
                            (mandate_id, company_name, website, root_domain, city, phone, source, google_place_id, fit_score)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        "args": turso_args
                    }
                }
            ]
        }

        response = requests.post(url, headers=headers, json=payload, timeout=30)

        if response.status_code in [200, 201]:
            print(f"    [OK] Inserted successfully")
        else:
            print(f"    [ERROR] Status {response.status_code}")
            error_text = response.text[:300]
            print(f"    Details: {error_text}")

    except Exception as e:
        print(f"    [ERROR] {str(e)[:200]}")

print("\n" + "="*80)
