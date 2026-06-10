"""
Stage 4 — Brevo
Input : list of contacts with email (from Stage 3)
Output: sends personalized outreach emails, returns send report
"""

import time
import requests
from config import BREVO_API_KEY, SENDER_EMAIL, SENDER_NAME

BREVO_BASE = "https://api.brevo.com/v3"
HEADERS = {
    "api-key": BREVO_API_KEY,
    "Content-Type": "application/json",
    "Accept": "application/json",
}


def send_outreach(contacts: list[dict]) -> dict:
    """
    Send personalized cold outreach to each contact that has a verified email.
    Returns a report: {"sent": [...], "failed": [...], "skipped": [...]}
    """
    # Filter to contacts with emails only
    to_send = [c for c in contacts if c.get("email")]
    skipped = [c for c in contacts if not c.get("email")]

    print(f"\n[Stage 4] Brevo — sending to {len(to_send)} contacts ({len(skipped)} skipped, no email)")

    report = {"sent": [], "failed": [], "skipped": skipped}

    for i, contact in enumerate(to_send, 1):
        name = f"{contact.get('first_name', '')} {contact.get('last_name', '')}".strip() or "there"
        email = contact["email"]
        company = contact.get("company") or contact.get("domain", "your company")
        title = contact.get("title", "")

        subject, body = _build_email(name.split()[0], company, title)

        print(f"  [{i}/{len(to_send)}] → {email} ({name}) ...", end=" ", flush=True)
        success = _send_single(
            to_email=email,
            to_name=name,
            subject=subject,
            body=body,
        )

        if success:
            print("✓ sent")
            report["sent"].append({"email": email, "name": name, "company": company})
        else:
            print("✗ failed")
            report["failed"].append({"email": email, "name": name, "company": company})

        # Brevo free tier: ~1 req/sec
        if i < len(to_send):
            time.sleep(1.1)

    print(f"\n  [✓] Sent: {len(report['sent'])} | Failed: {len(report['failed'])} | Skipped: {len(report['skipped'])}")
    return report


def _build_email(first_name: str, company: str, title: str) -> tuple[str, str]:
    """
    Build personalized subject + plain-text body.
    Sharp, short, human — not a template blast.
    """
    subject = f"quick question about {company}'s outbound"

    body = f"""Hey {first_name},

Saw {company} is scaling — wanted to reach out directly.

We help B2B teams automate their entire cold-outreach pipeline, from finding the right companies to getting emails in inboxes, without anyone touching a spreadsheet.

Worth a 15-min call to see if it's relevant for you?

Best,
{SENDER_NAME}

P.S. Happy to share what this looks like for a similar company if useful.
"""
    return subject, body


def _send_single(to_email: str, to_name: str, subject: str, body: str) -> bool:
    """Send one email via Brevo transactional API."""
    try:
        payload = {
            "sender": {"name": SENDER_NAME, "email": SENDER_EMAIL},
            "to": [{"email": to_email, "name": to_name}],
            "subject": subject,
            "textContent": body,
        }
        resp = requests.post(
            f"{BREVO_BASE}/smtp/email",
            headers=HEADERS,
            json=payload,
            timeout=15,
        )
        resp.raise_for_status()
        return True

    except requests.HTTPError as e:
        print(f"\n  [!] Brevo error: {e.response.status_code} — {e.response.text[:200]}")
        return False
    except Exception as e:
        print(f"\n  [!] Brevo unexpected error: {e}")
        return False
