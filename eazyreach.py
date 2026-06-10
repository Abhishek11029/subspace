"""
Stage 3 — Eazyreach
Input : list of contacts with linkedin_url (from Stage 2)
Output: same list, with "email" field added where resolved
"""

import time
import requests
from config import EAZYREACH_API_KEY

EAZYREACH_BASE = "https://api.eazyreach.app/v1"
HEADERS = {
    "Authorization": f"Bearer {EAZYREACH_API_KEY}",
    "Content-Type": "application/json",
}


def resolve_emails(contacts: list[dict]) -> list[dict]:
    """
    For each contact with a LinkedIn URL, call Eazyreach to get
    a verified work email. Contacts without a LinkedIn URL are skipped.
    Returns contacts list with 'email' field populated where found.
    """
    print(f"\n[Stage 3] Eazyreach — resolving emails for {len(contacts)} contacts")

    enriched = []
    resolved_count = 0

    for i, contact in enumerate(contacts, 1):
        linkedin_url = contact.get("linkedin_url", "")
        name = f"{contact.get('first_name', '')} {contact.get('last_name', '')}".strip()

        if not linkedin_url:
            print(f"  [{i}/{len(contacts)}] {name} — no LinkedIn URL, skipping")
            contact["email"] = None
            enriched.append(contact)
            continue

        print(f"  [{i}/{len(contacts)}] {name} ...", end=" ", flush=True)
        email = _resolve_single(linkedin_url)

        if email:
            print(f"✓ {email}")
            resolved_count += 1
        else:
            print("✗ not found")

        contact["email"] = email
        enriched.append(contact)

        # Eazyreach rate limit: ~1 req/sec
        if i < len(contacts):
            time.sleep(1.2)

    print(f"  [✓] Resolved {resolved_count}/{len(contacts)} emails")
    return enriched


def _resolve_single(linkedin_url: str) -> str | None:
    """Call Eazyreach and return verified email or None."""
    try:
        resp = requests.post(
            f"{EAZYREACH_BASE}/find-email",
            headers=HEADERS,
            json={"linkedin_url": linkedin_url},
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()

        # Common Eazyreach response shapes
        email = (
            data.get("email")
            or data.get("work_email")
            or data.get("data", {}).get("email")
            or None
        )

        # Only return if verification status is valid
        status = (
            data.get("verification_status")
            or data.get("status")
            or data.get("data", {}).get("status")
            or "valid"
        )

        if email and status.lower() in ("valid", "verified", "deliverable"):
            return email

        return None

    except requests.HTTPError as e:
        # 402 = out of credits, surface that clearly
        if e.response.status_code == 402:
            print(f"\n  [!!] Eazyreach credits exhausted — contact team for top-up")
            return None
        print(f"\n  [!] Eazyreach error: {e.response.status_code}")
        return None
    except Exception as e:
        print(f"\n  [!] Eazyreach unexpected error: {e}")
        return None
