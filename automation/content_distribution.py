#!/usr/bin/env python3
"""
Sith Shit Content Distribution Workflow
Generates platform-specific posts from generated captions + trends.
Zero-cost social distribution: Reddit, Pinterest, Instagram hooks.

Usage:
    python automation/content_distribution.py [--date YYYY-MM-DD] [--platform reddit|pinterest|instagram|all]
"""

import json
import sys
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
CAPTIONS_DIR = ROOT / "captions"
TRENDS_DIR = ROOT / "trends"
LISTINGS_DIR = ROOT / "listings"
OUTPUT_DIR = ROOT / "distribution"

# Placeholder — update when storefront URLs are live
STOREFRONT_PRINTIFY = "https://your-store.printify.me"
STOREFRONT_PRINTFUL = "https://your-store.myshopify.com"
STOREFRONT_REDBUBBLE = "https://www.redbubble.com/people/yourname"


def load_captions(date_str: str):
    path = CAPTIONS_DIR / f"{date_str}.md"
    if not path.exists():
        return None
    return path.read_text(encoding="utf-8")


def load_trends(date_str: str):
    path = TRENDS_DIR / f"{date_str}.md"
    if not path.exists():
        return None
    return path.read_text(encoding="utf-8")


def load_listing(date_str: str, platform: str):
    path = LISTINGS_DIR / f"{date_str}.md"
    if not path.exists():
        return None
    content = path.read_text(encoding="utf-8")
    # Extract platform-specific line
    for line in content.splitlines():
        if platform.lower() in line.lower():
            return line.strip()
    return path.read_text(encoding="utf-8")


def parse_sections(text: str):
    items = []
    current = {"header": "", "body": "", "hashtags": ""}
    for raw in text.splitlines():
        line = raw.rstrip("\n")
        if line.startswith("## "):
            if current["header"] or current["body"] or current["hashtags"]:
                items.append(current)
            current = {"header": line.split("## ", 1)[1].strip(), "body": "", "hashtags": ""}
            continue
        if line.startswith("#") and not line.startswith("## "):
            tag_line = line.lstrip("#").strip()
            if tag_line:
                current["hashtags"] += ("\n" if current["hashtags"] else "") + tag_line
            continue
        if line.strip():
            current["body"] += ("\n" if current["body"] else "") + line
    if current["header"] or current["body"] or current["hashtags"]:
        items.append(current)
    parsed = []
    for item in items:
        if not item["header"]:
            continue
        body = item["body"].strip()
        lines = body.splitlines()
        hook = lines[0] if lines else ""
        cta = lines[-1] if lines else ""
        parsed.append({
            "header": item["header"],
            "body": body,
            "hashtags": item["hashtags"].strip(),
            "hook": hook,
            "cta": cta,
        })
    return parsed


def generate_reddit_post(item):
    """Convert a caption into a Reddit-friendly post."""
    hook = item.get("hook", "")
    body = item.get("body", "")
    hashtags = item.get("hashtags", "")
    
    title = hook.replace("*", "").replace("✨", "").strip()
    body_text = f"{body}\n\n"
    body_text += "Drop details:\n"
    body_text += "- 220 GSM heavyweight cotton\n"
    body_text += "- Pre-washed vintage hand\n"
    body_text += "- Oversized unisex\n"
    body_text += "- Archival print\n"
    body_text += "- Small batch, no restocks\n\n"
    body_text += "Shop: Sith Shit (link in bio/storefront)\n\n"
    body_text += "#Streetwear #GothicStreetwear #IndieStreetwear"
    
    return {"platform": "Reddit", "title": title, "body": body_text}


def generate_pinterest_pin(item):
    """Convert a caption into a Pinterest pin description."""
    hook = item.get("hook", "")
    body = item.get("body", "")
    hashtags = item.get("hashtags", "")
    
    desc = f"{hook} {body}\n\n"
    desc += "Sith Shit streetwear — Tarot Death Demoness collection.\n"
    desc += "Heavyweight cotton oversized tee. Gothic aesthetic. Limited drop.\n"
    desc += "Shop now at Sith Shit.\n\n"
    desc += hashtags
    
    return {"platform": "Pinterest", "description": desc}


def generate_instagram(item):
    """Return Instagram post using the new section shape."""
    header = item.get("header", "")
    body = item.get("body", "")
    hashtags = item.get("hashtags", "")
    hook = item.get("hook", "")
    cta = item.get("cta", "")
    caption = f"{hook}\n\n{body}\n\n{cta}\n\n{hashtags}".strip()
    return {"platform": "Instagram", "header": header, "caption": caption}


def save_distribution(date_str: str, posts: list):
    OUTPUT_DIR.mkdir(exist_ok=True)
    out_path = OUTPUT_DIR / f"{date_str}-distribution.md"
    
    lines = [f"# Sith Shit — Distribution Package {date_str}\n", "---\n"]
    for post in posts:
        lines.append(f"## {post['platform']}")
        if "title" in post:
            lines.append(f"**Title:** {post['title']}\n")
        if "body" in post:
            lines.append(f"**Body:**\n{post['body']}\n")
        if "caption" in post:
            lines.append(f"**Caption:**\n{post['caption']}\n")
        if "description" in post:
            lines.append(f"**Description:**\n{post['description']}\n")
        lines.append("---\n")
    
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"  ✓ Saved: {out_path}")
    return out_path


def main():
    date_str = datetime.now().strftime("%Y-%m-%d")
    platform_filter = "all"
    
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--date" and i+1 < len(args):
            date_str = args[i+1]
            i += 2
        elif args[i] == "--platform" and i+1 < len(args):
            platform_filter = args[i+1].lower()
            i += 2
        else:
            i += 1
    
    valid_platforms = ["reddit", "pinterest", "instagram", "all"]
    if platform_filter not in valid_platforms:
        print(f"✗ Unknown platform: {platform_filter}")
        print(f"  Available: {', '.join(valid_platforms)}")
        sys.exit(1)
    
    captions_text = load_captions(date_str)
    if not captions_text:
        print(f"✗ No captions found for {date_str}")
        sys.exit(1)
    
    items = parse_sections(captions_text)
    if not items:
        print("✗ No caption items parsed")
        sys.exit(1)
    
    print(f"\n{'='*60}")
    print(f"  SOUL TRIPPY — CONTENT DISTRIBUTION")
    print(f"  Date: {date_str}  |  Items: {len(items)}")
    print(f"{'='*60}")
    
    all_posts = []
    for item in items:
        if platform_filter in ["all", "reddit"]:
            all_posts.append(generate_reddit_post(item))
        if platform_filter in ["all", "pinterest"]:
            all_posts.append(generate_pinterest_pin(item))
        if platform_filter in ["all", "instagram"]:
            all_posts.append(generate_instagram(item))
    
    out_path = save_distribution(date_str, all_posts)
    print(f"\n  ✓ Generated {len(all_posts)} posts")
    print(f"  ✓ Output: {out_path}")
    print(f"\n  Next: Review the file, then post manually or schedule.")


if __name__ == "__main__":
    main()
