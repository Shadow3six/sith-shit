#!/usr/bin/env bash
# review-design.sh
# Opens review-queue.md for easy approval/denial

BASE="C:/Users/Austi/set4lyfe-mock"
QUEUE="$BASE/review-queue.md"

echo "=== Soul Trippy Design Review ==="
echo ""
grep -A5 "## Design ID:" "$QUEUE" | grep -E "(Design ID|Type|Status)" | sed 's/- \*\*//g; s/\*\*://g'
echo ""
echo "To approve:  bash approve-design.sh <ID>"
echo "To deny:      bash deny-design.sh <ID>"
echo "To publish:   bash apply-all-approved.sh"
echo ""
echo "Opening review queue..."
start "" "$QUEUE"
