#!/usr/bin/env python3
"""
orchestrate_workflow.py: Master orchestrator for Phase 1 workflow

Runs all skills in sequence for a single mandate
"""

import sys
import json
import os
import importlib.util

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

def run_workflow(user_input: str):
    """
    Execute complete Phase 1 workflow for a mandate
    """
    print("\n" + "="*80)
    print("DEALIO AI PHASE 1 WORKFLOW ORCHESTRATOR")
    print("="*80 + "\n")

    workflow_results = {
        "user_input": user_input,
        "steps": {}
    }

    try:
        # Step 1: Mandate Intake
        print("Step 1: Mandate Intake...")
        skill = load_skill("mandate-intake")
        mandate = skill.skill_mandate_intake(user_input)
        if mandate.get("status") == "needs_clarification":
            print(f"  [!] Needs clarification: {mandate.get('questions')}")
            return workflow_results
        print(f"  [OK] Mandate created: {mandate.get('mandate_id')}")
        workflow_results["steps"]["1_mandate_intake"] = mandate
        mandate_id = mandate.get("mandate_id")

        # Step 2: ICP Builder
        print("\nStep 2: ICP Builder...")
        skill = load_skill("icp-builder")
        icp = skill.skill_icp_builder(mandate)
        print(f"  [OK] ICP built: {icp.get('industry')}")
        workflow_results["steps"]["2_icp_builder"] = icp

        # Step 3: Lead Source Planner
        print("\nStep 3: Lead Source Planner...")
        skill = load_skill("lead-source-planner")
        source_plan = skill.skill_lead_source_planner(mandate, icp)
        primary_source = source_plan.get("source_plan", {}).get("primary_source")
        print(f"  [OK] Source plan: {primary_source}")
        workflow_results["steps"]["3_lead_source_planner"] = source_plan

        # Step 4: Existing Lead Check
        print("\nStep 4: Existing Lead Check...")
        skill = load_skill("existing-lead-check")
        existing_check = skill.skill_existing_lead_check(mandate)
        existing_count = existing_check.get("total_existing_records", 0)
        print(f"  [OK] Found {existing_count} existing records")
        workflow_results["steps"]["4_existing_lead_check"] = existing_check

        # Step 5: Apify Google Maps Scraper
        print("\nStep 5: Lead Sourcing (Apify Google Maps)...")
        skill = load_skill("apify-google-maps-scraper")
        leads_result = skill.skill_apify_google_maps_scraper(mandate, source_plan)
        leads_inserted = leads_result.get("leads_inserted", 0)
        print(f"  [OK] Inserted {leads_inserted} leads")
        workflow_results["steps"]["5_apify_google_maps_scraper"] = leads_result

        # Step 6: Email Verification
        print("\nStep 6: Email Verification...")
        skill = load_skill("email-verification")
        verification = skill.skill_email_verification(mandate)
        verified_count = verification.get("verified", 0)
        eligible_count = verification.get("campaign_eligible", 0)
        print(f"  [OK] Verified {verified_count} emails ({eligible_count} eligible for campaign)")
        workflow_results["steps"]["6_email_verification"] = verification

        # Step 7: Deduplication
        print("\nStep 7: Lead Deduplication...")
        skill = load_skill("lead-deduplication")
        dedup = skill.skill_lead_deduplication(mandate)
        dupes_found = dedup.get("duplicates_found", 0)
        final_count = dedup.get("total_after", 0)
        print(f"  [OK] Found {dupes_found} duplicates, {final_count} clean records")
        workflow_results["steps"]["7_lead_deduplication"] = dedup

        # Step 8: Lead Scoring
        print("\nStep 8: Lead Scoring & Tiering...")
        skill = load_skill("lead-scoring")
        scoring = skill.skill_lead_scoring(mandate)
        tier_1 = scoring.get("tier_1", 0)
        tier_2 = scoring.get("tier_2", 0)
        print(f"  [OK] Scored {scoring.get('total_scored')} leads: {tier_1} Tier 1, {tier_2} Tier 2")
        workflow_results["steps"]["8_lead_scoring"] = scoring

        # Step 9: Best Lead Research
        print("\nStep 9: Best Lead Research...")
        skill = load_skill("best-lead-research")
        research = skill.skill_best_lead_research(mandate)
        researched = research.get("tier_1_researched", 0)
        print(f"  [OK] Researched {researched} Tier 1 leads")
        workflow_results["steps"]["9_best_lead_research"] = research

        # Step 10: Email Strategy
        print("\nStep 10: Cold Email Strategy...")
        skill = load_skill("cold-email-strategy")
        strategy = skill.skill_cold_email_strategy(mandate)
        print(f"  [OK] Strategy created")
        workflow_results["steps"]["10_cold_email_strategy"] = strategy

        # Step 11: Email Copywriting
        print("\nStep 11: Cold Email Copywriting...")
        skill = load_skill("cold-email-copywriting")
        copy = skill.skill_cold_email_copywriting(mandate)
        print(f"  [OK] Email sequence created (3 emails)")
        workflow_results["steps"]["11_cold_email_copywriting"] = copy

        # Step 12: Smartlead Campaign Deploy
        print("\nStep 12: Smartlead Campaign Deploy...")
        skill = load_skill("smartlead-campaign-deploy")
        campaign = skill.skill_smartlead_campaign_deploy(mandate)
        campaign_id = campaign.get("campaign_id")
        leads_ready = campaign.get("leads_uploaded", 0)
        print(f"  [OK] Campaign created (ID: {campaign_id})")
        print(f"  [DATA] {leads_ready} leads ready for campaign (Paused for approval)")
        workflow_results["steps"]["12_smartlead_campaign_deploy"] = campaign

        # Final Summary
        print("\n" + "="*80)
        print("WORKFLOW COMPLETE [OK]")
        print("="*80)
        print(f"\nMandate: {mandate.get('mandate_name')}")
        print(f"Leads scored: {final_count}")
        print(f"Tier 1 leads: {tier_1} (to research & personalize)")
        print(f"Tier 2 leads: {tier_2} (light research)")
        print(f"Campaign ready: {campaign_id} (PAUSED)")
        print(f"\n[!] NEXT STEP: Mark must review and approve campaign before launch")
        print("\nTo approve, reply: YES")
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

    results = run_workflow(user_input)

    # Save results to file
    mandate_id = results.get("steps", {}).get("1_mandate_intake", {}).get("mandate_id", "unknown")
    output_path = f"data/workflow_results_{mandate_id}.json"
    try:
        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        print(f"Results saved to: {output_path}")
    except:
        pass
