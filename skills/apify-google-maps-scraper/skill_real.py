#!/usr/bin/env python3
"""
apify-google-maps-scraper skill: Real Apify API integration

Phase 2: Real Apify API calls - CORRECTED FORMAT
"""

import json
import requests
import os
import time
import sqlite3
from typing import Dict, List
from dotenv import load_dotenv

load_dotenv()

class ApifyRealScraperSkill:
    def __init__(self, db_path: str = "data/dealio_phase1.db"):
        self.apify_token = os.getenv("APIFY_API_TOKEN")
        self.base_url = "https://api.apify.com/v2"
        self.actor_id = "compass/crawler-google-places"
        self.db_path = db_path

    def scrape_google_maps(self, mandate: Dict, source_plan: Dict) -> Dict:
        """
        Real Apify API with correct endpoint format
        """
        if not self.apify_token:
            return {
                "status": "error",
                "error": "APIFY_API_TOKEN not set in .env",
                "mandate_id": mandate.get("mandate_id"),
                "leads_found": 0,
                "leads": []
            }

        search_queries = source_plan.get("source_plan", {}).get("search_queries", [])
        target_count = mandate.get("target_lead_count", 50)
        mandate_id = mandate.get("mandate_id")

        result = {
            "mandate_id": mandate_id,
            "source": "apify_google_maps_real",
            "search_queries": search_queries,
            "leads_found": 0,
            "leads": [],
            "status": "pending",
            "errors": []
        }

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            for query in search_queries:
                print(f"    [Apify] Searching: {query}")

                # Correct Apify endpoint format
                run_url = f"{self.base_url}/acts/{self.actor_id}/runs"

                # Correct input structure
                input_payload = {
                    "startUrls": [
                        {"url": f"https://www.google.com/maps/search/{query}"}
                    ],
                    "maxPlacesPerSearch": min(target_count, 100),
                    "maxReviewsPerPlace": 0,
                    "includeWebsites": True,
                    "includeEmails": True,
                    "includePhones": True,
                    "maxRunTimeMinutes": 15,
                    "proxyConfiguration": {
                        "useApifyProxy": True
                    }
                }

                headers = {"Content-Type": "application/json"}
                params = {"token": self.apify_token}

                # Start the run
                print(f"      [Request] Starting Apify actor...")
                response = requests.post(run_url, json=input_payload, headers=headers, params=params, timeout=30)

                if response.status_code not in [200, 201]:
                    err = f"HTTP {response.status_code}"
                    result["errors"].append(err)
                    print(f"      [Error] {err}")
                    continue

                run_info = response.json().get("data", {})
                run_id = run_info.get("id")

                if not run_id:
                    result["errors"].append("No run ID from Apify")
                    print(f"      [Error] No run ID")
                    continue

                print(f"      [Run] {run_id}")

                # Poll for completion
                status_url = f"{self.base_url}/acts/{self.actor_id}/runs/{run_id}"
                max_wait = 120
                elapsed = 0

                while elapsed < max_wait:
                    status_resp = requests.get(status_url, params=params, timeout=10)
                    if status_resp.status_code == 200:
                        status = status_resp.json().get("data", {}).get("status")
                        if status in ["SUCCEEDED", "FAILED"]:
                            print(f"      [Status] {status}")
                            break

                    time.sleep(5)
                    elapsed += 5

                # Get dataset results
                dataset_url = f"{self.base_url}/acts/{self.actor_id}/runs/{run_id}/dataset/items"
                print(f"      [Fetching] Results...")

                items_resp = requests.get(dataset_url, params=params, timeout=30)

                if items_resp.status_code == 200:
                    items = items_resp.json()

                    if not isinstance(items, list):
                        items = items.get("data", []) if isinstance(items, dict) else []

                    for item in items:
                        # Extract fields from Apify response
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
                            "city": item.get("city", ""),
                            "google_place_id": item.get("placeId", ""),
                            "source": "apify_google_maps",
                            "source_url": item.get("url", ""),
                            "fit_score": 75,
                            "contact_name": ""
                        }

                        result["leads"].append(lead)

                        # Insert into SQLite
                        try:
                            root_domain = website.replace("www.", "").replace(".ca", "").replace(".com", "")
                            cursor.execute("""
                                INSERT INTO companies
                                (mandate_id, company_name, website, root_domain, city, phone, source, google_place_id, fit_score)
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """, (
                                mandate_id, company_name, website, root_domain,
                                item.get("city", ""), phone, "apify_google_maps",
                                item.get("placeId", ""), 75
                            ))

                            if email:
                                cursor.execute(
                                    "INSERT INTO contacts (company_id, full_name, email, email_status, source) SELECT id, ?, ?, 'unverified', ? FROM companies WHERE company_name = ? LIMIT 1",
                                    ("", email, "apify_google_maps", company_name)
                                )
                        except:
                            pass

                    result["leads_found"] = len(result["leads"])
                    print(f"      [OK] Collected {result['leads_found']} gyms")

            conn.commit()
            result["status"] = "success"

        except Exception as e:
            result["status"] = "error"
            result["error"] = str(e)
            result["errors"].append(str(e))
            print(f"      [Exception] {str(e)}")

        finally:
            conn.close()

        return result

def skill_apify_google_maps_real(mandate: Dict, source_plan: Dict) -> Dict:
    """Real Apify API integration"""
    skill = ApifyRealScraperSkill()
    return skill.scrape_google_maps(mandate, source_plan)
