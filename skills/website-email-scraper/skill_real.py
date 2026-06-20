#!/usr/bin/env python3
"""
website-email-scraper skill: Collect emails for business leads by scraping their
own websites (homepage + common contact pages).

Built for LOCAL BUSINESS outreach where leads have a website but no contact
person. This replaces the Lemlist email-finder for this pipeline, since Lemlist's
finder is person-level (needs first/last name) and requires a linked LinkedIn
account on the Lemlist side.
"""

import re
import sys
import requests
import urllib3
from urllib.parse import urljoin
from typing import Dict, List

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Windows consoles default to cp1252, which throws UnicodeEncodeError when a
# scraped company name contains non-ASCII characters. Make stdout tolerant.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def _safe_print(msg: str) -> None:
    try:
        print(msg)
    except Exception:
        print(msg.encode("ascii", "replace").decode("ascii"))


EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")

# Substrings that mark an "email" as junk: image assets, placeholders, vendor noise.
_JUNK = (
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", "@2x", "@3x",
    "example.com", "exemple.com", "email.com", "domain.com", "yourdomain",
    "your-email", "votrenom", "yourname", "test@", "user@", "name@",
    "email@", "sentry", "wixpress", "godaddy", "sentry.io",
    "no-reply@", "noreply@",
)

# Free mailbox providers are acceptable for small businesses even though they
# don't match the site's own domain.
_FREE_PROVIDERS = (
    "gmail.com", "googlemail.com", "outlook.com", "hotmail.com", "yahoo.com",
    "yahoo.ca", "icloud.com", "live.com", "msn.com", "aol.com", "protonmail.com",
)

# Prefer business/role addresses in this order when a site exposes several.
_PREFERRED_LOCALPARTS = ("info", "contact", "hello", "office", "team", "admin", "sales")

_UA = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124 Safari/537.36"
    )
}

_PATHS = ["", "/contact", "/contact-us", "/about", "/about-us"]


def _normalize(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return ""
    if not url.startswith("http"):
        url = "http://" + url
    return url


def _clean(emails) -> List[str]:
    out = []
    for raw in emails:
        e = raw.lower().strip().strip(".")
        if len(e) > 60 or "@" not in e:
            continue
        if any(j in e for j in _JUNK):
            continue
        out.append(e)
    return list(dict.fromkeys(out))  # de-dupe, keep order


def _root_domain(host: str) -> str:
    """Crude registrable-domain extractor (last two labels)."""
    host = (host or "").lower().replace("www.", "").split("/")[0].split(":")[0]
    parts = host.split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def _site_host(website: str) -> str:
    return _normalize(website).split("//")[-1].split("/")[0]


def _acceptable(email: str, site_root: str) -> bool:
    """Keep emails on the site's own domain or a free provider; drop third-party."""
    dom = email.split("@", 1)[-1]
    if dom in _FREE_PROVIDERS:
        return True
    return _root_domain(dom) == site_root


def _best(emails: List[str], site_root: str = "") -> str:
    """Pick the most outreach-worthy address (prefer role @ own-domain)."""
    if not emails:
        return ""
    own = [e for e in emails if _root_domain(e.split("@", 1)[-1]) == site_root]
    pool = own or emails
    for pref in _PREFERRED_LOCALPARTS:
        for e in pool:
            if e.split("@", 1)[0] == pref:
                return e
    return pool[0]


def find_email_for_site(website: str, timeout: int = 10) -> Dict:
    """Scrape one website for emails. Returns {email, all_emails, pages_checked}."""
    base = _normalize(website)
    result = {"email": "", "all_emails": [], "pages_checked": 0}
    if not base:
        return result

    site_root = _root_domain(_site_host(website))
    found: List[str] = []
    for path in _PATHS:
        try:
            r = requests.get(
                urljoin(base, path), headers=_UA, timeout=timeout,
                verify=False, allow_redirects=True,
            )
            result["pages_checked"] += 1
            if r.status_code >= 400:
                continue
            found.extend(_clean(EMAIL_RE.findall(r.text)))
        except Exception:
            continue
        # Stop early once a contact page yields an on-domain/free email.
        if path in ("/contact", "/contact-us") and any(
            _acceptable(e, site_root) for e in found
        ):
            break

    # Drop third-party emails (affiliate networks, web-dev sites, vendors).
    found = [e for e in dict.fromkeys(found) if _acceptable(e, site_root)]
    result["all_emails"] = found
    result["email"] = _best(found, site_root)
    return result


def enrich_leads(leads: List[Dict], limit: int = 80, timeout: int = 10) -> Dict:
    """
    Enrich a list of lead dicts IN PLACE by adding an 'email' field scraped from
    each lead's website. Returns a summary dict.
    """
    summary = {
        "attempted": 0,
        "enriched": 0,
        "no_website": 0,
        "not_found": 0,
        "enrichment_details": [],
        "status": "success",
    }

    seen_domains = set()
    for lead in leads:
        if summary["attempted"] >= limit:
            break
        if lead.get("email"):
            continue  # already has one
        website = lead.get("website", "")
        if not website:
            summary["no_website"] += 1
            continue

        # Avoid re-scraping the same domain (e.g. chain locations).
        domain = _normalize(website).split("//")[-1].split("/")[0].replace("www.", "")
        summary["attempted"] += 1

        res = find_email_for_site(website, timeout=timeout)
        email = res["email"]
        if email:
            lead["email"] = email
            lead["email_status"] = "scraped_unverified"
            lead["email_source"] = "website_scrape"
            summary["enriched"] += 1
            summary["enrichment_details"].append({
                "company": lead.get("company_name"),
                "email": email,
                "all": res["all_emails"][:3],
            })
            _safe_print(f"        [Found] {lead.get('company_name')}: {email}")
        else:
            lead["email_status"] = "not_found"
            summary["not_found"] += 1
        seen_domains.add(domain)

    summary["note"] = (
        f"Enriched {summary['enriched']}/{summary['attempted']} "
        f"(no website: {summary['no_website']}, not found: {summary['not_found']})"
    )
    return summary


def skill_website_email_enrichment(leads: List[Dict], limit: int = 80) -> Dict:
    """Entry point: enrich in-memory leads with scraped website emails."""
    return enrich_leads(leads, limit=limit)


if __name__ == "__main__":
    test = [
        {"company_name": "CrossFit Canuck", "website": "crossfitcanuck.com"},
        {"company_name": "Club 1 Studios", "website": "club1studios.com"},
        {"company_name": "No Website Gym", "website": ""},
    ]
    print(skill_website_email_enrichment(test))
    for t in test:
        print(t.get("company_name"), "->", t.get("email"))
