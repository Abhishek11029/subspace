#!/usr/bin/env python3
"""
Vocallabs Automated Outreach Pipeline
======================================
Usage:
    python main.py <seed_domain>

Example:
    python main.py stripe.com

Stages:
    1. Ocean.io   — find lookalike companies from seed domain
    2. Prospeo    — find C-suite / VP decision-makers per domain
    3. Eazyreach  — resolve LinkedIn URLs → verified work emails
    4. Brevo      — send personalized cold outreach emails

A safety checkpoint shows a full summary before any email is sent.
"""

import sys
import json
import time
from datetime import datetime

import config
from stages.ocean     import find_lookalikes
from stages.prospeo   import find_decision_makers
from stages.eazyreach import resolve_emails
from stages.brevo     import send_outreach
from checkpoint       import confirm_before_send


def run(seed_domain: str):
    start = time.time()
    print(f"\n{'═' * 60}")
    print(f"  Vocallabs Outreach Pipeline")
    print(f"  Seed: {seed_domain}  |  {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'═' * 60}")

    # ── Stage 1: Lookalike companies ──────────────────────────────
    lookalikes = find_lookalikes(seed_domain, limit=15)
    if not lookalikes:
        print("\n[!] No lookalike domains found. Exiting.")
        sys.exit(1)

    # ── Stage 2: Decision-makers ──────────────────────────────────
    contacts = find_decision_makers(lookalikes)
    if not contacts:
        print("\n[!] No contacts found across lookalike domains. Exiting.")
        sys.exit(1)

    # ── Stage 3: Email resolution ─────────────────────────────────
    enriched = resolve_emails(contacts)

    # ── Safety checkpoint ─────────────────────────────────────────
    go = confirm_before_send(seed_domain, lookalikes, contacts, enriched)
    if not go:
        print("  Aborted — no emails sent.\n")
        _save_results(seed_domain, lookalikes, enriched, report=None)
        sys.exit(0)

    # ── Stage 4: Send outreach ────────────────────────────────────
    report = send_outreach(enriched)

    # ── Final summary ─────────────────────────────────────────────
    elapsed = time.time() - start
    print(f"\n{'═' * 60}")
    print(f"  Pipeline complete in {elapsed:.1f}s")
    print(f"  Sent    : {len(report['sent'])}")
    print(f"  Failed  : {len(report['failed'])}")
    print(f"  Skipped : {len(report['skipped'])}  (no verified email)")
    print(f"{'═' * 60}\n")

    _save_results(seed_domain, lookalikes, enriched, report)


def _save_results(seed: str, lookalikes: list, enriched: list, report):
    """Save pipeline output to a timestamped JSON file for reference."""
    filename = f"run_{seed.replace('.', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    data = {
        "seed_domain": seed,
        "lookalikes": lookalikes,
        "contacts": enriched,
        "send_report": report,
    }
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)
    print(f"  Results saved → {filename}\n")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python main.py <seed_domain>")
        print("Example: python main.py stripe.com")
        sys.exit(1)

    # Validate all API keys are set before starting
    try:
        config.validate()
    except EnvironmentError as e:
        print(f"\n[ERROR] {e}")
        print("Copy .env.example → .env and fill in your API keys.\n")
        sys.exit(1)

    seed = sys.argv[1].lower().strip().replace("https://", "").replace("http://", "").strip("/")
    run(seed)
