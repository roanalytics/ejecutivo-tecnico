#!/usr/bin/env python3
"""Download the YouTube thumbnails a page uses into <dir>/assets/thumbs/<id>.jpg.

Usage: python3 -I thumbs.py <page-dir>

Reads every video id in the page's DATA ("id": "<11 characters>") and fetches
https://i.ytimg.com/vi/<id>/mqdefault.jpg (320x180) only for ids not downloaded yet.
Pages never hotlink: screenshots and offline viewing need local files.
"""
import concurrent.futures
import os
import re
import sys
import urllib.request

ID = re.compile(r'"id":\s*"([A-Za-z0-9_-]{11})"')


def fetch(vid, out):
    path = os.path.join(out, f"{vid}.jpg")
    if os.path.exists(path):
        return "cached"
    try:
        with urllib.request.urlopen(f"https://i.ytimg.com/vi/{vid}/mqdefault.jpg", timeout=20) as r:
            data = r.read()
    except OSError:
        return "failed"
    with open(path, "wb") as f:
        f.write(data)
    return "downloaded"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    page = os.path.join(sys.argv[1], "index.html")
    ids = sorted(set(ID.findall(open(page, encoding="utf-8").read())))
    out = os.path.join(sys.argv[1], "assets", "thumbs")
    os.makedirs(out, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda v: fetch(v, out), ids))
    print(f"{len(ids)} ids: " + ", ".join(f"{results.count(k)} {k}" for k in ("downloaded", "cached", "failed")))
    return 1 if "failed" in results else 0


if __name__ == "__main__":
    sys.exit(main())
