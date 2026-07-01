#!/usr/bin/env python3
"""
Sith Shit Design Rotation Workflow
Analyzes what's uploaded, what's trending, and suggests next design focus.

Zero-cost iteration loop: data → insight → design brief.

Usage:
    python automation/design_rotation.py [--date YYYY-MM-DD]
"""

import re, json, sys
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
UPLOADS_DIR = ROOT / "uploads"
TRENDS_DIR = ROOT / "trends"
ASSETS_DIR = ROOT / "assets"
OUTPUT_DIR = ROOT / "rotation"
DESIGN_FILE = ROOT / "assets" / "designs" / "tarot-death-demoness.png"
PROMPTS_DIR = ROOT / "prompts"


def list_prompt_files():
    if not PROMPTS_DIR.exists():
        return []
    return sorted(PROMPTS_DIR.glob("*.txt"))


def pick_best_prompt(trend):
    candidates = list_prompt_files()
    if not candidates:
        return None
    slug = re.sub(r"[^a-z0-9]+", "-", (trend.get("trend") or "").lower()).strip("-")
    keywords = [slug]
    for word in (trend.get("trend") or "").split():
        word = word.strip(".,/\\|").lower()
        if word and len(word) > 3:
            keywords.append(word)
    best = None
    best_score = -1
    for path in candidates:
        score = 0
        text = path.read_text(encoding="utf-8", errors="ignore").lower()
        for kw in keywords:
            if kw and kw in text:
                score += 2
            if kw and kw in path.name.lower():
                score += 3
        if score > best_score:
            best_score = score
            best = path
    return best if best_score > 0 else None


def prompt_brief_block():
    prompts = list_prompt_files()
    if not prompts:
        return []
    lines = [
        "",
        "---",
        "",
        "## Image Prompts",
        "",
    ]
    for p in prompts:
        lines.append(f"- `{p}`")
    return lines


def latest_trend_file() -> Path | None:
    files = sorted(TRENDS_DIR.glob("*.md"), reverse=True)
    return files[0] if files else None


def load_trends(date_str: str):
    path = TRENDS_DIR / f"{date_str}.md"
    if path.exists():
        return path.read_text(encoding="utf-8")
    fallback = latest_trend_file()
    if fallback:
        print(f"  No trend file for {date_str}; using latest: {fallback.name}")
        return fallback.read_text(encoding="utf-8")
    return None


def parse_trends(trends_text: str):
    """Extract trend items from trend markdown."""
    items = []
    lines = trends_text.splitlines()

    for line in lines:
        line = line.strip()
        if not (line.startswith("|") and "|" in line):
            continue
        if line.startswith("|---") or line.startswith("| ---"):
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        parts = [p for p in parts if p]
        if len(parts) < 3:
            continue
        trend_name = parts[0].strip("* ")
        if not trend_name or trend_name.lower() in {"trend", "trend name", "name"}:
            continue
        if trend_name.startswith("—") or trend_name.startswith("-"):
            continue
        items.append({
            "trend": trend_name,
            "source": parts[1] if len(parts) > 1 else "",
            "why": parts[2] if len(parts) > 2 else "",
            "angle": parts[3] if len(parts) > 3 else "",
        })
    return items


def get_platform_status(platform: str):
    platform_dir = UPLOADS_DIR / platform
    if not platform_dir.exists():
        return {"uploaded": [], "pending": []}
    
    packages = sorted(platform_dir.glob("*.md"))
    uploaded = []
    pending = []
    
    for pkg in packages:
        if pkg.name == "UPLOAD_GUIDE.md":
            continue
        marker = platform_dir / f"{pkg.name}.uploaded"
        if marker.exists():
            uploaded.append(pkg.stem)
        else:
            pending.append(pkg.stem)
    
    return {"uploaded": uploaded, "pending": pending}


def get_design_files():
    """List available design assets."""
    if not ASSETS_DIR.exists():
        return []
    return sorted(ASSETS_DIR.glob("**/*.png"))


def generate_rotation_brief(date_str: str):
    """Create a design rotation brief."""
    trends_text = load_trends(date_str)
    if not trends_text:
        print(f"✗ No trends found for {date_str}")
        sys.exit(1)
    
    trends = parse_trends(trends_text)
    
    # Gather upload status across all platforms
    all_uploaded = set()
    all_pending = set()
    platform_summary = {}
    
    for platform in ["printify", "printful", "redbubble"]:
        status = get_platform_status(platform)
        all_uploaded.update(status["uploaded"])
        all_pending.update(status["pending"])
        platform_summary[platform] = status
    
    designs = get_design_files()
    
    # Identify which trends are live
    live_trends = []
    pending_trends = []
    
    for trend in trends:
        name = trend.get("trend", "").lower()
        # Check if any pending package matches this trend
        matched = any(name in p.lower() for p in all_pending)
        if matched:
            pending_trends.append(trend)
        else:
            live_trends.append(trend)
    
    # Build the brief
    lines = [
        f"# Sith Shit — Design Rotation Brief",
        f"**Date:** {date_str}",
        f"**Generated:** {datetime.now().isoformat()}",
        "",
        "---",
        "",
        "## Current Inventory",
        f"- Designs available: {len(designs)}",
        f"- Total packages uploaded (all platforms): {len(all_uploaded)}",
        f"- Pending uploads: {len(all_pending)}",
        "",
    ]
    
    lines.append("### Platform Breakdown")
    for platform, status in platform_summary.items():
        lines.append(f"- {platform.upper()}: {len(status['uploaded'])} uploaded, {len(status['pending'])} pending")
    lines.append("")
    
    lines.extend([
        "---",
        "",
        "## Trends Analysis",
        "",
        "### Live (already have upload packages)",
    ])
    
    if live_trends:
        for trend in live_trends[:5]:
            lines.append(f"- **{trend['trend']}** — {trend['angle']}")
    else:
        lines.append("- None identified")
    
    lines.append("")
    lines.append("### Ready to Create (pending packages)")
    
    if pending_trends:
        for trend in pending_trends[:5]:
            lines.append(f"- **{trend['trend']}** — {trend['angle']}")
    else:
        lines.append("- Design rotation needed: no pending packages")
    
    lines.extend([
        "",
        "---",
        "",
        "## Design Assets",
    ])
    
    for d in designs:
        lines.append(f"- `{d}`")
    
    lines.extend([
        "",
        "---",
        "",
        "## Recommendations",
        "",
        "1. **Upload first:** Finish pending uploads to maximize existing revenue.",
        "2. **Design next:** Use pending trends to guide new artwork.",
        "3. **Test:** Small batch (5-10 units) on Printify first, expand if it moves.",
        "",
        f"**Keeper design:** `{DESIGN_FILE}`",
        "",
        "---",
        "",
        "*This brief is auto-generated from trends + upload status.*",
    ])
    
    OUTPUT_DIR.mkdir(exist_ok=True)
    out_path = OUTPUT_DIR / f"{date_str}-rotation-brief.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"  ✓ Saved brief: {out_path}")
    return out_path


def main():
    date_str = datetime.now().strftime("%Y-%m-%d")
    
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--date" and i+1 < len(args):
            date_str = args[i+1]
            i += 2
        else:
            i += 1
    
    print(f"\n{'='*60}")
    print(f"  SOUL TRIPPY — DESIGN ROTATION")
    print(f"  Date: {date_str}")
    print(f"{'='*60}")
    
    # Show quick status
    print(f"\n  STATUS SNAPSHOT:")
    for platform in ["printify", "printful", "redbubble"]:
        status = get_platform_status(platform)
        print(f"    {platform.upper()}: {len(status['uploaded'])} uploaded, {len(status['pending'])} pending")
    
    print(f"\n  Generating brief...")
    path = generate_rotation_brief(date_str)
    print(f"\n  ✓ Done! Open {path} to review your next moves.")


if __name__ == "__main__":
    main()
