# Sith Shit Upload Guide — Printify / Printful / Redbubble

Last updated: 2026-06-22
Latest package: C:\Users\Austi\set4lyfe-mock\uploads\

---

## Workflow
1. Hermes cron generates listings + platform packages.
2. You review the packages in `uploads/<platform>/YYYY-MM-DD-*.md`.
3. You upload them manually (or with browser automation).

---

## Upload Order
1. Printify — primary POD, free storefront.
2. Printful — Etsy/WooCommerce integration.
3. Redbubble — print-on-demand marketplace.

---

## File Paths (today’s example)

C:\Users\Austi\set4lyfe-mock\uploads\printify\2026-06-22-y2k-neo-nostalgia-printify.md
C:\Users\Austi\set4lyfe-mock\uploads\printify\2026-06-22-kitsch-90s-graphic-chaos-printify.md
C:\Users\Austi\set4lyfe-mock\uploads\printify\2026-06-22-psychedelic-motifs-unexpected-color-combos-printify.md
C:\Users\Austi\set4lyfe-mock\uploads\printify\2026-06-22-bootleg-nostalgic-layouts-printify.md
C:\Users\Austi\set4lyfe-mock\uploads\printify\2026-06-22-modern-gothic-subverted-logos-printify.md

---

## Design Asset (shared)
C:\Users\Austi\set4lyfe-mock\assets\designs\tarot-death-demoness.png

---

## Printify
1. Go to printify.com → Products → Create product
2. Select **Unisex Heavyweight Tee** (or closest 200–240 GSM match)
3. Upload PNG from `assets\designs\tarot-death-demoness.png`
4. Set placement: **Chest / front-center**
5. Paste title and tags from the package file.
6. Save + add to store.

---

## Printful
1. Go to printful.com → Products → Add product
2. Choose **Unisex Heavyweight Tee**
3. Upload same design file.
4. Paste title/description from package.
5. Save + add to your connected store (Etsy/Shopify).

---

## Redbubble
1. Go to redbubble.com → Upload
2. Upload PNGLower third = design (no background removal needed).
3. Set title + tags from package.
4. Choose **T-shirt** product + placement.

---

## Tracking
After uploading a product, create a marker file:
uploads/<platform>/YYYY-MM-DD-<slug>-<platform>.md.uploaded
Contents: {"status": "uploaded", "file": "design.png", "platform": "<name>", "created": "YYYY-MM-DD"}