#!/usr/bin/env bash
# MysteryCards — Image Generator
# Reads all_cards_v2.csv and calls Cloudflare Workers AI (flux-2-klein-9b)
# to generate one image per card, saved as resources/images/<id>.jpg.
#
# Usage:
#   export CF_ACCOUNT=<account_id>
#   export CF_TOKEN=<api_token>
#   ./scripts/generate_images.sh [ID1,ID2,...]
#
# Pass a comma-separated list of card IDs as the first argument to generate
# only those cards (ignoring existing files). Omit to generate all missing cards.

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CSV="$ROOT/resources/data/all_cards_v2.csv"
IMG_DIR="$ROOT/resources/images"
API_URL="https://api.cloudflare.com/client/v4/accounts/${CF_ACCOUNT}/ai/run/@cf/black-forest-labs/flux-2-klein-9b"
STEPS=25

# ── Validate environment ────────────────────────────────────────────────────
if [[ -z "${CF_ACCOUNT:-}" || -z "${CF_TOKEN:-}" ]]; then
  echo "Error: set CF_ACCOUNT and CF_TOKEN before running." >&2
  exit 1
fi

mkdir -p "$IMG_DIR"

# ── Parse optional ID filter ────────────────────────────────────────────────
ONLY_IDS="${1:-}"   # e.g. "CRO_HER_MET_M,CRO_HER_MET_F"

# ── Helpers ─────────────────────────────────────────────────────────────────
should_generate() {
  local id="$1"
  local dest="$IMG_DIR/${id}.jpg"
  if [[ -n "$ONLY_IDS" ]]; then
    [[ ",$ONLY_IDS," == *",${id},"* ]]
  else
    [[ ! -f "$dest" ]]
  fi
}

generate() {
  local id="$1"
  local prompt="$2"
  local dest="$IMG_DIR/${id}.jpg"
  local tmp
  tmp="$(mktemp)"

  local http_code
  http_code=$(curl --silent --show-error \
    --request POST \
    --url "$API_URL" \
    --header "Authorization: Bearer ${CF_TOKEN}" \
    --header 'Content-Type: multipart/form-data' \
    --form "prompt=${prompt}" \
    --form "steps=${STEPS}" \
    --form 'width=1024' \
    --form 'height=1024' \
    --write-out '%{http_code}' \
    --output "$tmp")

  if [[ "$http_code" != "200" ]]; then
    echo "FAILED (HTTP $http_code): $(cat "$tmp")" >&2
    rm -f "$tmp"
    return 1
  fi

  # Check for JSON error (success:false) vs base64 image payload
  if python3 -c "import sys,json; d=json.load(open('$tmp')); sys.exit(0 if d.get('success') else 1)" 2>/dev/null; then
    # Decode base64 image from result.image
    python3 -c "
import json, base64
with open('$tmp') as f:
    d = json.load(f)
with open('$dest', 'wb') as f:
    f.write(base64.b64decode(d['result']['image']))
"
    local size
    size=$(wc -c < "$dest")
    echo "saved ($(( size / 1024 )) KB)"
    rm -f "$tmp"
    return 0
  else
    echo "FAILED (API error): $(python3 -c "import json; d=json.load(open('$tmp')); print(d.get('errors',d))" 2>/dev/null || cat "$tmp")" >&2
    rm -f "$tmp"
    return 1
  fi
}

# ── Main loop ────────────────────────────────────────────────────────────────
total=0
skipped=0
generated=0
failed=0
failed_ids=()

# Count how many we'll generate (skip header row)
to_generate=()
while IFS=, read -r id power archetype element gender couple_id prompt; do
  [[ "$id" == "id" ]] && continue   # header
  # prompt may contain commas — re-read properly below
  if should_generate "$id"; then
    to_generate+=("$id")
  else
    (( skipped++ )) || true
  fi
done < "$CSV"

total="${#to_generate[@]}"
echo "Skipped (already exist): $skipped"
echo "To generate: $total"
[[ $total -eq 0 ]] && echo "Nothing to do." && exit 0

# Process — re-parse CSV properly with python to handle quoted commas in prompts
idx=0
while IFS= read -r line; do
  idx=$(( idx + 1 ))
  id=$(echo "$line" | cut -d',' -f1)
  prompt=$(echo "$line" | python3 -c "
import sys, csv
row = next(csv.reader([sys.stdin.read().strip()]))
print(row[6])  # prompt is column index 6
")

  # Check if this ID is in our to_generate list
  skip=true
  for tid in "${to_generate[@]}"; do
    [[ "$tid" == "$id" ]] && skip=false && break
  done
  [[ "$skip" == true ]] && continue

  generated_so_far=$(( generated + failed + 1 ))
  printf "[%3d/%d] %s … " "$generated_so_far" "$total" "$id"

  if generate "$id" "$prompt"; then
    (( generated++ )) || true
  else
    (( failed++ )) || true
    failed_ids+=("$id")
  fi

  # Brief pause between requests (reduced for paid subscription)
  [[ $(( generated + failed )) -lt $total ]] && sleep 0.2

done < <(tail -n +2 "$CSV")

echo ""
echo "Done. $generated generated, $failed failed."
if [[ ${#failed_ids[@]} -gt 0 ]]; then
  echo ""
  echo "Failed cards:"
  for id in "${failed_ids[@]}"; do
    echo "  $id"
  done
  exit 1
fi
