#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python automation/pipeline.py

TODAY=$(date +%F)
if [ -f "captions/${TODAY}.md" ]; then
  python automation/content_distribution.py --date "$TODAY"
else
  echo "No captions file for ${TODAY} — skipping content distribution."
fi

netlify deploy --prod
