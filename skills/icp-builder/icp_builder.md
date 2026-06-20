# icp-builder

Build the Ideal Customer Profile based on the mandate.

## Purpose
Define exactly who we're targeting: company size, geography, industry, decision-maker titles, maturity level.

## Input (from mandate-intake)
```json
{
  "mandate_type": "buy-side",
  "industry": "commercial cleaning",
  "geography": "Ontario",
  "company_size": {"revenue_min": 2000000, "revenue_max": 50000000},
  "target_lead_count": 100
}
```

## Output

### Primary ICP
```
Company Profile:
- Industry: Commercial cleaning, janitorial, facility services
- Revenue: $2M–$50M annually
- Employees: 10–100
- Years in business: 5+ years
- Geography: Ontario, Canada
- Structure: Owner-operated, private company
- Stage: Established, stable growth

Decision Maker Profile:
- Titles: Owner, General Manager, Operations Manager, Director of Operations
- Decision authority: Budget approval, acquisition discussions
- Pain points: Operational complexity, scaling challenges, exit strategy

Buying Signals:
- Multiple locations / expansion attempts
- Recent hiring spree or consolidation
- Local market player (not national chain)
- Service areas expanding beyond home base
```

### Secondary ICP (Optional, if low volume)
```
- Multi-unit, family-owned operators
- Regional consolidators looking to grow
- Private equity backed with acquisition plans
```

### Exclusions (Do NOT target)
```
- Franchises (complex ownership structure)
- One-person operations (too small)
- Residential-only cleaning (different economics)
- National chains (unlikely to sell)
```

### Search Keywords (For Lead Sources)
```
Commercial cleaning companies Ontario
Facility services Ontario
Janitorial companies Ontario
Building maintenance Ontario
Cleaning contractor Ontario
```

## Rules
- ICP should be tight enough to avoid waste
- Should justify why these criteria matter
- Should note any industry-specific signals
- Feed into lead-source-planner

## Phase 1 Behavior
- Hardcode realistic ICP profiles
- No external research (Phase 2 uses Claude research)
- Output in both prose + JSON for clarity

## Next Skill
→ `lead-source-planner`
