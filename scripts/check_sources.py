#!/usr/bin/env python3
"""Check each competitor's official product page and record the public basis.

The output (data/competitor-sources.json) is evidence for the site's
'checked on' line: HTTP status, page title and final URL for every vendor page
referenced by the comparison. It does not copy vendor content.
"""
from __future__ import annotations

import concurrent.futures as cf
import html
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "data/site.json"
OUT = ROOT / "data/competitor-sources.json"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36"


def check(item):
    cid, c = item
    req = urllib.request.Request(c["site"], headers={"User-Agent": UA,
                                                     "Accept-Language": "en-US,en;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            raw = r.read(200_000).decode("utf-8", "replace")
            m = re.search(r"<title[^>]*>(.*?)</title>", raw, re.S | re.I)
            title = html.unescape(re.sub(r"\s+", " ", m.group(1)).strip()) if m else ""
            return cid, {"status": r.status, "final": r.geturl(), "title": title[:160], "ok": True}
    except Exception as e:
        return cid, {"status": None, "final": c["site"], "title": "", "ok": False,
                     "error": type(e).__name__}


def main():
    site = json.loads(SITE.read_text())
    comps = site["competitors"]
    results = {}
    with cf.ThreadPoolExecutor(max_workers=24) as ex:
        for cid, res in ex.map(check, comps.items()):
            results[cid] = res
    ok = sum(1 for r in results.values() if r["ok"])
    OUT.write_text(json.dumps({"checked": "2026-12-03", "reachable": ok,
                               "total": len(results), "sources": results},
                              indent=1) + "\n")
    print(f"checked={len(results)} reachable={ok}")
    for cid, r in sorted(results.items()):
        print(f"  {cid:18} {r['status']} {r['title'][:90]}")


if __name__ == "__main__":
    main()
