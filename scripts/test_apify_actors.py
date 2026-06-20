#!/usr/bin/env python3
"""
Test both Apify actors to find the working one
"""

import os
import requests
import time
import json
from dotenv import load_dotenv

load_dotenv()

apify_token = os.getenv("APIFY_API_TOKEN")

if not apify_token:
    print("[ERROR] APIFY_API_TOKEN not found in .env")
    exit(1)

print("="*80)
print("TESTING APIFY ACTORS")
print("="*80)

actors = [
    "code_crafter/leads-finder",
    "compass/crawler-google-places"
]

for actor_id in actors:
    print(f"\n[Testing] {actor_id}\n")

    try:
        # Start a run
        url = f"https://api.apify.com/v2/acts/{actor_id}/runs"
        headers = {"Content-Type": "application/json"}
        params = {"token": apify_token}

        # Different payloads for different actors
        if "leads-finder" in actor_id:
            payload = {
                "searchTerm": "gyms Toronto",
                "maxResults": 10
            }
        else:  # crawler-google-places
            payload = {
                "startUrls": [{"url": "https://www.google.com/maps/search/gyms+in+toronto"}],
                "maxPlacesPerSearch": 10,
                "proxyConfiguration": {"useApifyProxy": True}
            }

        print(f"  [POST] {url}")
        response = requests.post(url, json=payload, headers=headers, params=params, timeout=15)

        print(f"  [Status] {response.status_code}")

        if response.status_code in [200, 201]:
            data = response.json()
            run_id = data.get("data", {}).get("id")

            if run_id:
                print(f"  [SUCCESS] Actor works! Run ID: {run_id}")
                print(f"  [Actor Type] {actor_id}")

                # Show what this actor returns
                print(f"\n  [Waiting 10s for actor to collect sample data...]")
                time.sleep(10)

                # Try to get results
                dataset_url = f"https://api.apify.com/v2/acts/{actor_id}/runs/{run_id}/dataset/items"
                items_response = requests.get(dataset_url, params=params, timeout=15)

                if items_response.status_code == 200:
                    items = items_response.json()
                    if isinstance(items, list) and len(items) > 0:
                        print(f"  [Sample Result]")
                        print(f"    Fields: {list(items[0].keys())[:5]}...")
                        print(f"    Total items collected so far: {len(items)}")
                    else:
                        print(f"  [Status] Actor running, collecting data...")
                else:
                    print(f"  [Getting results] Status {items_response.status_code}")

                print(f"\n  ✅ ACTOR IS WORKING\n")
            else:
                print(f"  [ERROR] No run ID returned")
                print(f"  [Response] {response.text[:200]}")
        else:
            print(f"  [ERROR] HTTP {response.status_code}")
            error = response.json().get("error", {})
            print(f"  [Message] {error.get('message', response.text[:100])}")

    except Exception as e:
        print(f"  [EXCEPTION] {str(e)}")

print("\n" + "="*80)
print("TEST COMPLETE")
print("="*80)

print("\n[RECOMMENDATION]")
print("If both work: Use compass/crawler-google-places (better for local businesses)")
print("If only one works: Use that one")
print("If neither works: Check token validity or contact Apify support")

# Also test Smartlead with new key
print("\n" + "="*80)
print("TESTING SMARTLEAD WITH UPDATED KEY")
print("="*80)

smartlead_key = os.getenv("SMART_LEAD_API_KEY")

if smartlead_key:
    print(f"\n[Smartlead Key] {smartlead_key[:20]}...")

    try:
        # Test with different endpoints
        endpoints = [
            ("https://smartlead.io/api/campaigns", "POST"),
            ("https://smartlead.io/api/v1/campaigns", "POST"),
        ]

        for url, method in endpoints:
            print(f"\n  [Testing] {method} {url}")

            headers = {
                "Authorization": f"Bearer {smartlead_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "campaign_name": "Test Campaign",
                "status": "PAUSE"
            }

            response = requests.post(url, json=payload, headers=headers, timeout=10, verify=False)
            print(f"    [Status] {response.status_code}")

            if response.status_code in [200, 201]:
                print(f"    [SUCCESS] Smartlead API is working!")
                data = response.json()
                print(f"    [Response] {str(data)[:100]}")
                break
            elif response.status_code == 401:
                print(f"    [Note] 401 = Auth issue with this endpoint")
            elif response.status_code == 405:
                print(f"    [Note] 405 = Method not allowed, endpoint exists")
            else:
                print(f"    [Note] {response.status_code}")

    except Exception as e:
        print(f"    [Error] {str(e)[:100]}")
else:
    print("  [Skip] Smartlead key not found in .env")

print("\n" + "="*80)
