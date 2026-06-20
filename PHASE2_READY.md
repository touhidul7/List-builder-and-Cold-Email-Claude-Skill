# Phase 2: Real APIs Ready ✅

**Status**: Ready to test with real Apify, Lemlist, Turso, and Smartlead APIs

## Credentials Configured ✅

Your `.env` file has:
- ✅ `APIFY_API_TOKEN` - Apify lead scraping
- ✅ `LEMLIST_API_KEY` - Lemlist email enrichment  
- ✅ `TURSO_DATABASE_URL` - Turso cloud database
- ✅ `TURSO_AUTH_TOKEN` - Turso authentication
- ✅ `SMARTLEAD_API_KEY` - Smartlead campaigns

## Phase 2 Features

### Real Apify Google Maps Scraping
- File: `skills/apify-google-maps-scraper/skill_real.py`
- Scrapes actual Google Maps businesses
- Returns: company names, websites, phones, emails
- Uses: `compass/crawler-google-places` actor

### Real Lemlist Email Enrichment
- File: `skills/hunter-email-enrichment/skill_real.py`
- Finds missing emails via Lemlist API
- Enriches Tier 1 + Tier 2 leads
- Updates Turso with found emails

### Turso Cloud Sync
- File: `scripts/turso_integration.py`
- Saves mandates to cloud
- Saves leads to cloud
- Real-time database access

### Smartlead Campaign Upload
- File: `scripts/smartlead_integration.py`
- Creates campaigns (always PAUSED)
- Uploads leads for outreach
- Personal name/email/company mapping

## How to Run Phase 2

```bash
cd "C:\Users\USER\OneDrive\Desktop\List buiilder and Outreach skills"

# Run Phase 2 workflow with your mandate
python scripts/orchestrate_workflow_phase2.py "Find 25 commercial cleaning companies in Ontario"
```

## What Happens

1. **Mandate** → Parsed and structured
2. **ICP** → Customer profile defined
3. **Source Plan** → Apify selected
4. **Apify** → Real API scrapes Google Maps leads
5. **Lemlist** → Real API enriches missing emails
6. **Dedup** → Removes duplicates
7. **Scoring** → Tiers leads 1-3
8. **Research** → Studies top leads
9. **Copy** → Generates email sequence
10. **Turso** → Saves everything to cloud database ☁️
11. **Smartlead** → Creates campaign (PAUSED) ⏸️

## Workflow Output

```
Step 5: REAL Lead Scraping (Apify API)...
  [OK] Scraped 25 leads

Step 6: REAL Email Enrichment (Lemlist API)...
  [OK] Enriched 8 emails

Step 12: Sync to Turso Cloud Database...
  [OK] Synced to Turso

Step 13: Upload Campaign to Smartlead...
  [OK] Campaign created: campaign_xyz123 (PAUSED)

Next: Review and approve campaign in Smartlead
```

## Cost Control (Phase 2)

Each workflow step shows cost before executing:

```
[Cost] Apify scrape: $3.50
[Cost] Lemlist enrichment: ~$0.50 per email
[Cost] Turso: Included in your plan
[Cost] Smartlead: Based on your plan
```

## Important Notes

⚠️ **Campaign Safety**: All campaigns created in PAUSED mode
- Manual review required before launch
- No automatic sends
- Time to customize email copy

⚠️ **Email Verification**: Phase 2 omits verification step
- Can add Consulti verification if needed
- Current workflow: Lemlist enrichment only

⚠️ **Turso Credentials**: Verify `.env` has correct tokens
- Test: `python -c "import os; print(os.getenv('TURSO_DATABASE_URL'))"`

## Test Run Example

```bash
# Test with 25 leads
python scripts/orchestrate_workflow_phase2.py "Find 25 cleaning companies in Ontario"

# Test with investors
python scripts/orchestrate_workflow_phase2.py "Find family office investors in Toronto"

# Test with custom mandate
python scripts/orchestrate_workflow_phase2.py "Your mandate here"
```

## Files Created for Phase 2

```
skills/apify-google-maps-scraper/skill_real.py       - Real Apify
skills/hunter-email-enrichment/skill_real.py         - Real Lemlist
scripts/turso_integration.py                         - Turso cloud sync
scripts/smartlead_integration.py                     - Smartlead upload
scripts/orchestrate_workflow_phase2.py               - Phase 2 orchestrator
```

## Troubleshooting

**Apify API fails:**
- Check `APIFY_API_TOKEN` in `.env`
- Verify Apify account has credits
- Check internet connection

**Lemlist API fails:**
- Check `LEMLIST_API_KEY` in `.env`
- Verify Lemlist account has active plan
- Fallback: Uses existing emails

**Turso connection fails:**
- Check `TURSO_DATABASE_URL` and `TURSO_AUTH_TOKEN`
- Verify Turso database is accessible
- Fallback: Logs to SQLite

**Smartlead upload fails:**
- Check `SMARTLEAD_API_KEY` in `.env`
- Verify Smartlead account active
- Campaign still created in PAUSED mode

---

**Ready for Phase 2!** 🚀

Next step: Run workflow with your mandate
```bash
python scripts/orchestrate_workflow_phase2.py "Your mandate here"
```
