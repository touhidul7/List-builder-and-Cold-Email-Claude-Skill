#!/usr/bin/env python3
"""
advanced_api_debug.py: Detailed API endpoint testing
"""

import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

print("="*80)
print("ADVANCED API DEBUGGING")
print("="*80)

# Credentials
apify_token = os.getenv("APIFY_API_TOKEN")
lemlist_key = os.getenv("LEMLIST_API_KEY")
turso_url = os.getenv("TURSO_DATABASE_URL")
turso_token = os.getenv("TURSO_AUTH_TOKEN")
smartlead_key = os.getenv("SMART_LEAD_API_KEY")

# ============================================================================
# 1. TURSO - Test Fixed Version
# ============================================================================
print("\n[TURSO] Testing Fixed API...\n")

if turso_url and turso_token:
    try:
        base_url = turso_url.replace("libsql://", "https://").rstrip("/")
        url = f"{base_url}/v2/pipeline"

        headers = {
            "Authorization": f"Bearer {turso_token}",
            "Content-Type": "application/json"
        }

        # Fixed: Changed queries -> requests
        payload = {
            "requests": [{
                "type": "execute",
                "stmt": {
                    "sql": "SELECT 1;",
                    "args": []
                }
            }]
        }

        print(f"  [URL] {url}")
        print(f"  [Testing] Simple query...")

        response = requests.post(url, json=payload, headers=headers, timeout=10)
        print(f"  [Status] {response.status_code}")

        if response.status_code in [200, 201]:
            print(f"  [OK] Turso API working!")
            print(f"  [Response] {response.json()}")
        else:
            print(f"  [Response] {response.text[:300]}")

    except Exception as e:
        print(f"  [Error] {str(e)}")
else:
    print("  [Skip] Missing Turso credentials")

# ============================================================================
# 2. APIFY - Test Different Actor IDs
# ============================================================================
print("\n[APIFY] Testing Alternative Actor IDs...\n")

if apify_token:
    # Try different actor ID formats
    actor_ids = [
        "compass/crawler-google-places",  # Original
        "apify/google-maps-scraper",      # Common alternative
        "curious_coder/google_maps_scraper",  # Another option
    ]

    for actor_id in actor_ids:
        try:
            url = f"https://api.apify.com/v2/acts/{actor_id}/runs"
            headers = {"Content-Type": "application/json"}
            params = {"token": apify_token}

            payload = {
                "startUrls": [{"url": "https://www.google.com/maps/search/gyms+in+toronto"}],
                "maxPlacesPerSearch": 5,
                "proxyConfiguration": {"useApifyProxy": True}
            }

            print(f"  [Testing] {actor_id}")
            response = requests.post(url, json=payload, headers=headers, params=params, timeout=10)
            print(f"    [Status] {response.status_code}")

            if response.status_code in [200, 201]:
                print(f"    [OK] Actor found!")
                data = response.json().get("data", {})
                run_id = data.get("id")
                print(f"    [Run ID] {run_id}")
                break
            else:
                print(f"    [Not found]")

        except Exception as e:
            print(f"    [Error] {str(e)[:50]}")

else:
    print("  [Skip] Missing Apify token")

# ============================================================================
# 3. LEMLIST - Test Email Finder Endpoint
# ============================================================================
print("\n[LEMLIST] Testing Email Finder...\n")

if lemlist_key:
    # Try different endpoint patterns
    endpoints = [
        ("POST", "https://api.lemlist.com/api/v1/email-finder"),
        ("GET", "https://api.lemlist.com/api/v1/email-finder"),
        ("POST", "https://api.lemlist.com/api/email-finder"),
        ("POST", "https://api.lemlist.com/email-finder"),
    ]

    for method, url in endpoints:
        try:
            headers = {
                "X-API-Key": lemlist_key,
                "Content-Type": "application/json"
            }

            payload = {
                "domain": "example.com",
                "firstName": "John",
                "lastName": "Doe"
            }

            print(f"  [Testing] {method} {url}")

            if method == "GET":
                response = requests.get(url, params=payload, headers=headers, timeout=10)
            else:
                response = requests.post(url, json=payload, headers=headers, timeout=10)

            print(f"    [Status] {response.status_code}")

            if response.status_code in [200, 201]:
                print(f"    [OK] Endpoint working!")
                print(f"    [Response] {response.json()}")
                break
            elif response.status_code in [400, 401]:
                print(f"    [Auth/Input error] {response.text[:100]}")
            else:
                print(f"    [Response] {response.text[:100]}")

        except Exception as e:
            print(f"    [Error] {str(e)[:50]}")

else:
    print("  [Skip] Missing Lemlist key")

# ============================================================================
# 4. SMARTLEAD - Test Domain & SSL
# ============================================================================
print("\n[SMARTLEAD] Testing API Domain & SSL...\n")

if smartlead_key:
    domains = [
        "https://api.smartlead.io",
        "https://api.smartlead.app",
        "https://smartlead.io/api",
        "http://api.smartlead.io",  # Try HTTP
    ]

    for base_domain in domains:
        try:
            url = f"{base_domain}/campaigns"
            headers = {
                "Authorization": f"Bearer {smartlead_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "campaign_name": "Test",
                "status": "PAUSE"
            }

            print(f"  [Testing] {url}")
            response = requests.post(url, json=payload, headers=headers, timeout=10, verify=False)
            print(f"    [Status] {response.status_code}")

            if response.status_code in [200, 201, 400]:
                print(f"    [OK] Domain reachable!")
                if response.status_code == 200:
                    print(f"    [Response] {response.json()}")
                break
            else:
                print(f"    [Response] {response.text[:100]}")

        except Exception as e:
            error_str = str(e)
            if "SSL" in error_str or "certificate" in error_str:
                print(f"    [SSL Error] {error_str[:50]}")
            else:
                print(f"    [Error] {error_str[:50]}")

else:
    print("  [Skip] Missing Smartlead key")

print("\n" + "="*80)
print("DEBUG COMPLETE")
print("="*80 + "\n")

print("📋 NEXT STEPS:")
print("1. If Turso shows [OK], it's fixed")
print("2. Note which Apify actor ID worked (if any)")
print("3. Note which Lemlist endpoint worked (if any)")
print("4. Note which Smartlead domain worked (if any)")
print("\nThen update the integration files with correct endpoints.")
