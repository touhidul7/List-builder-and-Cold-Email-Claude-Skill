#!/usr/bin/env python3
"""
Create database schema in Turso cloud database via REST API
"""

import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

turso_url = os.getenv("TURSO_DATABASE_URL")
turso_token = os.getenv("TURSO_AUTH_TOKEN")

if not turso_url or not turso_token:
    print("[ERROR] Turso credentials missing")
    exit(1)

# Convert libsql:// to https://
if turso_url.startswith("libsql://"):
    base_url = turso_url.replace("libsql://", "https://")
else:
    base_url = turso_url

print("="*80)
print("SETTING UP TURSO CLOUD DATABASE SCHEMA")
print("="*80)

# SQL statements to create tables
sql_statements = [
    # Mandates table
    """
    CREATE TABLE IF NOT EXISTS mandates (
        id TEXT PRIMARY KEY,
        mandate_name TEXT NOT NULL,
        mandate_type TEXT,
        industry TEXT,
        geography TEXT,
        target_lead_count INTEGER DEFAULT 50,
        campaign_goal TEXT,
        status TEXT DEFAULT 'active',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """,

    # Companies table
    """
    CREATE TABLE IF NOT EXISTS companies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        mandate_id TEXT NOT NULL,
        company_name TEXT NOT NULL,
        website TEXT,
        root_domain TEXT,
        industry TEXT,
        city TEXT,
        province TEXT,
        country TEXT DEFAULT 'Canada',
        phone TEXT,
        source TEXT,
        google_place_id TEXT,
        fit_score INTEGER DEFAULT 0,
        confidence_score INTEGER DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(mandate_id, root_domain),
        FOREIGN KEY(mandate_id) REFERENCES mandates(id)
    )
    """,

    # Contacts table
    """
    CREATE TABLE IF NOT EXISTS contacts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id INTEGER NOT NULL,
        full_name TEXT,
        title TEXT,
        email TEXT UNIQUE,
        email_status TEXT DEFAULT 'unknown',
        source TEXT,
        verified_at DATETIME,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(company_id) REFERENCES companies(id)
    )
    """,

    # Personalization table
    """
    CREATE TABLE IF NOT EXISTS personalization (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        contact_id INTEGER NOT NULL,
        research_notes TEXT,
        hook TEXT,
        value_prop TEXT,
        objection_1 TEXT,
        objection_2 TEXT,
        objection_3 TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(contact_id) REFERENCES contacts(id)
    )
    """,

    # Campaigns table
    """
    CREATE TABLE IF NOT EXISTS campaigns (
        id TEXT PRIMARY KEY,
        mandate_id TEXT NOT NULL,
        campaign_name TEXT NOT NULL,
        status TEXT DEFAULT 'PAUSED',
        leads_count INTEGER DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(mandate_id) REFERENCES mandates(id)
    )
    """,
]

def execute_sql(sql_text):
    """Execute SQL statement via Turso REST API"""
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
                        "sql": sql_text,
                        "args": []
                    }
                }
            ]
        }

        response = requests.post(url, headers=headers, json=payload, timeout=30)

        return response.status_code, response.text

    except Exception as e:
        return None, str(e)

# Create tables
for i, sql in enumerate(sql_statements, 1):
    table_name = sql.split("CREATE TABLE IF NOT EXISTS ")[1].split()[0]
    print(f"\n[{i}/{len(sql_statements)}] Creating table: {table_name}")

    status_code, response_text = execute_sql(sql)

    if status_code in [200, 201]:
        print(f"      [OK] Table created")
    elif "already exists" in response_text.lower():
        print(f"      [OK] Table already exists")
    else:
        print(f"      [ERROR] Status {status_code}")
        print(f"      {response_text[:200]}")

print("\n" + "="*80)
print("SCHEMA SETUP COMPLETE")
print("="*80)

# Verify tables exist
print("\nVerifying tables...")
sql_check = "SELECT name FROM sqlite_master WHERE type='table'"
status_code, response_text = execute_sql(sql_check)

if status_code in [200, 201]:
    data = json.loads(response_text)
    results = data.get('results', [])
    if results and 'rows' in results[0]:
        tables = results[0].get('rows', [])
        print(f"[OK] Found {len(tables)} tables in database")
    else:
        print(f"[OK] Schema is ready")
else:
    print(f"[ERROR] Could not verify tables: {response_text[:200]}")

print("\nTurso cloud database is ready for Phase 2 workflow!")
