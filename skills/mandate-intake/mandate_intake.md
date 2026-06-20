# mandate-intake

Ask clarifying questions to structure the advisor's mandate request into a structured JSON object.

## Purpose
Convert a freeform mandate request into a structured mandate that downstream skills can use.

## Example Input
> "Find 100 acquisition targets for a client who wants to buy a cleaning company in Ontario."

## Clarifying Questions to Ask
1. **Mandate Type**: Buy-side (acquisition targets), Sell-side (selling a business), Investor (capital raise), Strategic (partnership/joint venture)?
2. **Target Count**: How many leads? (25, 50, 100, 500?)
3. **Company Size**: Revenue range? Employee count?
4. **Geographic Priority**: Ontario? Canada? North America?
5. **Industry Vertical**: Commercial cleaning, janitorial, facility services?
6. **Decision Maker Titles**: Owner, GM, Operations Manager, CFO?
7. **Company Maturity**: Established (5+ years), growth stage, founder-led?
8. **Exclusions**: Any types to exclude? (Franchises, one-person ops, etc.)
9. **Campaign Goal**: Book a call, send intro, request meeting?
10. **Budget Concern**: Any spending constraints?

## Expected Output (JSON)
```json
{
  "mandate_name": "Ontario Cleaning Company Acquisition Outreach",
  "mandate_type": "buy-side",
  "industry": "commercial cleaning",
  "sub_industries": ["janitorial", "facility services"],
  "geography": ["Ontario"],
  "countries": ["Canada"],
  "target_lead_count": 100,
  "company_size": {
    "revenue_min": 2000000,
    "revenue_max": 50000000,
    "employees_min": 10,
    "employees_max": 100
  },
  "contact_titles": ["Owner", "General Manager", "Operations Manager"],
  "exclusions": ["franchises", "one-person operations", "residential-only"],
  "campaign_goal": "book acquisition conversation",
  "budget_limit": null,
  "notes": "Focus on established, owner-operated cleaning companies ready for acquisition"
}
```

## Rules
- Always clarify ambiguous requests
- If budget is tight, suggest starting with 25–50 leads first
- If no specific geography, assume Ontario/Canada
- Store mandate in SQLite before moving forward

## Phase 1 Behavior
- No cost estimation (Phase 2 adds cost approval)
- Generate mock mandate ID for testing
- Accept any reasonable mandate type

## Next Skill
→ `icp-builder`
