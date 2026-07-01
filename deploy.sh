#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python automation/dropship_brain.py

python automation/pipeline.py

TODAY=$(date +%F)
if [ -f "captions/${TODAY}.md" ]; then
  python automation/content_distribution.py --date "$TODAY"
fi

git add -A
if git diff --cached --quiet; then
  echo "No changes to commit."
else
  git commit -m "Deploy ${TODAY}: listings + content + netlify"
  git push origin main
fi
