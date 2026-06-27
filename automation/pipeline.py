#!/usr/bin/env python3
"""Sith Shit POD automation pipeline.

 Reads the latest trend research, updates/creates listings,
 and writes platform-ready upload packages for Printify, Printful, and Redbubble.
"""
import re, json, shutil
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRENDS_DIR = ROOT / "trends"
LISTINGS_DIR = ROOT / "listings"
UPLOADS_DIR = ROOT / "uploads"
KEEPER_DESIGN = ROOT / "assets/designs/tarot-death-demoness.png"


def latest_trend_file() -> Path | None:
    files = sorted(TRENDS_DIR.glob("*.md"), reverse=True)
    return files[0] if files else None


def parse_trends(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    trends = []
    current = {}
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 4:
            continue
        name = parts[0].strip("*").strip()
        if not name or name.lower() in {"trend", "--------", "---------", "name"}:
            continue
        if current.get("name"):
            trends.append(current)
        current = {
            "name": name,
            "source": parts[1],
            "why": parts[2],
            "angle": parts[3],
        }
    if current.get("name"):
        trends.append(current)
    return trends


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def clean_title(raw: str) -> str:
    # Remove leading numbers/bullets like "15 " or "1) "
    text = re.sub(r"^\d+[\s\)\-\.]+", "", raw.strip())
    # Remove common source suffixes
    text = re.sub(r"\s*[-–—|:]\s*(Printful|Printify|Redbubble|Etsy|Shopify|Gothic Attitude|My Gothic Girl|HighDezign|The Fashion Mint|Tops and Bottoms USA|Velzar).*", "", text, flags=re.IGNORECASE)
    # Remove year noise
    text = re.sub(r"\b20\d{2}\b", "", text)
    # Remove generic filler prefixes
    text = re.sub(r"^(The Ultimate|Ultimate|Best|Top|Trending|New|How to|What to|Guide to|Guide for)\s+", "", text, flags=re.IGNORECASE)
    # Remove question/colon tails
    text = re.sub(r"\?.*$", "", text)
    # Collapse whitespace
    text = re.sub(r"\s+", " ", text).strip()
    # Limit length
    if len(text) > 55:
        text = text[:52].rstrip() + "..."
    # Capitalize words (keep casing for acronyms)
    words = []
    for w in text.split():
        if w.isupper() and len(w) > 2:
            words.append(w)
        else:
            words.append(w.capitalize())
    return " ".join(words)


def printify_package(trend: dict) -> str:
    name = clean_title(trend["name"])
    title = (
        f"Sith Shit {name} Tee — Arcane Tarot Death Demoness "
        f"Streetwear — Trip with Drip"
    )
    desc = (
        f"Built from this week’s trend: {name}. "
        f"{trend.get('why', 'Streetwear-forward, limited drop.')} "
        f"220 GSM heavyweight cotton, pre-washed vintage hand, oversized unisex. "
        f"Archival print. Independent streetwear — Trip with Drip — Always."
    )
    tags = ", ".join([
        "tarot death", "demoness tee", "gothic streetwear", "reaper shirt",
        "occult fashion", "tarot card", "crimson gold black", "oversized tee",
        "alternative fashion", "dark aesthetic", "indie streetwear", "demon core",
        "gothic luxury", slugify(name),
    ])
    return (
        f"# Printify Upload Package — Sith Shit {name}\n\n"
        f"## Design File\n{KEEPER_DESIGN}\n\n"
        f"## Product Title\n{title}\n\n"
        f"## Description\n{desc}\n\n"
        f"## Tags\n{tags}\n\n"
        f"## Product\nUnisex Heavyweight Tee (200-240 GSM)\n\n"
        f"## Placement\nChest (front-center)\n\n"
        f"## Notes\n- Single design, small batch, no restocks planned\n"
        f"- Upload PNG as-is; no background removal needed\n"
        f"- Use Sith Shit brand colors: deep crimson, black, antique gold\n"
    )


def printful_package(trend: dict) -> str:
    name = clean_title(trend["name"])
    return (
        f"# Printful Upload Package — Sith Shit {name}\n\n"
        f"File: {KEEPER_DESIGN}\n\n"
        f"Title: Sith Shit {name} Tee — Tarot Death Demoness "
        f"Streetwear — Trip with Drip\n\n"
        f"Description: {trend.get('why', '')} 220 GSM, pre-washed, oversized. "
        f"Independent streetwear. Trip with Drip — Always.\n\n"
        f"Product: Unisex Heavyweight Tee\n"
        f"Placement: Chest (front)\n"
    )


def redbubble_package(trend: dict) -> str:
    name = clean_title(trend["name"])
    return (
        f"# Redbubble Upload Package — Sith Shit {name}\n\n"
        f"File: {KEEPER_DESIGN}\n\n"
        f"Title: Sith Shit {name} Tarot Death Demoness Tee\n\n"
        f"Tags: {slugify(name)}, tarot, demoness, gothic, streetwear, "
        f"trip-with-drip, occult, reaper, dark-aesthetic, indie, limited\n\n"
        f"Description: {trend.get('why', '')} Streetwear-forward tee from Sith Shit. "
        f"220 GSM. Trip with Drip — Always.\n"
    )


def run():
    latest = latest_trend_file()
    if not latest:
        print("No trend file found. Run trend research first.")
        return 1

    trends = parse_trends(latest)
    today = datetime.now().strftime("%Y-%m-%d")
    out_md = LISTINGS_DIR / f"{today}.md"
    listings_md = [f"# POD Listings — Auto-Generated {today}\n"]
    upload_packages = {"printify": [], "printful": [], "redbubble": []}

    for i, t in enumerate(trends[:5], 1):
        raw_name = t["name"]
        name = clean_title(raw_name)
        slug = slugify(name)
        if not slug:
            continue
        listings_md.append(f"## Listing {i} — {raw_name}\n")
        listings_md.append(
            f"**ProductTitle:** Sith Shit {name} Tee — Arcane Tarot Death "
            f"Demoness Streetwear — Trip with Drip\n\n"
            f"**Description:**\n{t.get('why', '')} 220 GSM, pre-washed, oversized. "
            f"Independent streetwear. Trip with Drip — Always.\n\n"
            f"**Design reference:** `{KEEPER_DESIGN}`\n\n"
            f"---\n"
        )
        upload_packages["printify"].append(
            (f"{today}-{slug}-printify.md", printify_package(t))
        )
        upload_packages["printful"].append(
            (f"{today}-{slug}-printful.md", printful_package(t))
        )
        upload_packages["redbubble"].append(
            (f"{today}-{slug}-redbubble.md", redbubble_package(t))
        )

    out_md.write_text("\n".join(listings_md), encoding="utf-8")
    print(f"Generated {len(upload_packages['printify'])} listings -> {out_md}")

    for platform, items in upload_packages.items():
        plat_dir = UPLOADS_DIR / platform
        plat_dir.mkdir(exist_ok=True)
        for fname, content in items:
            (plat_dir / fname).write_text(content, encoding="utf-8")
        print(f"{platform.capitalize()} upload packages -> {plat_dir}")

    return 0


if __name__ == "__main__":
    raise SystemExit(run())
