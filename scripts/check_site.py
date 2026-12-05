#!/usr/bin/env python3
"""Check internal links and anchors in the built site.

Fails when a local href/src points at a missing file, or a #fragment does not
exist in the target page. External http(s), mailto:, tel:, data: and
javascript: links are out of scope (checked by check_sources.py).
"""
from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"

SKIP_PREFIXES = ("http://", "https://", "mailto:", "tel:", "data:", "javascript:")


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links: list[str] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "a" and "name" in a:
            self.ids.add(a["name"])
        for key in ("href", "src"):
            value = a.get(key)
            if value:
                self.links.append(value.strip())


def target_for(page: Path, ref: str) -> Path | None:
    parts = urlsplit(ref)
    path = parts.path
    if not path:
        return page
    if path.startswith("/"):
        candidate = SITE / path.lstrip("/")
    else:
        candidate = page.parent / path
    if candidate.is_dir():
        candidate = candidate / "index.html"
    elif candidate.suffix == "" and (candidate.with_suffix(".html")).exists():
        candidate = candidate.with_suffix(".html")
    return candidate.resolve()


def main() -> int:
    # archive/ is a frozen historical edition; its anchors are not maintained.
    pages = sorted(p for p in SITE.rglob("*.html") if "archive" not in p.parts)
    parsed: dict[Path, Links] = {}
    for page in pages:
        parser = Links()
        parser.feed(page.read_text(encoding="utf-8", errors="replace"))
        parsed[page.resolve()] = parser

    broken: list[str] = []
    for page, parser in parsed.items():
        for ref in parser.links:
            if ref.startswith(SKIP_PREFIXES) or ref.startswith("//"):
                continue
            target = target_for(page, ref)
            if target is None:
                continue
            if not target.exists():
                broken.append(f"{page.relative_to(SITE)} -> {ref} (missing file)")
                continue
            fragment = urlsplit(ref).fragment
            if not fragment or target.suffix != ".html":
                continue
            target_parser = parsed.get(target)
            if target_parser is None:
                target_parser = Links()
                target_parser.feed(target.read_text(encoding="utf-8", errors="replace"))
            if fragment not in target_parser.ids:
                broken.append(f"{page.relative_to(SITE)} -> {ref} (missing anchor)")

    print(f"pages={len(pages)} links_checked={sum(len(p.links) for p in parsed.values())} broken={len(broken)}")
    for row in broken[:50]:
        print("BROKEN", row)
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
