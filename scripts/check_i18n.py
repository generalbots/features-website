#!/usr/bin/env python3
"""Verify the 10 locale entry points and UI catalogs.

Checks:
  * /<lang>/ and /<lang>/apps/chat.html redirect to the canonical ?lang= URL
  * every site/lang/<code>.json parses and carries the app-page control keys
  * the English fallback keys exist
"""
from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE = "https://features.generalbots.org"
LANGS = ["en", "pt", "es", "fr", "de", "it", "ja", "zh-cn", "ko", "ru"]
KEYS = ["app.lineup", "app.capabilityTable", "app.parityPicture", "app.filterPlaceholder",
        "filter.partial", "app.prev", "app.next"]
LANG = Path(__file__).resolve().parent.parent / "site" / "lang"
TOKEN_PREFIX = re.compile(r"Z\s*X\s*Q\s*G\s*B", re.IGNORECASE)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def head(url: str):
    req = urllib.request.Request(url, method="HEAD")
    opener = urllib.request.build_opener(NoRedirect)
    try:
        with opener.open(req, timeout=20) as r:
            return r.status, r.headers.get("Location", "")
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Location", "")


def main() -> int:
    failures = []
    for path in sorted((LANG.parent / "i18n").glob("content-*.json")):
        if any(TOKEN_PREFIX.search(value) for value in json.loads(path.read_text()).values()):
            failures.append(f"{path}: unresolved translation placeholders")
    for code in LANGS:
        status, loc = head(f"{BASE}/{code}/")
        want = f"/?lang={code}"
        print(f"/{code}/ -> {status} {loc}")
        if status != 301 or loc != want:
            failures.append(f"/{code}/: {status} {loc} (want 301 {want})")

        status, loc = head(f"{BASE}/{code}/apps/chat.html")
        want = f"/apps/chat.html?lang={code}"
        print(f"/{code}/apps/chat.html -> {status} {loc}")
        if status != 301 or loc != want:
            failures.append(f"/{code}/apps/chat.html: {status} {loc} (want 301 {want})")

        path = LANG / f"{code}.json"
        try:
            data = json.loads(path.read_text())
        except Exception as exc:  # noqa: BLE001
            failures.append(f"{path}: {exc}")
            continue
        missing = [k for k in KEYS if not data.get(k)]
        if missing:
            failures.append(f"{path}: missing {missing}")

    print(f"\nlocales={len(LANGS)} failures={len(failures)}")
    for f in failures:
        print("FAIL", f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
