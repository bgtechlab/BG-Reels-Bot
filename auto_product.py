#!/usr/bin/env python3
"""Site ka sabse naya product chunta hai, jiski reel abhi tak nahi bani (reels_done.json)."""
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

PRODUCTS_URL = "https://raw.githubusercontent.com/bgtechlab/bgtech/main/data/products.json"
PAGE_URL = "https://bgtechlab.github.io/bgtech/products/{}/"
DONE_FILE = Path("reels_done.json")
MAX_AGE_DAYS = 30  # itne din tak ke product pehle liye jate hain


def load_done():
    try:
        return json.loads(DONE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []


def mark_done(url):
    done = load_done()
    if url and url not in done:
        DONE_FILE.write_text(json.dumps(done + [url], indent=1), encoding="utf-8")


def pick(products, done, today):
    oldest = (today - timedelta(days=MAX_AGE_DAYS)).strftime("%Y-%m-%d")
    pending = [p for p in products
               if not p.get("guide") and p.get("id") and PAGE_URL.format(p["id"]) not in done]
    # pehle 30 din wale naye product; wo khatam hon to purane (sabse naya pehle)
    fresh = [p for p in pending if str(p.get("date", "")) >= oldest] or pending
    fresh.sort(key=lambda p: str(p.get("date", "")), reverse=True)
    return PAGE_URL.format(fresh[0]["id"]) if fresh else ""


def main():
    with urllib.request.urlopen(PRODUCTS_URL, timeout=30) as r:
        products = json.load(r)
    url = pick(products, set(load_done()), datetime.now(timezone.utc))
    print(f"Chuna: {url}" if url else "Koi naya product nahi mila jiski reel baaki ho.")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
        fh.write(f"article_url={url}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
