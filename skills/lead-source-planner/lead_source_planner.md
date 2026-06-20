# lead-source-planner

Decide which lead source to use based on mandate type, industry, and geography.

## Purpose
Choose the most cost-effective data source that will get us the leads we need with the least waste.

## Decision Logic

### For Local Canadian Businesses (Cleaning, Gyms, Restaurants, etc.)
**Priority Order:**
1. **Apify Google Maps Scraper** (Cheapest, ~$3 per run)
   - Use: Local businesses, service companies, retail
   - Output: 50–300 local companies with names, websites, phone, Google Maps URLs
   - Limitation: Often missing emails
   
2. **Consulti Email Finder** (Paid, when email needed)
   - Use: Enrich Google Maps results with emails
   - Cost: Per email found (~$0.50–$2)
   - Limitation: Not all businesses findable
   
3. **Hunter.io** (Paid, backup only)
   - Use: Only if Consulti unavailable
   - Cost: Per email
   - Limitation: Less reliable for local businesses
   
4. **Apollo** (Avoid for local businesses)
   - Use: Professional contacts only, not good for local service businesses

### For B2B / Professional Leads
**Priority Order:**
1. **Apify Leads Finder** (Moderate cost)
   - Use: Finding contacts with emails already included
   - Output: Contacts with names, titles, companies, emails
   
2. **Consulti B2B Database** (Paid)
   - Use: When emails are critical
   - Cost: Per lead or per export
   
3. **Apollo** (Higher cost, Phase 2)
   - Use: Strategic buyers, PE contacts, executives
   - Cost: Subscription or per-contact reveal
   - Phase 1: Disabled

### For Investor Mandates
**Priority Order:**
1. **Google Search Mining** (Free)
   - Use: Family office lists, investor directories, articles
   - Output: Names, firms, websites
   - Cost: Apify scraping of search results
   
2. **Consulti B2B** (Paid enrichment)
   - Use: Verify contact emails for investors
   
3. **Apollo** (Phase 2)
   - Use: Professional investor profiles

## Input (from icp-builder)
```json
{
  "industry": "commercial cleaning",
  "geography": "Ontario",
  "mandate_type": "buy-side",
  "company_size": {"revenue_min": 2000000, "revenue_max": 50000000}
}
```

## Output
```json
{
  "primary_source": "apify_google_maps",
  "apify_actor": "compass/crawler-google-places",
  "search_queries": [
    "commercial cleaning companies Ontario",
    "janitorial services Ontario",
    "facility cleaning Ontario"
  ],
  "expected_results": 100,
  "email_enrichment_source": "consulti_email_finder",
  "email_enrichment_triggers": {
    "use_when": "Google Maps result has no email",
    "skip_for": "Tier 3 leads (not worth the cost)"
  },
  "email_verification_source": "consulti",
  "backup_verification": "millionverifier",
  "estimated_cost": {
    "apify": 3.50,
    "email_enrichment": 15.00,
    "email_verification": 10.00,
    "total": 28.50
  },
  "phase_1_mode": "mock_all_sources"
}
```

## Rules for Phase 1
- Always recommend Apify first for local businesses
- Mock all sources (no real API calls)
- Estimate costs but don't charge
- Flag when Phase 2 will need approval

## Rules for Phase 2
- Show cost estimate before proceeding
- Require approval if over budget
- Only enrich high-fit leads (Tier 1 + high Tier 2)
- Check SQLite for existing leads first (avoid duplicate charges)

## Phase 1 Outputs
- ✓ Recommended source
- ✓ Expected lead count
- ✓ Mock cost estimate
- ✓ Search queries to use
- ✓ Email enrichment triggers

## Next Steps
→ `existing-lead-check` (check SQLite for duplicates)
→ `apify-google-maps-scraper` (pull leads)
