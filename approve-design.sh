#!/usr/bin/env bash
# approve-design.sh ID
# Usage: bash approve-design.sh ST-001

set -e
BASE="C:/Users/Austi/set4lyfe-mock"
QUEUE="$BASE/review-queue.md"
ID="$1"

if [ -z "$ID" ]; then
  echo "Usage: bash approve-design.sh <DESIGN_ID>"
  exit 1
fi

SRC="$BASE/pending"
APPROVED="$BASE/approved"

# Find the file path in review-queue.md
FILE=$(grep -A2 "## Design ID: $ID" "$QUEUE" | grep "^-\*\*File:\*\*" | sed 's/.*`/C:\\\\/;s/`//g;' | head -1)
# Also try simple pattern
if [ -z "$FILE" ]; then
  FILE=$(grep -E "^- \*\*File:\*\* .*$ID" "$QUEUE" | head -1 | sed 's/.*`\(.*\)`.*/\1/')
fi

if [ -z "$FILE" ]; then
  # Try relative path
  FILE="$SRC/$ID.png"
fi

echo "Approving $ID..."
echo "  Source: $SRC/$(basename "$FILE")"
echo "  Dest: $APPROVED/"

mkdir -p "$APPROVED"

# Move any files matching the ID from pending to approved
find "$SRC" -maxdepth 1 -name "*$ID*" -type f -exec mv {} "$APPROVED/" \;

# Update status in review-queue.md
sed -i "s/^- \*\*Status:\*\* \[ \] Pending  \[x\] Approved  \[x\] Denied/- **Status:** [x] Approved  [ ] Denied/" "$QUEUE"
sed -i "s/^- \*\*Status:\*\* \[ \] Pending  \[x\] Approved  \[ \] Denied/- **Status:** [x] Approved  \[ \] Denied/" "$QUEUE"
sed -i "s/^- \*\*Status:\*\* \[x\] Approved  \[ \] Denied/- **Status:** [x] Approved  [x] Denied/" "$QUEUE"

echo "Approved $ID"
echo "Run apply-all-approved.sh to publish to website"
