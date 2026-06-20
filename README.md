# Dealio AI: ListBuilder + ColdEmail System

**Phase 1 (Dry-Run / Mock Mode)**

An intelligent lead generation and cold outreach automation system for acquisition targets and investor leads.

## What This Does

Advisors type a mandate into Claude Code:
> "Find 100 acquisition targets for a client who wants to buy a cleaning company in Ontario."

The system:
- ✓ Clarifies the mandate
- ✓ Builds the target profile (ICP)
- ✓ Plans data sources (Apify, Apollo, Consulti)
- ✓ Pulls leads (mock in Phase 1)
- ✓ Deduplicates and verifies emails
- ✓ Scores leads (Tier 1, 2, 3)
- ✓ Researches only best leads
- ✓ Writes personalized cold email copy
- ✓ Creates paused Smartlead campaigns
- → Phase 2: Real API integrations and cost approval gates

## Phase 1 Features

- **Dry-run mode**: No real API calls, no charges
- **Local SQLite database**: Fast iteration, no Turso needed yet
- **Mock integrations**: Simulates Apify, Apollo, Consulti, Hunter
- **Complete workflow**: Full end-to-end experience
- **Cost tracking**: Ready for Phase 2 approval gates

## Project Structure

```
dealio-ai-originator/
├── .env                          # API keys (Apify, Lemlist, Turso)
├── README.md                      # This file
├── skills/                        # Claude Code skills (Phase 1: dry-run mode)
│   ├── mandate-intake/
│   ├── icp-builder/
│   ├── lead-source-planner/
│   ├── existing-lead-check/
│   ├── apify-google-maps-scraper/
│   ├── apify-leads-finder/
│   ├── apollo-lead-puller/
│   ├── consulti-lead-puller/
│   ├── hunter-email-enrichment/
│   ├── email-verification/
│   ├── lead-deduplication/
│   ├── lead-scoring/
│   ├── best-lead-research/
│   ├── cold-email-strategy/
│   ├── cold-email-copywriting/
│   ├── smartlead-campaign-deploy/
│   └── campaign-reporting/
├── scripts/                       # Helper scripts
│   ├── setup_turso_schema.py      # Initialize database
│   ├── mock_lead_generator.py     # Phase 1: Generate fake leads
│   ├── dedupe_leads.py
│   ├── score_leads.py
│   └── export_to_csv.py
├── data/
│   ├── raw/                       # Raw lead exports
│   ├── processed/                 # Cleaned/deduplicated leads
│   └── exports/                   # Campaign exports for Smartlead
└── docs/
    ├── sop.md                     # Full system SOP
    └── phase1-checklist.md        # Phase 1 acceptance criteria
```

## Setup

### 1. Create local database
```bash
python scripts/setup_turso_schema.py
```

### 2. Test a mandate
Ask Claude Code:
> "Find 25 commercial cleaning companies in Ontario for acquisition."

Expected Phase 1 output:
- ✓ Clarified mandate
- ✓ ICP profile (company size, revenue, geography)
- ✓ Mock lead list (25 companies with names, websites, cities)
- ✓ Deduped records (no duplicates)
- ✓ Scored leads (Tier 1, 2, 3)
- ✓ Research on top 5 Tier 1 leads
- ✓ Email sequence (3 cold emails)
- ✓ Paused Smartlead campaign ready (in Phase 2)
- ✓ Data stored in SQLite

### 3. (Later) Sync to Turso
When Phase 2 starts, use Turso credentials in `.env`.

## Key Rules (Phase 1)

✓ **Always check for duplicates first** before "paying" (in Phase 2, real charges)
✓ **Use sources in priority order**: Apify → Consulti → Hunter → Apollo
✓ **Verify all emails** before campaign (mock in Phase 1, real in Phase 2)
✓ **Score leads**: Tier 1 (80–100) research deeply, Tier 2 (60–79) lightly, Tier 3 skip
✓ **Create campaigns in paused mode** — no auto-launch
✓ **Research only best leads** to save Claude tokens
✓ **Cost approval required** before any paid action (Phase 2)

## Phase 1 Dry-Run Behavior

| Action | Phase 1 | Phase 2 |
|--------|---------|---------|
| Apify scraping | Mock 25–100 leads | Real Apify API |
| Email enrichment | Mock emails | Hunter/Consulti API |
| Email verification | Mock status (valid/risky/invalid) | Consulti/MillionVerifier API |
| Domain purchase | Mock domains | Winnr API purchase |
| Smartlead upload | Mock campaign ID | Real Smartlead API |
| Charges | $0 | Real costs (with approval) |

## Next Steps (Phase 2)

When ready to go live:
1. Add real API keys to `.env`
2. Enable cost approval gates
3. Switch from mock to real integrations
4. Sync SQLite to Turso
5. Test with small mandates before scaling

## Questions?

Refer to `SOP_ ListBuilder + ColdEmail AI (1).docx` for full specifications.

---

**Built for**: Dealio Advisors
**Status**: Phase 1 (Dry-Run)
**Last Updated**: 2026-06-16
