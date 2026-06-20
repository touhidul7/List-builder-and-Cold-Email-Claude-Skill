# Master Workflow: Dealio AI Phase 1

**Complete end-to-end flow for one mandate**

---

## Step 1: Mandate Intake
**Skill**: `mandate-intake`

**User Input**:
> "Find 100 acquisition targets for a client who wants to buy a cleaning company in Ontario."

**Claude Actions**:
- Ask clarifying questions:
  1. Company size? (revenue, employees)
  2. Specific geographies within Ontario?
  3. Any exclusions? (franchises, one-person ops?)
  4. Decision maker titles?
  5. Budget constraints?
  
**Output**:
```json
{
  "mandate_id": "mandate_001_20260616",
  "mandate_name": "Ontario Cleaning Company Acquisition",
  "mandate_type": "buy-side",
  "industry": "commercial cleaning",
  "geography": "Ontario",
  "target_lead_count": 100,
  "company_size": {
    "revenue_min": 2000000,
    "revenue_max": 50000000,
    "employees_min": 10,
    "employees_max": 100
  },
  "contact_titles": ["Owner", "GM", "Operations Manager"],
  "exclusions": ["franchises", "one-person operations"],
  "campaign_goal": "book acquisition conversation",
  "budget_limit": null
}
```

**Database Action**:
- Insert mandate record into SQLite `mandates` table

**Phase 1 Special**: No cost estimate yet (Phase 2 adds this)

---

## Step 2: ICP Builder
**Skill**: `icp-builder`

**Input**: Mandate JSON from Step 1

**Claude Actions**:
- Define Primary ICP (company & decision-maker profile)
- Define Secondary ICPs (fallback options)
- List exclusions
- Generate search keywords for data sources

**Output**:
```markdown
## Primary ICP
- Industry: Commercial cleaning, janitorial, facility services
- Revenue: $2M–$50M
- Employees: 10–100
- Years in business: 5+ years
- Geography: Ontario, Canada
- Structure: Owner-operated, private
- Decision Makers: Owner, GM, Operations Manager

## Exclusions
- Franchises
- One-person operations
- Residential-only cleaning
- National chains

## Search Queries
- "commercial cleaning companies Ontario"
- "janitorial services Ontario"
- "facility cleaning Ontario"
```

**Phase 1 Special**: Use hardcoded profiles, no external research

---

## Step 3: Lead Source Planner
**Skill**: `lead-source-planner`

**Input**: ICP + mandate

**Claude Actions**:
- Decide which API(s) to use
- Check existing data in SQLite first
- Estimate cost (if Phase 2)
- Choose enrichment strategy

**Output**:
```json
{
  "primary_source": "apify_google_maps",
  "apify_actor": "compass/crawler-google-places",
  "search_queries": ["commercial cleaning Ontario", "janitorial Ontario"],
  "expected_results": 100,
  "email_enrichment_needed": true,
  "email_enrichment_source": "consulti",
  "email_verification_source": "consulti",
  "estimated_cost": {
    "apify": 3.50,
    "enrichment": 15.00,
    "verification": 10.00,
    "total": 28.50
  }
}
```

**Phase 1 Special**: 
- Always recommend cheapest source first
- Mock all cost estimates
- Flag Phase 2 approval step

---

## Step 4: Existing Lead Check
**Skill**: `existing-lead-check`

**Claude Actions**:
- Query SQLite for existing companies/contacts matching:
  - Root domain
  - Company name + city
  - Phone number
  - Email address
- If found: Check age, quality, fit
- If reusable: Flag for reuse instead of re-scraping
- If stale: Mark for re-enrichment

**Output**:
```
Existing records found: 8
├─ 3 Tier 1 leads (valid emails, recent)
├─ 2 Tier 2 leads (valid emails, 6+ months old)
└─ 3 Tier 3 leads (risky emails, old)

Recommendation: 
- Reuse 5 existing high-fit leads (saves cost in Phase 2)
- Scrape additional 95 new leads
- Don't re-enrich old records (use as-is)
```

**Phase 1 Special**: 
- Always shows SQLite lookups
- For fresh database: "No existing records found, proceeding with full scrape"

**Phase 2 Addition**: Will skip paid enrichment for already-enriched leads

---

## Step 5: Lead Sourcing (Scraping)
**Skill**: `apify-google-maps-scraper` (or other source)

**Phase 1 Action**: 
- Call mock lead generator instead of real Apify
- Generate 100 mock companies with realistic names, cities, websites, phone numbers
- Insert into SQLite `companies` table

**Output** (first 5 shown):
```
1. Premier Cleaning Solutions | Toronto | premierclean.ca | (416) 555-0101
2. Sparkling Clean Services | Ottawa | sparklingclean.ca | (613) 555-0202
3. EcoClean Ontario | Hamilton | ecoclean-on.ca | (905) 555-0303
4. Industrial Maintenance Corp | Mississauga | indmaint.ca | (905) 555-0404
5. Professional Building Care | London | procarebuilding.ca | (519) 555-0505
... [100 total]
```

**Database Action**:
- Insert 100 company records
- Set `source = "apify_google_maps"`
- Set initial `fit_score` based on ICP match

---

## Step 6: Email Enrichment
**Skill**: `hunter-email-enrichment` (or consulti in Phase 2)

**Phase 1 Action**:
- Assign mock emails: `firstname.lastname@website`
- Example: John Smith @ premierclean.ca → `john.smith@premierclean.ca`

**Phase 2 Action** (real):
- Check which companies have no emails
- For Tier 1 leads: Call Lemlist API to find real email
- For Tier 2/3: Skip enrichment (save cost)

**Database Action**:
- Insert contact records with emails
- Set `source = "mock_enrichment"` (Phase 1)

---

## Step 7: Email Verification
**Skill**: `email-verification`

**Phase 1 Action**:
- Assign random mock status: `valid` (70%), `risky` (20%), `invalid` (10%)
- Store in SQLite `contacts` table as `email_status`

**Phase 2 Action** (real):
- Call Consulti API to verify each email
- Results: `valid`, `catch_all`, `risky`, `invalid`, `unknown`
- Exclude `invalid` and `unknown` from campaigns
- Flag `catch_all` for manual review
- Exclude `risky` unless manually approved

**Database Action**:
- Update `contacts.email_status`
- Log `verification_provider`
- Log `last_verified_at`

---

## Step 8: Lead Deduplication
**Skill**: `lead-deduplication`

**Claude Actions**:
- Check for duplicates across:
  - Email addresses
  - Root domain (website)
  - Phone number
  - Company name + city
- If duplicate found: Keep highest quality record
- If near-duplicate: Flag for manual review

**Output**:
```
Total leads: 100
Duplicates found: 2
├─ Premier Cleaning (duplicate email)
└─ EcoClean Ontario (same domain, different contact)

Deduped final count: 98 unique leads
```

**Database Action**:
- Mark duplicates as `skipped_duplicate`
- Keep clean 98 records

---

## Step 9: Lead Scoring
**Skill**: `lead-scoring`

**Scoring Factors** (out of 100):
- ICP fit (35%)
- Geography fit (15%)
- Company size fit (15%)
- Contact quality (10%)
- Email quality (10%)
- Source confidence (10%)
- Strategic relevance (5%)

**Tiering**:
- **Tier 1**: 80–100 points → Research deeply + personalize
- **Tier 2**: 60–79 points → Light research + standard copy
- **Tier 3**: 40–59 points → Store only, don't contact
- **Reject**: < 40 points → Delete/archive

**Phase 1 Output**:
```
Tier 1 (80–100): 12 leads ⭐⭐⭐
Tier 2 (60–79):  38 leads ⭐⭐
Tier 3 (40–59):  42 leads ⭐
Rejected (<40):  6 leads ✗

Research effort: Focus on 12 Tier 1 leads
```

**Database Action**:
- Update `companies.fit_score` with calculated score
- Update `companies.priority_tier` (Tier 1/2/3/reject)

---

## Step 10: Best Lead Research
**Skill**: `best-lead-research`

**Phase 1 Action**:
- For each Tier 1 lead: Generate mock research notes
- Mock research includes:
  - Company founding year
  - Employee count
  - Revenue estimate
  - Recent news summary
  - Why it fits the ICP
  - Suggested outreach angle

**Phase 2 Action** (real):
- Use Claude to research company websites
- Search for recent news, LinkedIn posts
- Find "acquisition signals" (expansion, hiring, leadership changes)
- Generate personalized opening lines

**Output**:
```
Lead: Premier Cleaning Solutions

Founded: 2010, Toronto
Employees: 48
Revenue: ~$8M annually

Why it fits:
✓ Regional player, Ontario-focused
✓ Owner-operated structure
✓ Growing (expanded 2x locations in 5 years)
✓ Likely ready for acquisition or partnership

Suggested angle: "Regional consolidation partnership"
```

**Database Action**:
- Insert personalization records for Tier 1 leads
- Store research notes in `personalization.research_notes`

---

## Step 11: Cold Email Strategy
**Skill**: `cold-email-strategy`

**Claude Actions**:
- Define campaign strategy:
  - Who are we emailing? (Tier 1 + select Tier 2)
  - What's the goal? (Book a call, intro, fact-finding)
  - What's the offer? (Consolidation partnership, acquisition)
  - What objections might they raise? (Too busy, not interested, already exploring)
  - Compliance notes (CASL for Canada, unsubscribe link)

**Output**:
```markdown
## Campaign Strategy

**Target Audience**: Tier 1 leads (12) + top Tier 2 (8)

**Goal**: Book 30-minute discovery call about consolidation strategy

**Offer Angle**: "Help regional consolidators like you build multi-unit empires"

**CTA**: "I'd love to share how we've helped similar operators scale faster"

**Objections to Address**:
- "We're not interested in acquisitions" → Share case study of competitor
- "Too busy right now" → Keep it short, respect their time
- "Who are you?" → Credibility: [Add your background]

**Compliance**:
- CASL required (Canadian recipients)
- Unsubscribe link mandatory
- Personal relationship preferred
```

**Phase 1 Special**: Use hardcoded strategy templates

---

## Step 12: Cold Email Copywriting
**Skill**: `cold-email-copywriting`

**Claude Actions** (Phase 1):
- Generate template email sequence (3 emails)
- Create A/B subject lines
- Write opening lines, body, CTA
- Keep it short, personalized, non-pushy

**Phase 2 Actions** (real):
- Use research from Step 10 to personalize
- Reference specific company details, achievements
- Use personalization fields: `{first_name}`, `{company_name}`, `{specific_detail}`

**Output**:
```markdown
## Email 1: Discovery Call

**Subject A**: "Quick question about Premier's growth strategy"
**Subject B**: "Opportunity in Ontario market consolidation"

Body:
Hi John,

I noticed Premier Cleaning has expanded to 3+ locations across Ontario in the past few years. That kind of growth is impressive and suggests you're thinking about scale.

We work with regional cleaning operators on consolidation strategies—not as investors, just as advisors. 

Would you have 20 minutes this week to chat about what works in your market right now?

John [Your name]
---

## Email 2: Follow-up (Day 5)

**Subject**: "Re: Growth strategy for Premier"

Hi John,

Just following up in case the first email got buried. No pressure—just wanted to make sure you saw it.

We've worked with similar operators in your market, and I'd love to share one case study when you have a moment.

Let me know if this is a good time to chat.

John

---

## Email 3: Final (Day 12)

**Subject**: "Last message—no hard feelings"

Hi John,

One last outreach. I realize you might not be in acquisition/consolidation mode right now, and that's totally fine.

If anything changes, feel free to reach out. Happy to help however we can.

Best,
John
```

**Database Action**:
- Store email sequence in campaign record (Phase 2)
- Store personalization fields for mapping

---

## Step 13: Smartlead Campaign Deploy
**Skill**: `smartlead-campaign-deploy`

**Phase 1 Action**:
- Create mock campaign ID
- Print campaign details
- Keep campaign in "PAUSED" status (critical rule)
- Show what Phase 2 will do

**Phase 2 Action** (real):
- Call Smartlead API
- Upload 20 leads (Tier 1 + top Tier 2)
- Assign email sequence
- Map personalization fields
- Set warmup schedule
- Create campaign in PAUSED mode

**Output**:
```
Campaign Created (MOCK)

Campaign ID: MOCK-20260616-Ontario-Clean-001
Campaign Name: Ontario Cleaning Acquisition Outreach
Status: ⏸️ PAUSED (waiting for approval)

Leads Uploaded: 20 (Tier 1 + top Tier 2)
Email Sequence: 3 emails over 12 days
Warmup Status: Not started (paused)

Expected Sends (when launched): 20 emails Day 1, 20 on Day 5, 20 on Day 12

⚠️ IMPORTANT: Campaign is paused. Mark must approve before launch.
```

**Database Action**:
- Insert campaign record with status = "paused"
- Link campaign to mandate

---

## Step 14: Human Approval Gate (Phase 2)

**What Happens**:
- Claude shows summary of campaign
- Mark reviews:
  - Lead quality (sample Tier 1 leads shown)
  - Email copy (subject lines, opening)
  - Campaign strategy
  - Cost estimate (Phase 2)
  
**Mark's Decision**:
- ✅ **APPROVED**: Campaign launches, cost logged
- ❌ **REJECTED**: Campaign stays paused, Claude asks why
  - Option: Edit copy and resubmit
  - Option: Different leads
  - Option: Cancel mandate

**Phase 1 Behavior**: 
- Show approval gate
- Ask "Would you like to launch this campaign?"
- Don't require approval (Phase 1 is safe)

---

## Step 15: Campaign Reporting (Phase 2)
**Skill**: `campaign-reporting`

**Phase 2 Actions** (real):
- Sync results from Smartlead daily
- Track: sent, opened, replied, bounced, interested, meeting booked
- Store in `outreach_events` table
- Update contact status

**Phase 1 Behavior**: 
- Show template
- Log mock events

---

## Phase 1 Complete

When all 15 steps are done:
✅ End-to-end mandate processed
✅ 20 leads ready to email (Tier 1 + top Tier 2)
✅ Campaign created and paused
✅ Full audit trail in SQLite
✅ Zero API charges
✅ Ready to test again with another mandate

---

## Key Phase 1 Rules

1. **All sources mocked**: No real API calls
2. **All costs mocked**: No actual charges
3. **Approval gates visible**: Show where Phase 2 approval will happen
4. **SQLite database**: All data stored locally
5. **Campaign always paused**: Safety first
6. **Deduplication checked**: Before any "paid" action
7. **Tier 1 research**: Only deep research on best leads (save tokens)

---

## Next: Phase 2 Additions

When ready, Phase 2 will add:

✅ Real API calls (Apify, Apollo, Consulti, Lemlist)
✅ Cost approval gates (show cost, require YES/NO)
✅ Budget enforcement (per-mandate cap)
✅ Turso integration (cloud database)
✅ Winnr domain/inbox purchases
✅ CASL compliance (unsubscribe links, etc.)
✅ Result tracking (sync campaign opens, clicks, replies)
