#!/usr/bin/env python3
"""
apify-google-maps-scraper skill: Real Apify SDK integration

Uses ApifyClient Python SDK instead of REST API
"""

import os
import sqlite3
from typing import Dict, List
from dotenv import load_dotenv

load_dotenv()

try:
    from apify_client import ApifyClient
except ImportError:
    print("[ERROR] ApifyClient not installed. Run: pip install apify-client")
    ApifyClient = None

class ApifySDKScraperSkill:
    def __init__(self, db_path: str = "data/dealio_phase1.db"):
        self.apify_token = os.getenv("APIFY_API_TOKEN")
        self.db_path = db_path
        self.client = ApifyClient(self.apify_token) if self.apify_token and ApifyClient else None

    def scrape_google_maps(self, mandate: Dict, source_plan: Dict) -> Dict:
        """
        Real Apify scraping using Python SDK
        Using compass/crawler-google-places actor
        """
        if not self.client:
            return {
                "status": "error",
                "error": "ApifyClient not available or token missing",
                "mandate_id": mandate.get("mandate_id"),
                "leads_found": 0,
                "leads": []
            }

        search_queries = source_plan.get("source_plan", {}).get("search_queries", [])
        target_count = mandate.get("target_lead_count", 50)
        mandate_id = mandate.get("mandate_id")

        result = {
            "mandate_id": mandate_id,
            "source": "apify_google_maps_sdk",
            "search_queries": search_queries,
            "leads_found": 0,
            "leads": [],
            "status": "pending",
            "runs": []
        }

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            # Get geography from mandate
            geography = mandate.get("geography", ["Toronto, Ontario, Canada"])
            location_query = geography[0] if geography else "Toronto, Ontario, Canada"
            # Add country if not present
            if "Canada" not in location_query:
                location_query += ", Canada"

            for query in search_queries:
                print(f"    [Apify] Scraping: {query}")

                # Prepare input for compass/crawler-google-places
                run_input = {
                    "searchStringsArray": [query],
                    "locationQuery": location_query,
                    "maxCrawledPlacesPerSearch": min(target_count, 100),
                    "language": "en",
                    "maxRunTimeMinutes": 15,
                    "scrapeSocialMediaProfiles": {
                        "facebooks": False,
                        "instagrams": False,
                        "youtubes": False,
                        "tiktoks": False,
                        "twitters": False,
                    },
                    "maximumLeadsEnrichmentRecords": 0,
                }

                # Run the actor using SDK
                print(f"      [Running] compass/crawler-google-places...")
                run = self.client.actor("compass/crawler-google-places").call(run_input=run_input)

                # Handle both dict and Run object response
                if isinstance(run, dict):
                    run_id = run.get("id")
                    dataset_id = run.get("defaultDatasetId")
                else:
                    run_id = run.id
                    dataset_id = run.default_dataset_id

                print(f"      [Run ID] {run_id}")
                print(f"      [Dataset] {dataset_id}")

                result["runs"].append({
                    "query": query,
                    "run_id": run_id,
                    "dataset_id": dataset_id
                })

                # Fetch results from dataset
                if dataset_id:
                    print(f"      [Fetching] Results from dataset...")
                    dataset = self.client.dataset(dataset_id)
                    items = list(dataset.iterate_items())

                    print(f"      [Found] {len(items)} items")

                    for item in items:
                        # Extract fields
                        company_name = item.get("title") or item.get("name", "")
                        website = item.get("website", "")
                        phone = item.get("phone", "")
                        email = item.get("email", "")

                        if not company_name:
                            continue

                        lead = {
                            "company_name": company_name,
                            "website": website,
                            "phone": phone,
                            "email": email,
                            "address": item.get("address", ""),
                            "city": "Toronto",
                            "google_place_id": item.get("placeId") or item.get("place_id", ""),
                            "source": "apify_google_maps_sdk",
                            "source_url": item.get("url", ""),
                            "fit_score": 75,
                            "contact_name": ""
                        }

                        result["leads"].append(lead)

                        # Insert into SQLite
                        try:
                            root_domain = website.replace("www.", "").replace(".ca", "").replace(".com", "") if website else ""
                            cursor.execute("""
                                INSERT INTO companies
                                (mandate_id, company_name, website, root_domain, city, phone, source, google_place_id, fit_score)
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """, (
                                mandate_id, company_name, website, root_domain,
                                "Toronto", phone, "apify_google_maps_sdk",
                                item.get("placeId", ""), 75
                            ))

                            if email:
                                cursor.execute(
                                    "INSERT INTO contacts (company_id, full_name, email, email_status, source) SELECT id, ?, ?, 'unverified', ? FROM companies WHERE company_name = ? LIMIT 1",
                                    ("", email, "apify_google_maps_sdk", company_name)
                                )
                        except Exception as e:
                            print(f"        [DB Error] {str(e)[:50]}")
                            pass

            conn.commit()
            result["leads_found"] = len(result["leads"])
            result["status"] = "success"
            print(f"      [OK] Collected {result['leads_found']} leads total")

        except Exception as e:
            result["status"] = "error"
            result["error"] = str(e)
            print(f"      [Error] {str(e)}")

        finally:
            conn.close()

        return result

def skill_apify_google_maps_real(mandate: Dict, source_plan: Dict) -> Dict:
    """Real Apify SDK integration"""
    skill = ApifySDKScraperSkill()
    return skill.scrape_google_maps(mandate, source_plan)

if __name__ == "__main__":
    test_mandate = {
        "mandate_id": "test_sdk_001",
        "target_lead_count": 10
    }
    test_source_plan = {
        "source_plan": {
            "search_queries": ["gyms in Toronto"]
        }
    }
    result = skill_apify_google_maps_real(test_mandate, test_source_plan)
    print(result)
