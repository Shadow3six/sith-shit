#!/usr/bin/env bash
# deny-design.sh ID
# Usage: bash deny-design.sh ST-001

set -e
BASE="C:/Users/Austi/set4lyfe-mock"
QUEUE="$BASE/review-queue.md"
ID="$1"

if [ -z "$ID" ]; then
  echo "Usage: bash deny-design.sh <DESIGN_ID>"
  exit 1
fi

SRC="$BASE/pending"
DENIED="$BASE/denied"

echo "Denying $ID..."

mkdir -p "$DENIED"

# Move matching files to denied
find "$SRC" -maxdepth 1 -name "*$ID*" -type f -exec mv {} "$DENIED/" \;

# Update status in review-queue.md
sed -i "s/^- \*\*Status:\*\* \[ \] Pending  \[x\] Approved  \[ \] Denied/- **Status:** [ ] Pending  [x] Denied/" "$QUEUE"
sed -i "s/^- \*\*Status:\*\* \[x\] Approved  \[ \] Denied/- **Status:** [ ] Pending  [x] Denied/" "$QUEUE"
sed -i "s/^- \*\*Status:\*\* \[ \] Pending  \[x\] Denied/- **Status:** [x] Approved  [x] Denied/" "$QUEUE"

echo "Denied $ID"
