#!/usr/bin/env python3
"""
Setup Turso database schema for Dealio AI ListBuilder + ColdEmail system
Phase 1: Dry-run mode with mock integrations
"""

import os
from dotenv import load_dotenv

load_dotenv()

TURSO_URL = os.getenv("TURSO_DATABASE_URL")
TURSO_TOKEN = os.getenv("TURSO_AUTH_TOKEN")

# For Phase 1, we'll use SQLite locally and sync to Turso later
# This allows testing without spending API credits

SQL_SCHEMA = """
-- Mandates: Client acquisition requests
CREATE TABLE IF NOT EXISTS mandates (
  id TEXT PRIMARY KEY DEFAULT (hex(randomblob(16))),
  mandate_name TEXT NOT NULL,
  mandate_type TEXT,
  industry TEXT,
  geography TEXT,
  target_lead_count INTEGER,
  campaign_goal TEXT,
  budget_cap REAL,
  status TEXT DEFAULT 'active',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Companies: Target companies
CREATE TABLE IF NOT EXISTS companies (
  id TEXT PRIMARY KEY DEFAULT (hex(randomblob(16))),
  mandate_id TEXT REFERENCES mandates(id),
  company_name TEXT NOT NULL,
  website TEXT,
  root_domain TEXT,
  industry TEXT,
  city TEXT,
  province TEXT,
  country TEXT,
  phone TEXT,
  source TEXT,
  source_url TEXT,
  google_place_id TEXT,
  apollo_company_id TEXT,
  consulti_company_id TEXT,
  apify_run_id TEXT,
  fit_score INTEGER,
  confidence_score INTEGER,
  priority_tier TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Contacts: People at target companies
CREATE TABLE IF NOT EXISTS contacts (
  id TEXT PRIMARY KEY DEFAULT (hex(randomblob(16))),
  company_id TEXT REFERENCES companies(id),
  full_name TEXT,
  title TEXT,
  email TEXT,
  email_status TEXT,
  phone TEXT,
  source TEXT,
  apollo_contact_id TEXT,
  consulti_contact_id TEXT,
  verification_provider TEXT,
  last_verified_at DATETIME,
  last_enriched_at DATETIME,
  previously_contacted BOOLEAN DEFAULT 0,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Personalization: Research and outreach notes
CREATE TABLE IF NOT EXISTS personalization (
  id TEXT PRIMARY KEY DEFAULT (hex(randomblob(16))),
  contact_id TEXT REFERENCES contacts(id),
  opening_line TEXT,
  fit_rationale TEXT,
  outreach_angle TEXT,
  suggested_cta TEXT,
  research_notes TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Campaigns: Smartlead campaign tracking
CREATE TABLE IF NOT EXISTS campaigns (
  id TEXT PRIMARY KEY DEFAULT (hex(randomblob(16))),
  mandate_id TEXT REFERENCES mandates(id),
  smartlead_campaign_id TEXT,
  campaign_name TEXT,
  campaign_status TEXT DEFAULT 'paused',
  email_sequence_count INTEGER,
  lead_count INTEGER,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Outreach events: Campaign results
CREATE TABLE IF NOT EXISTS outreach_events (
  id TEXT PRIMARY KEY DEFAULT (hex(randomblob(16))),
  contact_id TEXT REFERENCES contacts(id),
  campaign_id TEXT REFERENCES campaigns(id),
  event_type TEXT,
  event_date DATETIME DEFAULT CURRENT_TIMESTAMP,
  notes TEXT
);

-- Domains: Cold email sending domains
CREATE TABLE IF NOT EXISTS domains (
  id TEXT PRIMARY KEY DEFAULT (hex(randomblob(16))),
  domain_name TEXT UNIQUE NOT NULL,
  provider TEXT DEFAULT 'winnr',
  status TEXT,
  purchase_date DATETIME DEFAULT CURRENT_TIMESTAMP,
  renewal_date DATETIME,
  campaign_id TEXT REFERENCES campaigns(id),
  notes TEXT
);

-- Inboxes: Email inboxes for sending
CREATE TABLE IF NOT EXISTS inboxes (
  id TEXT PRIMARY KEY DEFAULT (hex(randomblob(16))),
  domain_id TEXT REFERENCES domains(id),
  email_address TEXT UNIQUE NOT NULL,
  provider TEXT DEFAULT 'winnr',
  smartlead_sender_id TEXT,
  status TEXT,
  warmup_status TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Cost approvals: Track spending
CREATE TABLE IF NOT EXISTS cost_approvals (
  id TEXT PRIMARY KEY DEFAULT (hex(randomblob(16))),
  mandate_id TEXT REFERENCES mandates(id),
  action_type TEXT,
  action_description TEXT,
  provider TEXT,
  estimated_cost REAL,
  actual_cost REAL,
  estimated_credits INTEGER,
  approval_status TEXT DEFAULT 'pending',
  approved_by TEXT,
  approved_at DATETIME,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  notes TEXT
);

-- Create unique indexes for deduplication
CREATE UNIQUE INDEX IF NOT EXISTS idx_company_root_domain ON companies(root_domain) WHERE root_domain IS NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS idx_contact_email ON contacts(email) WHERE email IS NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS idx_google_place ON companies(google_place_id) WHERE google_place_id IS NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS idx_apollo_company ON companies(apollo_company_id) WHERE apollo_company_id IS NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS idx_consulti_company ON companies(consulti_company_id) WHERE consulti_company_id IS NOT NULL;
"""

def setup_local_db():
    """Setup local SQLite database for Phase 1 testing"""
    import sqlite3

    db_path = "data/dealio_phase1.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Execute schema
    for statement in SQL_SCHEMA.split(";"):
        if statement.strip():
            cursor.execute(statement)

    conn.commit()
    conn.close()
    print(f"[OK] Local database created: {db_path}")

if __name__ == "__main__":
    setup_local_db()
    print("\n[OK] Phase 1 database schema ready")
    print("  Database: data/dealio_phase1.db (SQLite)")
    print("  Turso: Will sync in Phase 2")
