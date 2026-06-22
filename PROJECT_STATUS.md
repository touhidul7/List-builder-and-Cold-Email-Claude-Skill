# Dealio AI — ListBuilder + ColdEmail: Project Status vs SOP

**Prepared for:** Mark / Dealio Advisors
**Date:** 2026-06-22
**Scope:** Current build measured against the SOP (`SOP_ ListBuilder + ColdEmail AI`)

This document explains, honestly and in detail:
1. What the system actually does at each step (and which steps are real vs mocked).
2. Every SOP skill and whether it is **Done**, **Partial**, or **Not built**.
3. The accesses/credentials we need from you to finish and go live.
4. A clear Done vs Remaining feature list.

---

## 1. Executive summary

The system runs end-to-end as a **13-step pipeline** from a plain-English mandate. However, **only 4 of the 13 steps currently call real APIs**. The rest run logic against a **local SQLite database** (`data/dealio_phase1.db`) using mock/template data.

**Genuinely live today (real API path):**
`Apify Google Maps scrape → website email scrape → save to Turso → create PAUSED Smartlead campaign`

**Still mock / placeholder:** scoring, deduplication, Tier-1 research, email strategy, and email copywriting. These run, but they read the local DB and use templates — they are **not yet driven by the real leads just scraped, and the email copy is not AI-written.**

Safety is real: nothing sends, launches, or spends without explicit action — campaigns are always created **paused**.

---

## 2. What happens at each step (real vs mock)

| # | Step | What it actually does | Status |
|---|------|----------------------|--------|
| 1 | Mandate intake | Parses your sentence into industry / geo / count / intent | Mock logic (rules-based) |
| 2 | ICP builder | Builds ideal-customer profile | Mock logic |
| 3 | Lead source planner | Picks a source (currently always Apify) | Mock logic |
| 4 | Existing lead check | Queries DB for duplicates before paying | Real query, **local DB only** |
| 5 | **Apify scraping** | Real Google Maps scrape via Apify SDK | ✅ **REAL API** |
| 6 | **Website email scraper** | Visits each scraped site, extracts public emails | ✅ **REAL** (replaces Lemlist/Hunter) |
| 7 | Deduplication | Removes dupes — but reads **local DB, not the leads just scraped** | Mock / disconnected |
| 8 | Lead scoring | Scores & tiers — off local DB, partly randomized | Mock / disconnected |
| 9 | Tier-1 research | Returns canned research templates | Mock (template text) |
| 10 | Email strategy | Static angle / CTA / compliance | Mock |
| 11 | Email copywriting | **Fill-in-the-blank templates, not AI-written** | Mock / disconnected |
| 12 | **Turso sync** | Pushes mandate + real leads to Turso cloud DB | ✅ **REAL** |
| 13 | **Smartlead campaign** | Creates a **PAUSED** campaign (up to 20 leads) | ✅ **REAL** (needs API key — see §5) |

**Two gaps worth flagging:**
- **Steps 7–11 don't see the scraped leads.** They're called with only the mandate and read `dealio_phase1.db`, so scoring/research/copy aren't based on the companies Apify just found. The real leads do flow to Turso (12) and Smartlead (13).
- **Email copy is templated, not Claude-generated.** No AI call exists yet for copywriting or research.

---

## 3. SOP skill-by-skill status

The SOP (section 10) specifies 19 core skills plus 3 add-ons. Current state:

| SOP skill | Status | Notes |
|-----------|--------|-------|
| mandate-intake | ✅ Done (mock) | Works; rules-based parser, not AI |
| icp-builder | ✅ Done (mock) | Works |
| lead-source-planner | ✅ Done (mock) | Always selects Apify; no real source routing yet |
| existing-lead-check | ✅ Done | Real dedupe query, but against local DB (should be Turso) |
| apify-google-maps-scraper | ✅ **Done (real)** | Live via Apify SDK |
| apify-leads-finder | ❌ Not built | Empty folder; needed for B2B/investor email leads |
| apollo-lead-puller | ❌ Not built | Empty folder |
| consulti-b2b-lead-puller | ❌ Not built | Not present |
| consulti-local-business-puller | ❌ Not built | Not present (US local businesses) |
| hunter-email-enrichment | ⚠️ Partial | Real code exists but **no API key**, and not wired into the pipeline |
| email-verification | ⚠️ Partial | Mock only. SOP wants Consulti → MillionVerifier; neither integrated |
| lead-deduplication | ⚠️ Partial | Works but on local DB, disconnected from scraped leads |
| lead-scoring | ⚠️ Partial | Works but on local DB, partly randomized |
| best-lead-research | ⚠️ Partial | Returns templates, not real research |
| cold-email-strategy | ✅ Done (mock) | Static output |
| cold-email-copywriting | ⚠️ Partial | Template-based, not AI-written |
| winnr-domain-inbox-provisioning | ❌ Not built | No domain/inbox buying skill |
| smartlead-campaign-deploy | ✅ **Done (real)** | Creates paused campaigns (needs key) |
| campaign-reporting | ❌ Not built | Empty folder; no reply/open/result sync from Smartlead → Turso |
| **Add-on:** cost-approval-gate | ⚠️ Partial | `cost_approvals` table exists + it's a written guardrail, but **no automated gate/skill** — approval is manual today |
| **Add-on:** investor-directory-miner | ❌ Not built | Google-search/investor-mining workflow not present |
| **Add-on:** website-email-scraper | ✅ **Done (real)** | Extra skill we built; powers the live email enrichment |

---

## 4. Database status

The local schema is **complete** and matches the SOP. Tables present in `data/dealio_phase1.db`:

`mandates`, `companies`, `contacts`, `personalization`, `campaigns`, `outreach_events`, `domains`, `inboxes`, `cost_approvals`

- ✅ Schema is correct and full (including SOP add-on tables for domains, inboxes, and cost approvals).
- ⚠️ Most pipeline steps still read/write the **local** SQLite file. Only the dedicated sync step (12) pushes to **Turso cloud**. To be fully cloud-native, steps 4, 7, 8 should read/write Turso directly.

---

## 5. What we need from you to go live (accesses & subscriptions)

| Tool | Purpose | Current state | Needed for | Priority |
|------|---------|---------------|-----------|----------|
| **Apify** | Lead scraping (Google Maps + leads-finder) | ✅ Key set (free $5 credit) | Live scraping at scale | **Paid plan when free credit runs out** |
| **Turso** | Cloud database | ✅ URL + token set | Cloud storage / dedupe | Done |
| **Smartlead** | Cold-email campaigns | ❌ **API key empty in `.env`** | Steps 13 to work at all | **HIGH — blocks campaigns** |
| **Smartlead sending setup** | Real sending inboxes | ❌ Not configured | Actually sending email | **HIGH** — see note below |
| **Hunter.io** | Email enrichment (fallback) | ❌ No key | Filling missing emails | Medium (or skip — website scraper covers basics) |
| **Consulti** | B2B/local leads + email verification (SOP-preferred) | ❌ No account/key | SOP source priority + verification | Medium (Phase 2) |
| **MillionVerifier** | Backup email verification | ❌ No key | Verification fallback | Medium (Phase 2) |
| **Apollo** | Investor / executive contacts | ❌ No key | Investor mandates | Low (Phase 2) |
| **Winnr.app** | Buying domains + inboxes via API | ❌ No key/account | Provisioning sending infra | Low (Phase 2) |
| **Claude API key** (or run via Claude Code) | AI copywriting + research | ❌ Not set | Making steps 9 & 11 real | Medium |

**Smartlead sending — important:** the code currently hardcodes `outreach@dealio.com` / `replies@dealio.com`. For anything to actually send you need, inside Smartlead:
- One or more **connected sending inboxes** on a domain you own,
- Those inboxes **warmed up**,
- **SPF, DKIM, DMARC** set on the sending domain (or mail goes to spam),
- Tell us the real sender + reply-to addresses so we replace the placeholders.

**Note on Lemlist vs Hunter:** the SOP/your comments preferred Lemlist for enrichment. We replaced it with a free **website email scraper** because Lemlist's finder needs a linked LinkedIn account. A Lemlist key is set but no longer used by the pipeline. Let us know if you want Lemlist or Hunter wired back in.

---

## 6. Done vs Remaining — feature list

### ✅ Done (working today)
- Mandate intake → ICP → source plan → existing-lead check (planning chain)
- Real Apify Google Maps scraping
- Real website email enrichment
- Real Turso cloud sync
- Real Smartlead **paused** campaign creation (once key is added)
- Complete local DB schema (all SOP tables incl. domains/inboxes/cost_approvals)
- Lead scoring, dedup, research, strategy, copy — *as mock/template workflows*
- "Safe by default" guardrails (paused campaigns, manual approval, dedupe-before-pay rule)
- Claude Code usage guide + production checklist docs

### 🚧 Remaining (to be fully SOP-compliant)
1. **Connect steps 7–11 to the real scraped leads** (currently disconnected from local DB).
2. **Real AI email copywriting + Tier-1 research** (replace templates; needs Claude API).
3. **Real email verification** — Consulti → MillionVerifier (SOP requirement; currently mock).
4. **Smartlead live sending setup** — add API key, real inboxes, domain auth.
5. **Additional lead sources** — apify-leads-finder, Apollo, Consulti (B2B + US local).
6. **Hunter enrichment** wired in as the missing-email fallback.
7. **campaign-reporting** — sync Smartlead results (opens/replies/bounces) back to Turso.
8. **cost-approval-gate as an automated skill** (today it's a manual rule, not enforced in code).
9. **winnr-domain-inbox-provisioning** — buy domains/inboxes via API (Phase 2).
10. **investor-directory-miner** — Google-search investor mining workflow (Phase 2).
11. **Streamlit dashboard** — *listed as done previously, but no dashboard code exists.* To be built or removed from scope.
12. **Move pipeline reads/writes from local SQLite to Turso** for true cloud operation.
13. **Scrape business phone numbers** for your planned SMS / voicemail / AI-calling add-on.
14. **Move code to a Git repository** under `mark@dealioadvisors.com` (you requested this).

---

## 7. Recommended order of next steps

1. **Add `SMART_LEAD_API_KEY` + set up Smartlead inboxes/domain auth** → unblocks real campaigns.
2. **Wire steps 7–11 to the scraped leads + add real AI copy/research** → makes output genuinely useful.
3. **Add real email verification (Consulti / MillionVerifier)** → SOP compliance before sending.
4. **Build out extra sources (leads-finder, Apollo, Consulti)** as Phase 2 budgets allow.
5. **Add campaign-reporting + Winnr + investor miner** to complete the SOP.

---

*Honest-status note: items previously marked "done" that are actually mock or missing — Streamlit dashboard (missing), cost-approval-gate (manual, not automated), and the lead-enrichment/verification/copywriting "real" flows (still mock/template) — are called out above so scope and remaining budget are clear.*
