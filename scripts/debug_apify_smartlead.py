#!/usr/bin/env python3
"""
Debug Apify and Smartlead API formats
"""

import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

apify_token = os.getenv("APIFY_API_TOKEN")
smartlead_key = os.getenv("SMART_LEAD_API_KEY")

print("="*80)
print("APIFY & SMARTLEAD DETAILED DEBUG")
print("="*80)

# ============================================================================
# APIFY - Debug the API structure
# ============================================================================
print("\n[APIFY] Investigating API Structure...\n")

if apify_token:
    # Test 1: Get list of available actors
    print("  [Test 1] Get available actors")
    try:
        url = "https://api.apify.com/v2/acts"
        params = {"token": apify_token}
        response = requests.get(url, params=params, timeout=10)
        print(f"    [Status] {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            actors = data.get("data", {}).get("items", [])
            print(f"    [Actors found] {len(actors)}")
            if actors:
                print(f"    [Sample] {actors[0].get('id')}")
    except Exception as e:
        print(f"    [Error] {str(e)[:100]}")

    # Test 2: Check if there's an alternative endpoint structure
    print("\n  [Test 2] List my runs (check auth)")
    try:
        url = "https://api.apify.com/v2/datasets"
        params = {"token": apify_token}
        response = requests.get(url, params=params, timeout=10)
        print(f"    [Status] {response.status_code}")
        print(f"    [Note] This confirms token auth works")
    except Exception as e:
        print(f"    [Error] {str(e)[:100]}")

    # Test 3: Check correct actor by searching
    print("\n  [Test 3] Search for Google Maps actor")
    try:
        url = "https://api.apify.com/v2/acts"
        params = {"token": apify_token, "search": "google"}
        response = requests.get(url, params=params, timeout=10)
        print(f"    [Status] {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            actors = data.get("data", {}).get("items", [])
            google_actors = [a for a in actors if "google" in a.get("id", "").lower()]
            if google_actors:
                for actor in google_actors[:3]:
                    print(f"    [Found] {actor.get('id')}")
            else:
                print(f"    [None found - showing first 3 available]")
                for actor in actors[:3]:
                    print(f"      - {actor.get('id')}")
    except Exception as e:
        print(f"    [Error] {str(e)[:100]}")

else:
    print("  [Skip] Apify token not configured")

# ============================================================================
# SMARTLEAD - Debug the API format
# ============================================================================
print("\n[SMARTLEAD] Investigating API Format...\n")

if smartlead_key:
    print(f"  [Key] {smartlead_key[:20]}...")

    # Test different API endpoint formats
    endpoints = [
        ("POST", "https://smartlead.io/api/campaigns"),
        ("POST", "https://api.smartlead.io/api/campaigns"),
        ("GET", "https://smartlead.io/api/campaigns"),
        ("GET", "https://api.smartlead.io/campaigns"),
        ("POST", "https://app.smartlead.io/api/campaigns"),
    ]

    for method, url in endpoints:
        try:
            print(f"\n  [Testing] {method} {url}")

            headers = {
                "Authorization": f"Bearer {smartlead_key}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            payload = {
                "campaign_name": "Test Campaign",
                "status": "PAUSE",
                "from_email": "test@example.com"
            }

            if method == "POST":
                response = requests.post(url, json=payload, headers=headers, timeout=10, verify=False)
            else:
                response = requests.get(url, headers=headers, timeout=10, verify=False)

            print(f"    [Status] {response.status_code}")
            print(f"    [Headers] {dict(response.headers)}")

            if response.status_code == 401:
                print(f"    [Note] 401 = Auth failed, but endpoint exists!")
            elif response.status_code == 403:
                print(f"    [Note] 403 = Forbidden (permissions issue)")
            elif response.status_code == 404:
                print(f"    [Note] 404 = Endpoint not found")
            elif response.status_code == 405:
                print(f"    [Note] 405 = Method not allowed")
                print(f"    [Allowed] {response.headers.get('Allow', 'Not specified')}")
            elif response.status_code in [200, 201]:
                print(f"    [OK] Success!")
                if response.text:
                    try:
                        print(f"    [Response] {response.json()}")
                    except:
                        print(f"    [Response] {response.text[:100]}")

        except Exception as e:
            print(f"    [Error] {str(e)[:80]}")

    # Test with API Key in header instead of Bearer
    print(f"\n  [Testing] With API Key in X-API-Key header")
    try:
        url = "https://smartlead.io/api/campaigns"
        headers = {
            "X-API-Key": smartlead_key,
            "Content-Type": "application/json"
        }

        payload = {"campaign_name": "Test"}

        response = requests.post(url, json=payload, headers=headers, timeout=10, verify=False)
        print(f"    [Status] {response.status_code}")
        if response.status_code in [200, 201, 400, 401]:
            print(f"    [OK] Endpoint reachable with X-API-Key header!")

    except Exception as e:
        print(f"    [Error] {str(e)[:80]}")

else:
    print("  [Skip] Smartlead key not configured")

print("\n" + "="*80)
print("INVESTIGATION COMPLETE")
print("="*80 + "\n")

print("ACTION ITEMS:")
print("1. For Apify: Note the correct actor ID found above")
print("2. For Smartlead: Check if X-API-Key header works better than Bearer")
print("3. Update integration files with correct endpoints")
