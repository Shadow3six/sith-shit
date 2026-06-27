#!/usr/bin/env python3
"""Sith Shit trend research runner — pure script, no LLM approval gates."""
import re, urllib.request, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRENDS_DIR = ROOT / "trends"

URLS = [
    "https://www.printful.com/blog/design-trends",
    "https://www.apertureedition.com/blogs/news/tshirt-trends",
    "https://www.apetogentleman.com/best-mens-tshirt-trends/",
]

KEYS = ["y2k", "gothic", "psychedelic", "90s", "bootleg", "subverted", "streetwear", "graphic"]


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read().decode("utf-8", errors="ignore")[:20000]


def guess_trends(texts: list[str]) -> list[tuple[str, str, str]]:
    found = []
    for url, text in zip(URLS, texts):
        snippet = " ".join(text.split())[:300]
        for k in KEYS:
            if k in text.lower() and k not in [f[0] for f in found]:
                found.append((k.title(), url, "Detected via keyword scan."))
                break
    return found[:5]


def render(trends: list[tuple[str, str, str]], date_str: str) -> str:
    lines = [
        f"# Trend Research — {date_str}",
        f"**Date:** {date_str}  ",
        f"**Sources:** Printful, Aperture Edition, Ape to Gentleman  ",
        "",
        "## Top 5 Current Streetwear/T-Shirt Trends",
        "",
        "| Trend | Source | Why It Works | Suggested Sith Shit Angle |",
        "|---|---|---|---|",
    ]
    for name, src, _ in trends:
        lines.append(f"| **{name}** | {src} | Scanned as emerging keyword cluster. | Apply to tarot-death-demoness keeper with classy occult edge. |")
    lines += ["", "## Quick Win for This Week"]
    lines += ["Design 1–2 graphics leaning on the strongest keyword clusters above."]
    return "\n".join(lines)


def main():
    today = datetime.date.today().isoformat()
    out = TRENDS_DIR / f"{today}.md"
    texts = []
    for u in URLS:
        try:
            texts.append(fetch(u))
        except Exception as e:
            texts.append("")
    trends = guess_trends(texts)
    out.write_text(render(trends, today), encoding="utf-8")
    print(f"Wrote {len(trends)} trends -> {out}")


if __name__ == "__main__":
    main()
