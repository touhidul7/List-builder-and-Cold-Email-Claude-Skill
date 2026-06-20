# Using the ListBuilder + ColdEmail Skill in Claude Code

This guide explains how to run the Dealio AI **ListBuilder + ColdEmail** system from inside
Claude Code. You drive the whole workflow with a single plain-English *mandate* — Claude turns
that into a structured request, scrapes leads, enriches and scores them, writes the email
sequence, and creates a **paused** Smartlead campaign for your review.

---

## 1. What this skill does

Type a mandate like:

> *"Find 50 commercial cleaning companies in Ontario for acquisition."*

…and the system runs a 13-step pipeline:

| Step | Skill | What it does |
|------|-------|--------------|
| 1 | `mandate-intake` | Parses your request into a structured mandate (type, industry, geography, count) |
| 2 | `icp-builder` | Builds the Ideal Customer Profile |
| 3 | `lead-source-planner` | Picks the data source (Apify → Consulti → Hunter → Apollo) |
| 4 | `existing-lead-check` | Checks the DB for duplicates **before** spending money |
| 5 | `apify-google-maps-scraper` | Scrapes real leads (Apify Google Maps) |
| 6 | `website-email-scraper` | Finds real emails on lead websites |
| 7 | `lead-deduplication` | Removes duplicates by email / domain / phone |
| 8 | `lead-scoring` | Scores 0–100 and tiers leads (1 / 2 / 3) |
| 9 | `best-lead-research` | Deep-researches only Tier 1 leads (saves tokens) |
| 10 | `cold-email-strategy` | Defines angle, CTA, objections, compliance |
| 11 | `cold-email-copywriting` | Writes a 3-email sequence |
| 12 | `turso-integration` | Syncs mandate + leads to the Turso cloud DB |
| 13 | `smartlead-campaign-deploy` | Creates the Smartlead campaign — **always PAUSED** |

> **Safety:** Campaigns are never auto-launched. They are created paused so you can review the
> copy and lead list before anything sends.

---

## 2. Two modes — Phase 2 is the default

| Mode | Orchestrator | API calls | Cost |
|------|--------------|-----------|------|
| **Phase 2 — Real APIs (DEFAULT)** | `scripts/orchestrate_workflow_phase2.py` | Apify, website scrape, Turso, Smartlead | Real |
| **Phase 1 — Dry run (on request only)** | `scripts/orchestrate_workflow.py` | All mocked | $0 |

**Phase 2 is primary and runs by default** — just give Claude a mandate and it uses real APIs.
You do **not** need to say "use Phase 2." Phase 1 is only used when you explicitly ask for a
dry run / mock / "don't spend money" (handy for testing the flow logic for free).

---

## 3. One-time setup

### a. Install dependencies
```bash
pip install python-dotenv requests apify-client
```

### b. Configure API keys
Copy the example file and fill in your keys (Phase 2 only):
```bash
cp .env.example .env
```
`.env` keys:
```
APIFY_API_TOKEN=        # Apify lead scraping
LEMLIST_API_KEY=        # (optional) email enrichment
TURSO_DATABASE_URL=     # Turso cloud database
TURSO_AUTH_TOKEN=       # Turso auth
SMART_LEAD_API_KEY=     # Smartlead campaigns  (note the underscore in SMART_LEAD)
```
> The Smartlead key is read as `SMART_LEAD_API_KEY` (with a fallback to `SMARTLEAD_API_KEY`).
> Keep the spelling from `.env.example`.

### c. Initialize the local database (Phase 1)
```bash
python scripts/setup_turso_schema.py
```
Creates `data/dealio_phase1.db` with all tables.

---

## 4. Running it from Claude Code

You have two equivalent ways to use the skill.

### Option A — Just ask Claude (recommended)
Type your mandate in the Claude Code prompt in plain English:

> *"Find 50 gym owners in Toronto who want to scale their operations."*

Claude recognizes the mandate and runs the **Phase 2 (real APIs)** orchestrator by default,
reporting each step's result back to you in the chat. Ask for a "dry run" to use Phase 1.

### Option B — Run the orchestrator yourself
Run a command directly (prefix with `!` in the Claude Code prompt to run it in-session):

**Phase 2 (real APIs — default):**
```bash
python scripts/orchestrate_workflow_phase2.py "Find 50 gym owners in Toronto"
```

**Phase 1 (free dry run — only when you explicitly want mock mode):**
```bash
python scripts/orchestrate_workflow.py "Find 25 commercial cleaning companies in Ontario"
```

Both accept the mandate as a quoted argument. If you omit it, a default mandate is used.

---

## 5. Reading the output

While running, the orchestrator prints each step (`[OK]`, `[!]`, `[Error]`). At the end it
prints a summary:

```
PHASE 2 WORKFLOW COMPLETE [OK]
Mandate: ...
Real Leads Scraped: 50 from Apify
Emails Enriched: 8
Saved to Turso: Complete mandate + leads
Smartlead Campaign: campaign_xxxxx (PAUSED)
Next: Review and approve campaign in Smartlead
```

A full JSON record of every step is saved to:
```
data/workflow_phase2_<mandate_id>.json     (Phase 2)
data/workflow_results_<mandate_id>.json     (Phase 1)
```

Inspect leads in the local DB:
```bash
sqlite3 data/dealio_phase1.db \
  "SELECT company_name, city, fit_score, priority_tier
   FROM companies ORDER BY fit_score DESC LIMIT 10;"
```

---

## 6. Running a single skill

Each skill is a standalone Python module under `skills/<name>/`. You can run one in isolation,
e.g.:
```bash
python skills/mandate-intake/skill.py "Find 25 commercial cleaning companies in Ontario"
python skills/apify-google-maps-scraper/skill.py
```
- `skill.py` = Phase 1 (mock) version
- `skill_real.py` / `skill_real_sdk.py` = Phase 2 (real API) version

---

## 7. Tips for writing mandates

Good mandates include **count + industry + geography + intent**:

- ✅ "Find **50 roofing contractors** in **British Columbia** for **acquisition**."
- ✅ "Find **family office investors** in **Toronto**."
- ⚠️ "Find some companies." → Claude will ask clarifying questions before proceeding.

If `mandate-intake` returns `needs_clarification`, answer the questions and re-run.

---

## 8. Troubleshooting

| Symptom | Fix |
|---------|-----|
| `Apify: ...` error, falls back to mock | Check `APIFY_API_TOKEN` and that your Apify account has credits |
| `SMARTLEAD_API_KEY not configured` | Set `SMART_LEAD_API_KEY` in `.env` |
| `Turso sync` warning | Verify `TURSO_DATABASE_URL` + `TURSO_AUTH_TOKEN`; pipeline falls back to SQLite |
| No emails found | Website scraper only finds public emails; some sites have none |
| `ModuleNotFoundError` | Run `pip install python-dotenv requests apify-client` |

Diagnostics:
```bash
python scripts/diagnose_apis.py        # checks which API keys are set / reachable
python -c "import os; print(os.getenv('TURSO_DATABASE_URL'))"
```

---

## 9. Key rules (built into the workflow)

- ✅ Check for duplicates **before** any paid action
- ✅ Use sources in priority order: Apify → Consulti → Hunter → Apollo
- ✅ Score leads: Tier 1 (80–100) research deeply · Tier 2 (60–79) lightly · Tier 3 skip
- ✅ Research only the best leads to save tokens
- ✅ Campaigns are **always created paused** — manual approval required to launch

---

**Built for:** Dealio Advisors · See `README.md`, `PHASE2_READY.md`, and `docs/WORKFLOW.md` for more.
