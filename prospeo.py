"""
Stage 2 — Prospeo
Input : list of company domains (list[str])
Output: list of contacts with name, title, linkedin_url, domain
        [{"first_name": ..., "last_name": ..., "title": ..., "linkedin_url": ..., "domain": ...}]
"""

import time
import requests
from config import PROSPEO_API_KEY

PROSPEO_BASE = "https://api.prospeo.io/v1"
HEADERS = {
    "X-KEY": PROSPEO_API_KEY,
    "Content-Type": "application/json",
}

# Seniority levels we care about
TARGET_SENIORITIES = {"c_suite", "vp", "director", "owner", "partner", "founder"}


def find_decision_makers(domains: list[str]) -> list[dict]:
    """
    For each domain, call Prospeo /domain-search to get employees,
    filter to C-suite / VP level, and return contacts.
    """
    print(f"\n[Stage 2] Prospeo — finding decision-makers across {len(domains)} domains")

    all_contacts = []
    for i, domain in enumerate(domains, 1):
        print(f"  [{i}/{len(domains)}] {domain} ...", end=" ", flush=True)
        contacts = _search_domain(domain)
        print(f"{len(contacts)} contacts")
        all_contacts.extend(contacts)

        # Respect rate limits — Prospeo allows ~1 req/sec on free tier
        if i < len(domains):
            time.sleep(1.2)

    # Deduplicate by LinkedIn URL
    seen = set()
    unique = []
    for c in all_contacts:
        key = c.get("linkedin_url") or f"{c['first_name']}{c['last_name']}{c['domain']}"
        if key not in seen:
            seen.add(key)
            unique.append(c)

    print(f"  [✓] {len(unique)} unique decision-makers found")
    return unique


def _search_domain(domain: str) -> list[dict]:
    """Call Prospeo /domain-search and return filtered contacts."""
    try:
        resp = requests.post(
            f"{PROSPEO_BASE}/domain-search",
            headers=HEADERS,
            json={
                "company_domain": domain,
                "limit": 20,
            },
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()

        # Prospeo response shape: {"response": {"employee_list": [...]}}
        employees = (
            data.get("response", {}).get("employee_list")
            or data.get("employees")
            or data.get("data")
            or []
        )

        contacts = []
        for emp in employees:
            seniority = (emp.get("seniority") or "").lower().replace(" ", "_")
            title = emp.get("title") or emp.get("job_title") or ""

            # Keep C-suite, VP, Director, Founder, Owner, Partner
            is_target = (
                seniority in TARGET_SENIORITIES
                or any(t in title.lower() for t in ["ceo", "cto", "coo", "cfo", "vp ", "vice president",
                                                     "director", "founder", "head of", "chief"])
            )
            if not is_target:
                continue

            linkedin = (
                emp.get("linkedin_url")
                or emp.get("linkedin")
                or emp.get("linkedin_profile")
                or ""
            )

            contacts.append({
                "first_name":   emp.get("first_name") or "",
                "last_name":    emp.get("last_name") or "",
                "title":        title,
                "linkedin_url": linkedin,
                "company":      emp.get("company") or domain,
                "domain":       domain,
            })

        return contacts

    except requests.HTTPError as e:
        print(f"\n  [!] Prospeo error for {domain}: {e.response.status_code} — {e.response.text[:200]}")
        return []
    except Exception as e:
        print(f"\n  [!] Prospeo unexpected error for {domain}: {e}")
        return []
