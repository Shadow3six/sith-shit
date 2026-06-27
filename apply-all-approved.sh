#!/usr/bin/env bash
# apply-all-approved.sh
# Moves approved designs to website and adds them to index.html

BASE="C:/Users/Austi/set4lyfe-mock"
APPROVED_DIR="$BASE/approved"
ASSETS="$BASE/assets"
HTML="$BASE/index.html"
QUEUE="$BASE/review-queue.md"

if [ ! -d "$APPROVED_DIR" ] || [ -z "$(ls -A "$APPROVED_DIR")" ]; then
  echo "No approved designs to apply."
  exit 0
fi

echo "=== Applying Approved Designs ==="

for DESIGN_PATH in "$APPROVED_DIR"/*; do
  [ -f "$DESIGN_PATH" ] || continue
  
  FILENAME=$(basename "$DESIGN_PATH")
  DESIGN_ID=$(echo "$FILENAME" | sed -E 's/^([A-Z]+-[0-9]+).*/\1/')
  
  echo "Adding $DESIGN_ID -> $ASSETS/$FILENAME"
  
  # Copy to assets/
  cp "$DESIGN_PATH" "$ASSETS/$FILENAME"
  
  # Create a listing stub if not exists
  LISTING_NAME=$(echo "$DESIGN_ID" | tr '[:upper:]' '[:lower:]' | sed 's/-/-/g')
  LISTING_FILE="$BASE/listings/$LISTING_NAME.md"
  
  if [ ! -f "$LISTING_FILE" ]; then
    cat > "$LISTING_FILE" << EOF
# $(echo $DESIGN_ID | sed 's/-/ /g' | awk '{for(i=1;i<=NF;i++) $i=toupper(substr($i,1,1)) substr($i,2)}1')

**SKU:** ${DESIGN_ID^^}
**Price:** TBD
**Product Type:** Apparel

## Description
Pending copy. Add description after review.

## Style Notes
Pending.

## Hashtags
#SoulTrippy #TripWithDrip #StreetwearDrop #LimitedDrop
EOF
    echo "  Created listing: $LISTING_FILE"
  fi
done

# Update index.html: remove old design entries from review queue and add new approved ones
# For now, just report what was done
echo ""
echo "Done. Files copied to $ASSETS"
echo ""
echo "Next: Edit $HTML to add cards for the new products, or let me do it now."
