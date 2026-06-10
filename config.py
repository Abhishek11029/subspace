import os
from dotenv import load_dotenv

load_dotenv()

OCEAN_API_KEY     = os.getenv("OCEAN_API_KEY")
PROSPEO_API_KEY   = os.getenv("PROSPEO_API_KEY")
EAZYREACH_API_KEY = os.getenv("EAZYREACH_API_KEY")
BREVO_API_KEY     = os.getenv("BREVO_API_KEY")

SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_NAME  = os.getenv("SENDER_NAME", "Abhishek")

def validate():
    missing = []
    for name, val in [
        ("OCEAN_API_KEY",     OCEAN_API_KEY),
        ("PROSPEO_API_KEY",   PROSPEO_API_KEY),
        ("EAZYREACH_API_KEY", EAZYREACH_API_KEY),
        ("BREVO_API_KEY",     BREVO_API_KEY),
        ("SENDER_EMAIL",      SENDER_EMAIL),
    ]:
        if not val:
            missing.append(name)
    if missing:
        raise EnvironmentError(f"Missing env vars: {', '.join(missing)}")
