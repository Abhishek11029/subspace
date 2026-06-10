"""
checkpoint.py
Shows a summary of everything the pipeline found,
and asks for confirmation before any emails are sent.
"""


def confirm_before_send(
    seed_domain: str,
    lookalikes: list[str],
    contacts: list[dict],
    enriched: list[dict],
) -> bool:
    """
    Print a full summary and prompt the user to confirm.
    Returns True if user says yes, False otherwise.
    """
    ready_to_send = [c for c in enriched if c.get("email")]

    print("\n" + "━" * 60)
    print("  OUTREACH PIPELINE — SUMMARY")
    print("━" * 60)
    print(f"  Seed domain       : {seed_domain}")
    print(f"  Lookalike cos     : {len(lookalikes)}")
    print(f"  Decision-makers   : {len(contacts)}")
    print(f"  Emails resolved   : {len(ready_to_send)}")
    print("━" * 60)

    if not ready_to_send:
        print("  [!] No contacts with verified emails — nothing to send.")
        print("━" * 60 + "\n")
        return False

    print(f"\n  Preview (first {min(5, len(ready_to_send))}):\n")
    for c in ready_to_send[:5]:
        name = f"{c.get('first_name','')} {c.get('last_name','')}".strip()
        print(f"    → {c['email']:<35}  {name:<25}  {c.get('title','')}")

    if len(ready_to_send) > 5:
        print(f"    ... and {len(ready_to_send) - 5} more")

    print("\n" + "━" * 60)
    answer = input(f"\n  Send emails to all {len(ready_to_send)} contacts? [y/N] ").strip().lower()
    print()

    return answer == "y"
