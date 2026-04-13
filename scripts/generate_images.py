"""
MysteryCards — Image Generator
Reads all_cards_v2.csv and calls the Cloudflare Workers AI flux-2-dev endpoint
to generate one image per card, saved as resources/images/<id>.jpg.

Usage:
    export CF_ACCOUNT=<account_id>
    export CF_TOKEN=<api_token>
    python3 scripts/generate_images.py [--steps 25] [--dry-run] [--only CRO_HER_MET_M,...]

Skips cards whose image file already exists.
Retries up to 3 times on transient errors with exponential back-off.
"""

import argparse
import csv
import os
import sys
import time
from pathlib import Path

import base64
import json

try:
    import requests
except ImportError:
    sys.exit("Missing dependency: pip install requests")

# ─────────────────────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────────────────────
ROOT      = Path(__file__).parent.parent
CSV_PATH  = ROOT / "resources" / "data" / "all_cards_v2.csv"
IMG_DIR   = ROOT / "resources" / "images"
API_URL   = "https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/@cf/black-forest-labs/flux-2-klein-9b"

# ─────────────────────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────────────────────
MAX_RETRIES      = 3
RETRY_BASE_DELAY = 5   # seconds; doubled on each retry
INTER_REQUEST_DELAY = 1  # seconds between successful requests (be polite)

# ─────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────
def generate_image(session: requests.Session, url: str, prompt: str, steps: int) -> bytes:
    """Call the API and return raw image bytes. Raises on failure."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = session.post(
                url,
                files={
                    "prompt": (None, prompt),
                    "steps":  (None, str(steps)),
                    "width":  (None, "1024"),
                    "height": (None, "1024"),
                },
                timeout=120,
            )
        except requests.RequestException as exc:
            if attempt == MAX_RETRIES:
                raise
            delay = RETRY_BASE_DELAY * (2 ** (attempt - 1))
            print(f"    Network error ({exc}), retry {attempt}/{MAX_RETRIES} in {delay}s…")
            time.sleep(delay)
            continue

        if resp.status_code == 200:
            try:
                body = resp.json()
            except ValueError:
                # Raw binary response (some models return bytes directly)
                return resp.content

            if body.get("success") and body.get("result", {}).get("image"):
                return base64.b64decode(body["result"]["image"])

            errors = body.get("errors", [])
            msg = errors[0]["message"] if errors else resp.text[:400]
            raise RuntimeError(f"API error: {msg}")

        if resp.status_code in (429, 500, 502, 503, 504):
            if attempt == MAX_RETRIES:
                resp.raise_for_status()
            delay = RETRY_BASE_DELAY * (2 ** (attempt - 1))
            print(f"    HTTP {resp.status_code}, retry {attempt}/{MAX_RETRIES} in {delay}s…")
            time.sleep(delay)
            continue

        # Non-retryable error
        resp.raise_for_status()

    raise RuntimeError("Exceeded max retries")

# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Generate card images via Cloudflare AI")
    parser.add_argument("--steps",   type=int, default=25, help="Diffusion steps (default 25)")
    parser.add_argument("--dry-run", action="store_true",  help="Print prompts, make no API calls")
    parser.add_argument("--only",    type=str, default="",
                        help="Comma-separated list of card IDs to (re-)generate, ignoring existing files")
    args = parser.parse_args()

    account = os.environ.get("CF_ACCOUNT", "").strip()
    token   = os.environ.get("CF_TOKEN",   "").strip()
    if not account or not token:
        sys.exit("Set CF_ACCOUNT and CF_TOKEN environment variables before running.")

    only_ids = {s.strip() for s in args.only.split(",") if s.strip()}

    IMG_DIR.mkdir(parents=True, exist_ok=True)

    # Load cards
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        cards = list(csv.DictReader(f))
    print(f"Loaded {len(cards)} cards from {CSV_PATH.name}")

    # Filter
    to_generate = []
    skipped = 0
    for card in cards:
        cid  = card["id"]
        dest = IMG_DIR / f"{cid}.jpg"
        if only_ids:
            if cid not in only_ids:
                continue
        elif dest.exists():
            skipped += 1
            continue
        to_generate.append((cid, card["prompt"], dest))

    print(f"Skipped (already exist): {skipped}")
    print(f"To generate: {len(to_generate)}")
    if not to_generate:
        print("Nothing to do.")
        return

    if args.dry_run:
        print("\n-- DRY RUN -- (no API calls)\n")
        for cid, prompt, dest in to_generate:
            print(f"{cid}:\n  {prompt[:120]}…\n  → {dest}\n")
        return

    url = API_URL.format(account=account)
    session = requests.Session()
    session.headers["Authorization"] = f"Bearer {token}"

    errors = []
    for i, (cid, prompt, dest) in enumerate(to_generate, 1):
        print(f"[{i:>3}/{len(to_generate)}] {cid} …", end=" ", flush=True)
        try:
            image_bytes = generate_image(session, url, prompt, args.steps)
            dest.write_bytes(image_bytes)
            print(f"saved ({len(image_bytes)//1024} KB)")
        except Exception as exc:
            print(f"FAILED: {exc}")
            errors.append((cid, str(exc)))

        if i < len(to_generate):
            time.sleep(INTER_REQUEST_DELAY)

    print(f"\nDone. {len(to_generate) - len(errors)} generated, {len(errors)} failed.")
    if errors:
        print("\nFailed cards:")
        for cid, msg in errors:
            print(f"  {cid}: {msg}")
        sys.exit(1)


if __name__ == "__main__":
    main()
