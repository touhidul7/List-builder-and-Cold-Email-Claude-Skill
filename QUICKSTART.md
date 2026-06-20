# Phase 1 Quick Start

## 1. Initialize Database
```bash
python scripts/setup_turso_schema.py
```
✓ Creates `data/dealio_phase1.db` with all tables

## 2. Test with a Mandate

Ask Claude Code:
```
Find 25 commercial cleaning companies in Ontario for acquisition.
```

## 3. Expected Flow

Claude will:
1. ✅ Clarify mandate details
2. ✅ Build ICP profile
3. ✅ Choose Apify as data source
4. ✅ Check SQLite for existing leads (first run: none found)
5. ✅ Generate 25 mock companies
6. ✅ Generate mock emails
7. ✅ Mock verify emails
8. ✅ Deduplicate (check for duplicates)
9. ✅ Score leads (Tier 1, 2, 3)
10. ✅ Research top Tier 1 leads
11. ✅ Write email sequence
12. ✅ Create paused Smartlead campaign
13. ✅ Store everything in SQLite

## 4. Check the Database

```bash
# Connect to SQLite
sqlite3 data/dealio_phase1.db

# List tables
.tables

# Query mandates
SELECT * FROM mandates;

# Query companies for a mandate
SELECT company_name, city, fit_score, priority_tier 
FROM companies 
ORDER BY fit_score DESC 
LIMIT 10;

# Query contacts for a company
SELECT c.full_name, c.email, c.email_status, co.company_name
FROM contacts c
JOIN companies co ON c.company_id = co.id
LIMIT 5;
```

## 5. Run Again (Test Duplicate Detection)

Ask Claude Code:
```
Find 30 commercial cleaning companies in Toronto specifically.
```

Claude should:
- Find 8 existing records from first run
- Reuse those 8
- Add 22 new leads
- Show: "Reusing 8 existing leads, scraping 22 new leads"

## 6. View Workflow

See full step-by-step flow in: `docs/WORKFLOW.md`

## 7. Phase 1 Checklist

View what's done and what's pending in: `docs/phase1-checklist.md`

---

## Next Steps

When Phase 1 is complete, Phase 2 will add:
- Real API calls (instead of mock)
- Cost approval gates (before spending)
- Turso cloud integration
- Winnr domain/inbox purchases
- Campaign result tracking

For now, Phase 1 = **zero cost, full end-to-end testing**
