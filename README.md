# Vocallabs Automated Outreach Pipeline

One input. Four stages. Zero humans in the loop.

```
python main.py stripe.com
```

---

## What it does

| Stage | Tool | Input → Output |
|-------|------|----------------|
| 1 | Ocean.io | seed domain → lookalike company domains |
| 2 | Prospeo | domains → C-suite/VP contacts + LinkedIn URLs |
| 3 | Eazyreach | LinkedIn URLs → verified work emails |
| 4 | Brevo | contacts → personalized outreach emails sent |

A **safety checkpoint** shows a full summary before any email fires — you confirm with `y` or abort with `n`.

---

## Setup

### 1. Clone & install

```bash
git clone <repo-url>
cd outreach-pipeline
pip install -r requirements.txt
```

### 2. Get accounts (in this order)

1. **Namecheap** — buy a domain (reimbursed — submit screenshot + UPI ID to Vocallabs form)
2. **Company email** — set up `you@yourdomain.com` via Namecheap
3. **Ocean.io** — sign up using your company email (required)
4. **Prospeo** — sign up at app.prospeo.io
5. **Eazyreach** — sign up, then send your details to Vocallabs for credit top-up
6. **Brevo** — sign up, verify your sender domain

### 3. Configure environment

```bash
cp .env.example .env
# Fill in your API keys in .env
```

```env
OCEAN_API_KEY=...
PROSPEO_API_KEY=...
EAZYREACH_API_KEY=...
BREVO_API_KEY=...
SENDER_EMAIL=you@yourdomain.com
SENDER_NAME=Your Name
```

---

## Run

```bash
python main.py stripe.com
```

The pipeline will:
1. Find ~15 lookalike companies to Stripe
2. Pull C-suite/VP contacts from each
3. Resolve verified emails via LinkedIn URLs
4. Show you a full summary + preview
5. Ask: **Send emails? [y/N]**
6. Fire outreach if you confirm

Results are saved to a timestamped JSON file after each run.

---

## Project structure

```
outreach-pipeline/
├── main.py              # orchestrator — single entry point
├── stages/
│   ├── ocean.py         # Stage 1: Ocean.io lookalike finder
│   ├── prospeo.py       # Stage 2: Prospeo decision-maker search
│   ├── eazyreach.py     # Stage 3: Eazyreach email resolver
│   └── brevo.py         # Stage 4: Brevo email sender
├── checkpoint.py        # safety summary + confirmation prompt
├── config.py            # loads + validates env vars
├── .env.example         # template — copy to .env
├── requirements.txt
└── README.md
```

---

## Edge cases handled

- **Missing LinkedIn URL** — contact skipped in Stage 3, not crashed
- **Eazyreach credits exhausted** — surfaces clear error, pipeline continues
- **Partial domain failures** — one bad domain doesn't kill the whole run
- **Rate limits** — 1.2s sleep between API calls on all stages
- **Deduplication** — contacts deduped by LinkedIn URL across domains
- **No emails found** — checkpoint aborts cleanly before Stage 4

---

## Interview tips

- Walk through `main.py` first — it's the full picture
- Each stage is its own file — easy to extend or swap out a tool
- The checkpoint in `checkpoint.py` shows judgment / safety awareness
- Run it live on `stripe.com` or `razorpay.com` — both work well as seeds
