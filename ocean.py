"""
Stage 1 — Ocean.io
Input : seed domain (str)
Output: list of lookalike company domains (list[str])
"""

import time
import requests
from config import OCEAN_API_KEY

OCEAN_BASE = "https://api.ocean.io/v1"
HEADERS = {
    "Authorization": f"Bearer {OCEAN_API_KEY}",
    "Content-Type": "application/json",
}


def find_lookalikes(seed_domain: str, limit: int = 15) -> list[str]:
    """
    Use Ocean.io /lookalikes endpoint to find companies
    similar to the seed domain.
    Returns a list of domain strings.
    """
    print(f"\n[Stage 1] Ocean.io — finding lookalikes for: {seed_domain}")

    # Step 1: resolve seed domain to an Ocean company ID
    company_id = _resolve_company_id(seed_domain)
    if not company_id:
        print(f"  [!] Could not resolve {seed_domain} in Ocean.io — skipping lookalike stage")
        return []

    # Step 2: fetch lookalikes
    domains = _fetch_lookalikes(company_id, limit)
    print(f"  [✓] Found {len(domains)} lookalike domains")
    return domains


def _resolve_company_id(domain: str) -> str | None:
    """Search Ocean.io for the seed company and return its internal ID."""
    try:
        resp = requests.post(
            f"{OCEAN_BASE}/companies/search",
            headers=HEADERS,
            json={"filters": {"website": {"value": domain}}},
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        companies = data.get("companies") or data.get("data") or []
        if not companies:
            return None
        return companies[0].get("id") or companies[0].get("company_id")
    except requests.HTTPError as e:
        print(f"  [!] Ocean.io search error: {e.response.status_code} — {e.response.text[:200]}")
        return None
    except Exception as e:
        print(f"  [!] Ocean.io unexpected error: {e}")
        return None


def _fetch_lookalikes(company_id: str, limit: int) -> list[str]:
    """Call the lookalikes endpoint and extract domains."""
    try:
        resp = requests.get(
            f"{OCEAN_BASE}/companies/{company_id}/lookalikes",
            headers=HEADERS,
            params={"limit": limit},
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        companies = data.get("lookalikes") or data.get("companies") or data.get("data") or []

        domains = []
        for c in companies:
            domain = (
                c.get("website")
                or c.get("domain")
                or c.get("web_address")
                or ""
            )
            domain = domain.replace("https://", "").replace("http://", "").strip("/").lower()
            if domain:
                domains.append(domain)

        # deduplicate while preserving order
        seen = set()
        unique = []
        for d in domains:
            if d not in seen:
                seen.add(d)
                unique.append(d)
        return unique

    except requests.HTTPError as e:
        print(f"  [!] Ocean.io lookalikes error: {e.response.status_code} — {e.response.text[:200]}")
        return []
    except Exception as e:
        print(f"  [!] Ocean.io unexpected error: {e}")
        return []
