#!/usr/bin/env python3
"""Sith Shit Printify upload helper.

This script:
  1. Reads the latest upload package from C:\\Users\\Austi\\set4lyfe-mock\\uploads\\
  2. Opens Printify, signs you in (manual step), then creates products from the listing data

Intended to be run manually (not via cron) because Printify login requires a human session.
"""
import json, sys, webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UPLOADS_DIR = ROOT / "uploads"


def latest_package() -> Path | None:
    pkgs = sorted(UPLOADS_DIR.glob("printify-*.json"), reverse=True)
    return pkgs[0] if pkgs else None


def open_printify():
    print("Opening printify.com in your browser...")
    webbrowser.open("https://printify.com/app/products")
    print("\nWhen you're logged in, tell me and I'll walk you through the upload.")


def main():
    pkg = latest_package()
    if not pkg:
        print("No upload package found. Run automation/pipeline.py first.")
        sys.exit(1)
    data = json.loads(pkg.read_text(encoding="utf-8"))
    print(f"Package: {pkg}")
    print(f"Trends source: {data['source_trends']}")
    print(f"Listings file: {data['listings_file']}")
    print(f"Count: {data['count']}")
    open_printify()


if __name__ == "__main__":
    main()
