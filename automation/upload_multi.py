#!/usr/bin/env python3
"""
Sith Shit Multi-Platform Upload Automation
Zero-dependency upload workflow for Printify / Printful / Redbubble

Usage:
    python automation/upload_multi.py [--platform printify|printful|redbubble] [--start-from index]
"""

import json
import os
import sys
import webbrowser
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
PLATFORMS = {
    "printify": ROOT / "uploads" / "printify",
    "printful": ROOT / "uploads" / "printful", 
    "redbubble": ROOT / "uploads" / "redbubble",
}

PLATFORM_URLS = {
    "printify": "https://printify.com/app/products",
    "printful": "https://www.printful.com/dashboard",
    "redbubble": "https://www.redbubble.com/portfolio/manage",
}

DESIGN_FILE = ROOT / "assets" / "designs" / "tarot-death-demoness.png"
BRAND_TAG = "Trip with Drip"


def load_packages(platform_dir: Path):
    """Load all markdown upload packages for a platform."""
    packages = sorted(platform_dir.glob("*.md"), reverse=True)
    results = []
    for pkg in packages:
        if pkg.name == "UPLOAD_GUIDE.md":
            continue
        content = pkg.read_text(encoding="utf-8")
        # Simple parser - extract fields
        pkg_data = {
            "file": pkg.name,
            "path": str(pkg),
            "title": extract_field(content, "Product Title") or extract_field(content, "# ") or "Untitled",
            "description": extract_field(content, "## Description") or "",
            "tags": extract_field(content, "## Tags") or "",
            "product": extract_field(content, "## Product") or "",
            "placement": extract_field(content, "## Placement") or "",
            "design_file": extract_field(content, "## Design File") or str(DESIGN_FILE),
        }
        results.append(pkg_data)
    return results


def extract_field(content: str, label: str):
    """Extract value after a markdown label."""
    lines = content.splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith(label):
            # Get next non-empty line
            for j in range(i+1, len(lines)):
                if lines[j].strip():
                    return lines[j].strip()
            return ""
    return ""


def mark_uploaded(platform: str, pkg_file: str):
    """Create .uploaded marker file."""
    platform_dir = PLATFORMS[platform]
    marker = platform_dir / f"{pkg_file}.uploaded"
    data = {
        "status": "uploaded",
        "file": pkg_file,
        "platform": platform,
        "uploaded": datetime.now().isoformat(),
    }
    marker.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"    ✓ Marked: {marker.name}")


def show_status(platform: str):
    """Show current upload status for a platform."""
    platform_dir = PLATFORMS[platform]
    if not platform_dir.exists():
        print(f"  ✗ {platform} directory not found")
        return []
    
    packages = sorted(platform_dir.glob("*.md"))
    uploaded = sorted(platform_dir.glob("*.md.uploaded"))
    
    print(f"\n  {platform.upper()} STATUS:")
    print(f"    Packages: {len(packages)}")
    print(f"    Uploaded: {len(uploaded)}")
    
    pending = []
    for pkg in packages:
        if pkg.name == "UPLOAD_GUIDE.md":
            continue
        marker = platform_dir / f"{pkg.name}.uploaded"
        if marker.exists():
            print(f"    ✓ {pkg.name}")
        else:
            print(f"    ⏳ {pkg.name}")
            pending.append(pkg)
    
    return pending


def guided_upload(platform: str, start_index: int = 0):
    """Run guided upload workflow for a platform."""
    platform_dir = PLATFORMS[platform]
    if not platform_dir.exists():
        print(f"✗ Directory not found: {platform_dir}")
        return
    
    packages = load_packages(platform_dir)
    if not packages:
        print(f"✗ No packages found in {platform_dir}")
        return
    
    print(f"\n{'='*60}")
    print(f"  SOUL TRIPPY — {platform.upper()} UPLOAD WORKFLOW")
    print(f"{'='*60}")
    print(f"\n  {len(packages)} packages found")
    
    url = PLATFORM_URLS.get(platform, "")
    print(f"\n  STEP 1: Browser Setup")
    print(f"  Opening {platform} in your browser...")
    webbrowser.open(url)
    input("  Press Enter when you're logged in and ready...")
    
    for idx, pkg in enumerate(packages[start_index:], start=start_index):
        marker = platform_dir / f"{pkg['file']}.uploaded"
        if marker.exists():
            print(f"\n  [{idx+1}/{len(packages)}] SKIPPING (already uploaded): {pkg['file']}")
            continue
        
        print(f"\n  [{idx+1}/{len(packages)}] UPLOAD: {pkg['title']}")
        print(f"  {'─'*56}")
        print(f"  TITLE:     {pkg['title']}")
        print(f"  PRODUCT:   {pkg['product']}")
        print(f"  PLACEMENT: {pkg['placement']}")
        print(f"  TAGS:      {pkg['tags'][:100]}...")
        print(f"  DESIGN:    {pkg['design_file']}")
        
        print(f"\n  Click: Products → Create product")
        print(f"  Upload: {DESIGN_FILE}")
        print(f"  Placement: {pkg['placement']}")
        print(f"  Paste title + tags from package.")
        
        confirm = input("\n  Mark this as uploaded? (y/n/q): ").strip().lower()
        if confirm == "y":
            mark_uploaded(platform, pkg["file"])
            continue
        elif confirm == "q":
            print("  Quitting.")
            break
        else:
            print("  Skipped. You can mark it later.")
    
    print(f"\n{'='*60}")
    print("  WORKFLOW COMPLETE")
    print(f"{'='*60}")


def non_interactive_upload(platform: str, start_index: int = 0):
    platform_dir = PLATFORMS[platform]
    packages = load_packages(platform_dir)
    pending = [pkg for pkg in packages
               if not (platform_dir / f"{pkg['file']}.uploaded").exists()]
    if not pending:
        print(f"{platform}: no pending uploads")
        return
    pkg = pending[start_index]
    print(f"PENDING: {platform} > {pkg['file']}")
    print(f"TITLE:    {pkg['title']}")
    print(f"DESIGN:   {pkg['design_file']}")
    print(f"PRODUCT:  {pkg['product']}")
    print(f"PLACE:    {pkg['placement']}")
    print(f"URL:      {PLATFORM_URLS[platform]}")


def main():
    platform = "printify"
    start_index = 0
    non_interactive = False

    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--platform" and i + 1 < len(args):
            platform = args[i + 1].lower()
            i += 2
        elif args[i] == "--start-from" and i + 1 < len(args):
            start_index = int(args[i + 1])
            i += 2
        elif args[i] == "--non-interactive":
            non_interactive = True
            i += 1
        else:
            i += 1

    if platform not in PLATFORMS:
        print(f"✗ Unknown platform: {platform}")
        print(f"  Available: {', '.join(PLATFORMS.keys())}")
        sys.exit(1)

    if non_interactive:
        non_interactive_upload(platform, start_index)
        return

    pending = show_status(platform)
    if not pending:
        print(f"\n  All {platform} packages are already uploaded! ✓")
        return
    print(f"\n  Ready to upload {len(pending)} pending items.")
    confirm = input("  Start guided upload? (y/n): ").strip().lower()
    if confirm == "y":
        guided_upload(platform, start_index)


if __name__ == "__main__":
    main()
