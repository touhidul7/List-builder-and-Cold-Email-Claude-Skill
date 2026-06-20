#!/usr/bin/env python3
"""
diagnose_apis.py: Test each Phase 2 API connection
"""

import os
import sys
import requests
import json

# Load .env file
from dotenv import load_dotenv
load_dotenv()

print("="*80)
print("PHASE 2 API DIAGNOSTIC")
print("="*80)

# Check .env
print("\n[1] Checking .env credentials...\n")

apify_token = os.getenv("APIFY_API_TOKEN")
lemlist_key = os.getenv("LEMLIST_API_KEY")
turso_url = os.getenv("TURSO_DATABASE_URL")
turso_token = os.getenv("TURSO_AUTH_TOKEN")
smartlead_key = os.getenv("SMART_LEAD_API_KEY") or os.getenv("SMARTLEAD_API_KEY")

print(f"APIFY_API_TOKEN: {'[SET]' if apify_token else '[MISSING]'}")
print(f"LEMLIST_API_KEY: {'[SET]' if lemlist_key else '[MISSING]'}")
print(f"TURSO_DATABASE_URL: {'[SET]' if turso_url else '[MISSING]'}")
print(f"TURSO_AUTH_TOKEN: {'[SET]' if turso_token else '[MISSING]'}")
print(f"SMARTLEAD_API_KEY: {'[SET]' if smartlead_key else '[MISSING]'}")

# Test Apify
print("\n[2] Testing Apify API...\n")

if apify_token:
    try:
        url = "https://api.apify.com/v2/acts/compass/crawler-google-places/runs"
        headers = {"Content-Type": "application/json"}
        params = {"token": apify_token}

        payload = {
            "startUrls": [{"url": "https://www.google.com/maps/search/gyms+in+toronto"}],
            "maxPlacesPerSearch": 10,
            "proxyConfiguration": {"useApifyProxy": True}
        }

        print("  [Request] POST", url)
        response = requests.post(url, json=payload, headers=headers, params=params, timeout=10)
        print(f"  [Status] {response.status_code}")
        print(f"  [Response] {response.text[:500]}")

        if response.status_code in [200, 201]:
            data = response.json()
            run_id = data.get("data", {}).get("id")
            print(f"  [Run ID] {run_id}")
        else:
            print("  [Error] Failed to start Apify run")

    except Exception as e:
        print(f"  [Exception] {str(e)}")
else:
    print("  [Skip] Apify token not set")

# Test Lemlist
print("\n[3] Testing Lemlist API...\n")

if lemlist_key:
    try:
        url = "https://api.lemlist.com/api/v1/email-finder"
        headers = {
            "X-API-Key": lemlist_key,
            "Content-Type": "application/json"
        }
        payload = {
            "domain": "torontofitness.ca",
            "firstName": "John",
            "lastName": "Smith"
        }

        print("  [Request] POST", url)
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        print(f"  [Status] {response.status_code}")
        print(f"  [Response] {response.text[:500]}")

    except Exception as e:
        print(f"  [Exception] {str(e)}")
else:
    print("  [Skip] Lemlist key not set")

# Test Turso
print("\n[4] Testing Turso API...\n")

if turso_url and turso_token:
    try:
        base_url = turso_url.replace("libsql://", "https://").rstrip("/")
        url = f"{base_url}/v2/pipeline"
        headers = {
            "Authorization": f"Bearer {turso_token}",
            "Content-Type": "application/json"
        }
        payload = {
            "queries": [{
                "type": "execute",
                "stmt": {
                    "sql": "SELECT COUNT(*) FROM mandates;",
                    "args": []
                }
            }]
        }

        print("  [URL]", url)
        print("  [Request] POST", url)
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        print(f"  [Status] {response.status_code}")
        print(f"  [Response] {response.text[:500]}")

        if response.status_code in [200, 201]:
            print("  [OK] Turso connected!")
        else:
            print("  [Error] Turso connection failed")

    except Exception as e:
        print(f"  [Exception] {str(e)}")
else:
    print("  [Skip] Turso credentials not set")

# Test Smartlead
print("\n[5] Testing Smartlead API...\n")

if smartlead_key:
    try:
        url = "https://api.smartlead.io/api/campaigns"
        headers = {
            "Authorization": f"Bearer {smartlead_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "campaign_name": "Test Campaign",
            "status": "PAUSE",
            "from_email": "test@dealio.com"
        }

        print("  [Request] POST", url)
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        print(f"  [Status] {response.status_code}")
        print(f"  [Response] {response.text[:500]}")

        if response.status_code in [200, 201]:
            data = response.json()
            campaign_id = data.get("id") or data.get("campaign_id")
            print(f"  [Campaign ID] {campaign_id}")
        else:
            print("  [Error] Failed to create campaign")

    except Exception as e:
        print(f"  [Exception] {str(e)}")
else:
    print("  [Skip] Smartlead key not set")

print("\n" + "="*80)
print("DIAGNOSTIC COMPLETE")
print("="*80 + "\n")
