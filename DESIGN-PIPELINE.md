# Soul Trippy Design Pipeline

## Overview
A continuous apparel design pipeline for Soul Trippy with human approval gates.

## Directories
- `pending/` — New designs waiting review
- `approved/` — Designs approved for website/sale
- `denied/` — Rejected designs
- `assets/` — Live website images (only approved go here)
- `listings/` — Product listing markdown files

## Quick Commands

### Review designs
```bash
bash review-designs.sh
```
Opens the review queue in your text editor. New designs are auto-added every 30 minutes.

### Approve / Deny
```bash
bash approve-design.sh ST-001   # Approve design
bash deny-design.sh ST-002      # Reject design
```

### Publish approved designs
```bash
bash apply-all-approved.sh
```
Copies approved images to `assets/`, creates listing stubs, and preps them for the site.

## Automation
- **Cron job:** `soul-trippy-apparel-generator` runs every 30 minutes
- Generates 4 designs per run (Tee, Hoodie, Sweatpants, Bomber Jacket)
- Appends new entries to `review-queue.md` with status: Pending

## Adding to the Website
After approving and applying designs, edit `index.html` to add product cards for the new items. Let me know when you want me to auto-inject approved products into the site.

## Style Rules
- Dark gothic / occult aesthetic (NOT satanic / religious)
- Crimson, black, gold palette with neon accents (pink/purple/cyan)
- Classy, not cartoonish
- No plaid
- Garment-first: patterns printed ON clothing, not swatches
