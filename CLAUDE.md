# Dealio AI: ListBuilder + ColdEmail — Working Instructions

## Default mode: PHASE 2 (real APIs) — this is mandatory

**Phase 2 is the primary, default workflow. Always use it unless the user explicitly
asks for a dry run / Phase 1 / mock mode.** The user should never have to say "use Phase 2."

When the user gives a mandate (e.g. *"Find 50 commercial cleaning companies in Ontario"*):

- Run the **Phase 2** orchestrator: `scripts/orchestrate_workflow_phase2.py "<mandate>"`
- Use the **real-API** skill modules: `skill_real.py` / `skill_real_sdk.py` (NOT the
  Phase 1 `skill.py` mock versions).
- Real integrations in play: Apify (scraping), website-email-scraper (emails),
  Turso (cloud DB), Smartlead (campaigns).

Only fall back to Phase 1 (`scripts/orchestrate_workflow.py`, mock `skill.py`) when the
user explicitly says something like "dry run", "mock", "Phase 1", "don't spend money", or
"just test the logic."

## Guardrails (always apply, both phases)

- **Check for duplicates before any paid action** (`existing-lead-check`).
- **Source priority order**: Apify → Consulti → Hunter → Apollo.
- **Verify emails before campaign.**
- **Score & tier leads**: Tier 1 (80–100) research deeply · Tier 2 (60–79) lightly · Tier 3 skip.
- **Research only the best (Tier 1) leads** to save tokens.
- **Smartlead campaigns are ALWAYS created paused** — never auto-launch. Manual approval
  required before anything sends.
- Phase 2 spends real money. For large mandates, confirm cost/scale with the user before running.

## Key files

| Purpose | File |
|---------|------|
| Phase 2 orchestrator (default) | `scripts/orchestrate_workflow_phase2.py` |
| Phase 1 orchestrator (dry run, on request only) | `scripts/orchestrate_workflow.py` |
| Real-API skills | `skills/<name>/skill_real.py` · `skill_real_sdk.py` |
| Mock skills | `skills/<name>/skill.py` |
| Turso sync | `scripts/turso_integration.py` |
| Smartlead upload | `scripts/smartlead_integration.py` |
| Full usage guide | `USAGE_CLAUDE_CODE.md` |

## .env keys (Phase 2)

```
APIFY_API_TOKEN=        # Apify lead scraping
TURSO_DATABASE_URL=     # Turso cloud database
TURSO_AUTH_TOKEN=       # Turso auth
SMART_LEAD_API_KEY=     # Smartlead campaigns (note the underscore; falls back to SMARTLEAD_API_KEY)
```
