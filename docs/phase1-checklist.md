# Phase 1 Completion Checklist

**Status**: In Progress
**Phase**: 1 (Dry-Run / Mock Mode)
**Target**: Full workflow end-to-end with zero API charges

---

## ✓ Core Project Setup

- [x] Project folder structure created
- [x] `.env` configured with Apify + Turso tokens
- [x] Local SQLite database schema (`data/dealio_phase1.db`)
- [x] README with setup instructions
- [ ] Push to GitHub repository (when ready)

---

## ✓ Database & Data Layer

- [x] Turso schema created (mandates, companies, contacts, campaigns, etc.)
- [x] Unique indexes for deduplication (root_domain, email, google_place_id)
- [x] Local SQLite for Phase 1 (no charges)
- [ ] Test database inserts (run `setup_turso_schema.py`)
- [ ] Mock lead generator working

---

## Claude Code Skills — Phase 1 (Dry-Run)

### Mandate & Planning
- [ ] **mandate-intake**: Ask clarifying questions, structure mandate
  - Input: "Find 100 cleaning companies in Ontario"
  - Output: Structured mandate JSON with type, industry, geography, budget
  - Phase 1: No API calls

- [ ] **icp-builder**: Define ideal customer profile
  - Output: Primary ICP, secondary ICPs, exclusions, target titles
  - Phase 1: Mock ICP (hardcoded profiles)

- [ ] **lead-source-planner**: Decide which source to use
  - Logic: Use Apify first (cheapest), then Consulti, then Hunter
  - Phase 1: Always recommend mock source (no real APIs)

### Lead Sourcing (All Mock in Phase 1)
- [ ] **existing-lead-check**: Query SQLite for duplicates before "buying"
  - Check: company name, website, email, phone, Google place ID
  - Phase 1: No actual API calls, just database lookups

- [ ] **apify-google-maps-scraper**: Mock Apify scraper
  - Phase 1: Return 25–100 mock companies
  - Real Phase 2: Call actual Apify API with `compass/crawler-google-places`

- [ ] **apify-leads-finder**: Mock leads finder
  - Phase 1: Return mock B2B leads with emails
  - Real Phase 2: Call actual Apify `code_crafter/leads-finder`

- [ ] **apollo-lead-puller**: Mock Apollo
  - Phase 1: Disabled (wait until Phase 2)
  - Real Phase 2: Call Apollo API for professional contacts

- [ ] **consulti-lead-puller**: Mock Consulti
  - Phase 1: Disabled (wait until Phase 2)
  - Real Phase 2: Call Consulti API

### Email Enrichment & Verification (All Mock in Phase 1)
- [ ] **hunter-email-enrichment**: Mock Hunter (or use Lemlist in Phase 2)
  - Phase 1: Assign mock emails (firstname.lastname@domain)
  - Real Phase 2: Call Lemlist API for missing emails

- [ ] **email-verification**: Mock verification
  - Phase 1: Assign random status (valid/catch_all/risky/invalid)
  - Real Phase 2: Call Consulti or MillionVerifier API

### Lead Processing
- [ ] **lead-deduplication**: Remove duplicates
  - Check: email, root_domain, phone, company name + city
  - Phase 1: Working with mock leads in SQLite

- [ ] **lead-scoring**: Score 0–100, tier Tier 1/2/3
  - Tier 1: 80–100 (research + personalize)
  - Tier 2: 60–79 (light research)
  - Tier 3: 40–59 (store only)
  - Below 40: reject
  - Factors: ICP fit (35%), geography (15%), size (15%), contact quality (10%), email quality (10%), source confidence (10%), strategic relevance (5%)

- [ ] **best-lead-research**: Research only Tier 1 leads
  - Phase 1: Generate mock research notes
  - Real Phase 2: Use Claude for deep research

### Email & Campaign
- [ ] **cold-email-strategy**: Define campaign strategy
  - Audience, goal, offer angle, CTA, objections, compliance notes

- [ ] **cold-email-copywriting**: Write email sequence
  - 3–4 emails with A/B subject lines, openers, CTA
  - Phase 1: Mock sequence (canned templates)
  - Real Phase 2: Use Claude to generate personalized copy

- [ ] **smartlead-campaign-deploy**: Mock Smartlead upload
  - Phase 1: Generate mock campaign ID (no real upload)
  - Real Phase 2: Call Smartlead API, upload leads, add sequence

- [ ] **campaign-reporting**: Mock result tracking
  - Phase 1: Log campaign created
  - Real Phase 2: Sync opens, clicks, replies from Smartlead

---

## Test Mandate (Phase 1 Acceptance Test)

Run this end-to-end in Phase 1:

```
User: "Find 25 commercial cleaning companies in Ontario for acquisition."
```

### Expected Phase 1 Output:

✓ **Mandate Clarification**
```
Mandate Type: Buy-side acquisition target list
Industry: Commercial Cleaning
Geography: Ontario, Canada
Target Lead Count: 25
Campaign Goal: Book acquisition conversation
```

✓ **ICP Profile**
```
Primary: $2M–$50M revenue, 10–100 employees, owner-operated
Secondary: Established players with acquisition history
Exclusions: Franchises, one-person operations, residential-only
Contact Titles: Owner, GM, Operations Manager
```

✓ **Lead Source Plan**
```
Primary: Apify Google Maps scraper (free/cheap)
Backup: Mock Consulti (Phase 2)
Email Enrichment: Mock Hunter (Phase 2 uses Lemlist)
Verification: Mock Consulti/MillionVerifier (Phase 2)
```

✓ **Mock Leads Pulled** (25 companies)
```
1. Premier Cleaning Solutions, Toronto, ON | Contact: John Smith
2. Sparkling Clean Services, Ottawa, ON | Contact: Sarah Johnson
... (25 total)
```

✓ **Deduplication**
```
✓ Checked SQLite for existing records
✓ No duplicates found
✓ 25 new records inserted
```

✓ **Lead Scoring & Tiering**
```
Tier 1 (80–100): 8 leads → Research + personalize
Tier 2 (60–79): 12 leads → Light research
Tier 3 (40–59): 5 leads → Store only
Rejected (<40): 0 leads
```

✓ **Research on Top Tier 1 Leads**
```
Lead: Premier Cleaning Solutions
- Founded: 2015, 45 employees, $8M annual revenue
- Market: Commercial office cleaning, light industrial
- Recent news: Expanded Toronto operations
- Why fit: Growing regional player, owner-operator, acquisition-ready profile
- Suggested angle: "Acquisition consolidation strategy"
```

✓ **Email Sequence Generated** (mock)
```
Subject Line A: "Quick question about Premier's growth plans"
Subject Line B: "Opportunity for cleaning consolidation in Toronto"

Email 1: Opening → Research credibility → Ask conversation
Email 2: Follow-up → Share relevant case study → CTA
Email 3: Final → Urgency → Last call

Unsubscribe: [REQUIRED - add in Phase 2]
CASL Compliance: [ADD IN PHASE 2 - Canadian recipients]
```

✓ **Campaign Created in Paused Mode**
```
Campaign ID: mock-20260616-001
Campaign Name: Ontario Cleaning Acquisition Outreach
Status: PAUSED
Lead Count: 25
Email Sequence: 3 emails
Approval Required: ✓ YES
```

✓ **Data Stored in SQLite**
```
Database: data/dealio_phase1.db
- 1 mandate record
- 25 company records
- 25 contact records
- 25 personalization records
- 1 campaign record (paused)
```

---

## Phase 1 Success Criteria

✓ Can run one complete mandate end-to-end
✓ Zero API charges (all mocks)
✓ All 16 skills functional (in dry-run mode)
✓ Database schema working
✓ Deduplication preventing fake duplicates
✓ Lead scoring tiering leads correctly
✓ Email sequence generation working
✓ Campaign created (paused mode enforced)
✓ Full audit trail in SQLite

---

## Phase 2 Ready (Later)

Once Phase 1 is complete, Phase 2 will:

1. **Real API Integration**
   - Switch mock sources to real Apify, Apollo, Consulti, Lemlist APIs
   - Real email verification with Consulti/MillionVerifier
   - Real Smartlead campaign upload

2. **Cost Approval Gates**
   - Claude shows cost estimate before each paid action
   - Mark approves or rejects (YES/NO)
   - Actual costs logged to cost_approvals table
   - Budget cap enforcement per mandate

3. **Turso Sync**
   - Migrate SQLite data to Turso (if keeping historical)
   - Real Turso writes for new mandates
   - Cloud-based data access

4. **Winnr Integration**
   - Domain + inbox purchases
   - Real cost approval before buying
   - SMTP credential management

5. **Production Readiness**
   - CASL compliance for Canadian recipients
   - Email unsubscribe links
   - Campaign result tracking
   - Deal outcome tracking

---

## Assignments

| Task | Owner | Status |
|------|-------|--------|
| Create Claude Skills (16 total) | [TBD] | In Progress |
| Test end-to-end mandate | Mark | Pending |
| Document skill inputs/outputs | [TBD] | Pending |
| Set up GitHub repo | Mark | Pending |
| Push Phase 1 code | Mark | Pending |
| Phase 2 planning | Mark + Dev | Later |

---

**Last Updated**: 2026-06-16
**Target Completion**: Phase 1 complete, Phase 2 gates added
