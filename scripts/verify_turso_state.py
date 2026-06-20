#!/usr/bin/env python3
"""
verify_turso_state.py: Quick check of Turso database content and email enrichment status
"""

import requests
import os
from dotenv import load_dotenv

load_dotenv()

turso_url = os.getenv("TURSO_DATABASE_URL")
turso_token = os.getenv("TURSO_AUTH_TOKEN")

base_url = turso_url.replace("libsql://", "https://").rstrip("/")

def query(sql):
    headers = {
        "Authorization": f"Bearer {turso_token}",
        "Content-Type": "application/json"
    }
    payload = {
        "requests": [{
            "type": "execute",
            "stmt": {"sql": sql, "args": []}
        }]
    }
    response = requests.post(f"{base_url}/v2/pipeline", headers=headers, json=payload, timeout=30)
    if response.status_code == 200:
        return response.json().get("results", [{}])[0].get("result", {}).get("rows", [])
    return []

print("\n" + "="*70)
print("TURSO DATABASE VERIFICATION")
print("="*70 + "\n")

# Table counts
print("TABLE SUMMARY:")
companies = query("SELECT COUNT(*) FROM companies")[0][0] if query("SELECT COUNT(*) FROM companies") else 0
contacts = query("SELECT COUNT(*) FROM contacts")[0][0] if query("SELECT COUNT(*) FROM contacts") else 0
mandates = query("SELECT COUNT(*) FROM mandates")[0][0] if query("SELECT COUNT(*) FROM mandates") else 0
campaigns = query("SELECT COUNT(*) FROM campaigns")[0][0] if query("SELECT COUNT(*) FROM campaigns") else 0

print(f"  Companies: {companies}")
print(f"  Contacts:  {contacts}")
print(f"  Mandates:  {mandates}")
print(f"  Campaigns: {campaigns}")
print()

# Email status breakdown
print("EMAIL ENRICHMENT STATUS:")
status_rows = query("""
    SELECT email_status, COUNT(*) as count
    FROM contacts
    GROUP BY email_status
""")
if status_rows:
    for status, count in status_rows:
        print(f"  {status}: {count}")
else:
    print("  (No contacts)")
print()

# Email count
email_rows = query("""
    SELECT
        COUNT(*) as total,
        COUNT(CASE WHEN email IS NOT NULL AND email != '' THEN 1 END) as with_email,
        COUNT(CASE WHEN email IS NULL OR email = '' THEN 1 END) as without_email
    FROM contacts
""")
if email_rows:
    total, with_email, without_email = email_rows[0]
    print("EMAIL COUNT:")
    print(f"  Total contacts: {total}")
    print(f"  With emails: {with_email}")
    print(f"  Without emails: {without_email}")
print()

# Sample data
print("SAMPLE COMPANIES:")
company_rows = query("SELECT company_name, website, phone FROM companies LIMIT 5")
if company_rows:
    for name, website, phone in company_rows:
        print(f"  - {name} ({website}) {phone}")
print()

print("SAMPLE CONTACTS WITH EMAILS:")
contact_rows = query("""
    SELECT full_name, email, email_status
    FROM contacts
    WHERE email IS NOT NULL AND email != ''
    LIMIT 5
""")
if contact_rows:
    for name, email, status in contact_rows:
        print(f"  - {name} ({email}) [{status}]")
else:
    print("  (None found)")
print()

print("="*70 + "\n")
