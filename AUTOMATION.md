# Sith Shit — 3 Monetization Workflows

> Zero-cost, zero-dependency Python scripts. Run from the `set4lyfe-mock` directory.

---

## Workflow 1: Multi-Platform Upload Automation
**File:** `automation/upload_multi.py`

Uploads your generated packages to Printify, Printful, and Redbubble with guided tracking.

```bash
python automation/upload_multi.py --platform printify
python automation/upload_multi.py --platform printful
python automation/upload_multi.py --platform redbubble
```

What it does:
- Opens the platform in your browser
- Shows you exactly what to paste (title, description, tags)
- Waits for you to confirm each upload
- Creates `.uploaded` marker files to track progress
- Lets you resume where you left off (`--start-from 3`)

Prerequisites: You must be logged into each platform in the browser.

---

## Workflow 2: Content Distribution
**File:** `automation/content_distribution.py`

Turns your generated captions into platform-specific posts.

```bash
python automation/content_distribution.py --date 2026-06-22 --platform all
python automation/content_distribution.py --date 2026-06-22 --platform reddit
```

Output: `distribution/2026-06-22-distribution.md`

Contains:
- Reddit post titles + bodies (no hashtags)
- Pinterest pin descriptions
- Instagram captions (for manual posting or scheduling)

---

## Workflow 3: Design Rotation
**File:** `automation/design_rotation.py`

Analyzes upload status + trends to tell you what to work on next.

```bash
python automation/design_rotation.py --date 2026-06-22
```

Output: `rotation/2026-06-22-rotation-brief.md`

Shows:
- How many designs are uploaded vs pending per platform
- Which trends are live vs ready to create
- Recommended next steps

---

## Quick Start / All-in-One

Run all 3 for today:

```bash
cd C:/Users/Austi/set4lyfe-mock

# 1. Distribution posts
python automation/content_distribution.py --date 2026-06-22 --platform all

# 2. Rotation insight
python automation/design_rotation.py --date 2026-06-22

# 3. Guided upload (start with printify)
python automation/upload_multi.py --platform printify
```

---

## Installation

No external packages needed — these run with the Python that ships with Hermes.

---

## Next Steps

1. **Today:** Run Content Distribution + Design Rotation
2. **This week:** Complete Workflow 1 (printify → printful → redbubble)
3. **Ongoing:** Pair with your existing cron jobs (trends, listings, captions)

---

## Troubleshooting

- **No output?** Check that `captions/` and `trends/` have files for the date.
- **Upload script stuck?** Press Ctrl+C, then re-run with `--start-from N`.
- **Wrong data?** Verify your `assets/designs/` path in the upload guide.

---

*Built for Sith Shit — Trip with Drip — Always.*
