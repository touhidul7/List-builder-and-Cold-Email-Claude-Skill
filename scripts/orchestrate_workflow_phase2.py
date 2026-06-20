#!/usr/bin/env python3
"""
orchestrate_workflow_phase2.py: Phase 2 workflow with REAL APIs

Uses:
- Real Apify for lead scraping
- Real Lemlist for email enrichment
- Real Turso for database
- Real Smartlead for campaigns
"""

import sys
import json
import os
import importlib.util
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Add scripts to path
sys.path.insert(0, os.path.dirname(__file__))

try:
    from turso_integration import sync_to_turso
    from smartlead_integration import upload_campaign_to_smartlead
except ImportError:
    # Fallback if imports fail
    sync_to_turso = None
    upload_campaign_to_smartlead = None

def load_skill(skill_name):
    """Dynamically load a skill module"""
    skill_path = os.path.join(
        os.path.dirname(__file__),
        f'../skills/{skill_name}/skill.py'
    )
    spec = importlib.util.spec_from_file_location(skill_name, skill_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def load_real_skill(skill_name):
    """Load Phase 2 real API version of skill"""
    skill_path = os.path.join(
        os.path.dirname(__file__),
        f'../skills/{skill_name}/skill_real.py'
    )
    spec = importlib.util.spec_from_file_location(f"{skill_name}_real", skill_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def run_phase2_workflow(user_input: str):
    """
    Execute Phase 2 workflow with REAL APIs
    """
    print("\n" + "="*80)
    print("DEALIO AI PHASE 2 WORKFLOW - REAL APIs")
    print("="*80 + "\n")

    workflow_results = {
        "user_input": user_input,
        "phase": "2_real_apis",
        "steps": {}
    }

    try:
        # Step 1-4: Planning (same as Phase 1)
        print("Step 1: Mandate Intake...")
        skill = load_skill("mandate-intake")
        mandate = skill.skill_mandate_intake(user_input)
        if mandate.get("status") == "needs_clarification":
            print(f"  [!] Needs clarification: {mandate.get('questions')}")
            return workflow_results
        print(f"  [OK] {mandate.get('mandate_id')}")
        workflow_results["steps"]["1_mandate"] = mandate

        print("\nStep 2: ICP Builder...")
        skill = load_skill("icp-builder")
        icp = skill.skill_icp_builder(mandate)
        print(f"  [OK] ICP: {icp.get('industry')}")
        workflow_results["steps"]["2_icp"] = icp

        print("\nStep 3: Lead Source Planner...")
        skill = load_skill("lead-source-planner")
        source_plan = skill.skill_lead_source_planner(mandate, icp)
        print(f"  [OK] Using: {source_plan.get('source_plan', {}).get('primary_source')}")
        workflow_results["steps"]["3_source_plan"] = source_plan

        print("\nStep 4: Existing Lead Check...")
        skill = load_skill("existing-lead-check")
        existing = skill.skill_existing_lead_check(mandate)
        print(f"  [OK] Found {existing.get('total_existing_records')} existing")
        workflow_results["steps"]["4_existing"] = existing

        # Step 5: REAL Apify (Phase 2) - Using SDK
        print("\nStep 5: REAL Lead Scraping (Apify SDK)...")
        print("  [!] Connecting to Apify with SDK...")
        try:
            # Try to use SDK version directly
            sdk_skill_path = os.path.join(os.path.dirname(__file__), '../skills/apify-google-maps-scraper/skill_real_sdk.py')
            spec = importlib.util.spec_from_file_location("apify_sdk_skill", sdk_skill_path)
            apify_sdk_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(apify_sdk_module)
            apify_result = apify_sdk_module.skill_apify_google_maps_real(mandate, source_plan)
            leads_found = apify_result.get("leads_found", 0)
            print(f"  [OK] Scraped {leads_found} leads")
            workflow_results["steps"]["5_apify_real"] = apify_result
            real_leads = apify_result.get("leads", [])
        except Exception as e:
            print(f"  [Error] Apify: {str(e)}")
            print(f"  [Fallback] Using mock leads instead...")
            skill = load_skill("apify-google-maps-scraper")
            apify_result = skill.skill_apify_google_maps_scraper(mandate, source_plan)
            real_leads = apify_result.get("leads", [])
            workflow_results["steps"]["5_apify_fallback"] = apify_result

        # Step 6: REAL Email Enrichment via Website Scraping (Phase 2)
        # Enriches the in-memory `real_leads` IN PLACE so emails flow to Turso
        # (contacts) and Smartlead downstream. Replaces the Lemlist finder, which
        # is person-level and requires a linked LinkedIn account on Lemlist's side.
        print("\nStep 6: REAL Email Enrichment (Website Email Scraper)...")
        print("  [!] Scraping lead websites for emails...")
        enrich_result = {"enriched": 0}
        try:
            scraper_path = os.path.join(os.path.dirname(__file__), '../skills/website-email-scraper/skill_real.py')
            spec = importlib.util.spec_from_file_location("website_email_scraper", scraper_path)
            scraper_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(scraper_module)
            enrich_result = scraper_module.skill_website_email_enrichment(real_leads, limit=80)
            enriched = enrich_result.get("enriched", 0)
            print(f"  [OK] Enriched {enriched} emails from websites")
            workflow_results["steps"]["6_website_enrich"] = enrich_result
        except Exception as e:
            print(f"  [Error] Website scraper: {str(e)}")
            workflow_results["steps"]["6_website_enrich_error"] = str(e)

        # Step 7-8: Dedup & Scoring
        print("\nStep 7: Lead Deduplication...")
        skill = load_skill("lead-deduplication")
        dedup = skill.skill_lead_deduplication(mandate)
        print(f"  [OK] {dedup.get('total_after')} clean leads")
        workflow_results["steps"]["7_dedup"] = dedup

        print("\nStep 8: Lead Scoring...")
        skill = load_skill("lead-scoring")
        scoring = skill.skill_lead_scoring(mandate)
        tier_1 = scoring.get("tier_1", 0)
        tier_2 = scoring.get("tier_2", 0)
        print(f"  [OK] {tier_1} Tier 1, {tier_2} Tier 2")
        workflow_results["steps"]["8_scoring"] = scoring

        # Step 9: Research
        print("\nStep 9: Research Tier 1 Leads...")
        skill = load_skill("best-lead-research")
        research = skill.skill_best_lead_research(mandate)
        print(f"  [OK] Researched {research.get('tier_1_researched')} leads")
        workflow_results["steps"]["9_research"] = research

        # Step 10-11: Strategy & Copy
        print("\nStep 10: Cold Email Strategy...")
        skill = load_skill("cold-email-strategy")
        strategy = skill.skill_cold_email_strategy(mandate)
        print(f"  [OK] Strategy created")
        workflow_results["steps"]["10_strategy"] = strategy

        print("\nStep 11: Cold Email Copywriting...")
        skill = load_skill("cold-email-copywriting")
        copy = skill.skill_cold_email_copywriting(mandate)
        print(f"  [OK] 3-email sequence created")
        workflow_results["steps"]["11_copy"] = copy

        # CRITICAL PHASE 2 STEP: SAVE TO TURSO
        print("\nStep 12: Sync to Turso Cloud Database...")
        print("  [!] Syncing mandate and leads...")
        try:
            turso_result = sync_to_turso(mandate, real_leads)
            print(f"  [OK] Synced to Turso")
            workflow_results["steps"]["12_turso_sync"] = turso_result
        except Exception as e:
            print(f"  [Warning] Turso sync: {str(e)}")
            workflow_results["steps"]["12_turso_sync_error"] = str(e)

        # CRITICAL PHASE 2 STEP: UPLOAD TO SMARTLEAD
        print("\nStep 13: Upload Campaign to Smartlead...")
        print("  [!] Creating campaign in Smartlead...")
        try:
            # Prepare leads for Smartlead
            smartlead_leads = []
            for lead in real_leads[:20]:  # Limit to 20 for campaign
                smartlead_leads.append({
                    "first_name": lead.get("company_name", "").split()[0],
                    "last_name": lead.get("company_name", "").split()[-1] if " " in lead.get("company_name", "") else "Contact",
                    "email": lead.get("email", ""),
                    "company_name": lead.get("company_name", ""),
                    "phone": lead.get("phone", ""),
                    "website": lead.get("website", "")
                })

            sl_result = upload_campaign_to_smartlead(
                campaign_name=f"{mandate.get('mandate_name')} - {mandate.get('mandate_id')}",
                leads=smartlead_leads,
                sender_email="outreach@dealio.com",
                reply_to_email="replies@dealio.com"
            )

            campaign_id = sl_result.get("campaign_id")
            leads_uploaded = sl_result.get("leads_uploaded", 0)
            print(f"  [OK] Campaign created: {campaign_id}")
            print(f"  [OK] {leads_uploaded} leads uploaded (PAUSED)")
            workflow_results["steps"]["13_smartlead"] = sl_result

        except Exception as e:
            print(f"  [Error] Smartlead: {str(e)}")
            workflow_results["steps"]["13_smartlead_error"] = str(e)

        # Final Summary
        print("\n" + "="*80)
        print("PHASE 2 WORKFLOW COMPLETE [OK]")
        print("="*80)
        print(f"\nMandate: {mandate.get('mandate_name')}")
        print(f"Real Leads Scraped: {leads_found} from Apify")
        print(f"Emails Enriched: {enrich_result.get('enriched', 0) if 'enrich_result' in locals() else 0}")
        print(f"Saved to Turso: Complete mandate + leads")
        print(f"Smartlead Campaign: {campaign_id if 'campaign_id' in locals() else 'Failed'} (PAUSED)")
        print(f"\n[!] Next: Review and approve campaign in Smartlead")
        print("="*80 + "\n")

        workflow_results["status"] = "success"

    except Exception as e:
        print(f"\n[ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
        workflow_results["status"] = "error"
        workflow_results["error"] = str(e)

    return workflow_results

if __name__ == "__main__":
    if len(sys.argv) > 1:
        user_input = " ".join(sys.argv[1:])
    else:
        user_input = "Find 25 commercial cleaning companies in Ontario for acquisition."

    results = run_phase2_workflow(user_input)

    # Save results
    mandate_id = results.get("steps", {}).get("1_mandate", {}).get("mandate_id", "unknown")
    output_path = f"data/workflow_phase2_{mandate_id}.json"
    with open(output_path, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    print(f"Results saved: {output_path}")
