#!/usr/bin/env python3
"""Translate every visible page string, cached per locale.

The English pages are the source of truth. This script extracts each text node
from site/*.html and site/apps/*.html, translates the unique strings through
the public Google Translate endpoint, and writes data/i18n/content-<lang>.json.

The browser applies the dictionary by exact text-node match, so client-side
re-renders (filters, tables) are translated too. Product names are protected
with letter-only tokens before translation.
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DATA = json.loads((ROOT / "data/site.json").read_text())
OUT = ROOT / "data" / "i18n"
OUT.mkdir(exist_ok=True)
LANGS = ["pt", "es", "fr", "de", "it", "ja", "zh-cn", "ko", "ru"]
SEP = "[[[GBSEP]]]"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36"
TOKEN_PREFIX = re.compile(r"Z\s*X\s*Q\s*G\s*B", re.IGNORECASE)

# Do not translate product/app names; they are brand identifiers.
PROTECT = {"General Bots", "GB7", "GitHub", "MIT", "OpenAI", "Anthropic", "Google",
           "Microsoft", "Salesforce", "HubSpot", "Zendesk", "Atlassian", "Notion",
           "Dropbox", "Slack", "Zoom", "AWS", "Azure", "Supabase", "Grafana",
           "Moodle", "Frigate", "n8n", "Vercel", "Netlify", "Cloudflare", "Cursor",
           "Replit", "Stripe", "QuickBooks", "Workday", "BambooHR", "Shopify"}
for a in DATA["apps"]:
    PROTECT.add(a["name"])
for c in DATA["competitors"].values():
    PROTECT.add(c["name"])
PROTECT = {p for p in PROTECT if p and len(p) > 1}

# Status/position words are handled by the UI shell; override any machine output.
STATE = {
    "en": {"Shipped": "Shipped", "Partial": "Partial", "Preview": "Preview",
           "Deprecated": "Deprecated", "GA": "GA", "Advantage": "Advantage",
           "Parity": "Parity", "Gap": "Gap", "All": "All", "Yes": "Yes", "No": "No"},
    "pt": {"Shipped": "Disponível", "Partial": "Parcial", "Preview": "Prévia",
           "Deprecated": "Obsoleto", "GA": "GA", "Advantage": "Vantagem",
           "Parity": "Paridade", "Gap": "Lacuna", "All": "Tudo", "Yes": "Sim", "No": "Não"},
    "es": {"Shipped": "Disponible", "Partial": "Parcial", "Preview": "Vista previa",
           "Deprecated": "Obsoleto", "GA": "GA", "Advantage": "Ventaja",
           "Parity": "Paridad", "Gap": "Brecha", "All": "Todo", "Yes": "Sí", "No": "No"},
    "fr": {"Shipped": "Disponible", "Partial": "Partiel", "Preview": "Aperçu",
           "Deprecated": "Obsolète", "GA": "GA", "Advantage": "Avantage",
           "Parity": "Parité", "Gap": "Écart", "All": "Tout", "Yes": "Oui", "No": "Non"},
    "de": {"Shipped": "Verfügbar", "Partial": "Teilweise", "Preview": "Vorschau",
           "Deprecated": "Veraltet", "GA": "GA", "Advantage": "Vorteil",
           "Parity": "Parität", "Gap": "Lücke", "All": "Alle", "Yes": "Ja", "No": "Nein"},
    "it": {"Shipped": "Disponibile", "Partial": "Parziale", "Preview": "Anteprima",
           "Deprecated": "Deprecato", "GA": "GA", "Advantage": "Vantaggio",
           "Parity": "Parità", "Gap": "Divario", "All": "Tutto", "Yes": "Sì", "No": "No"},
    "ja": {"Shipped": "提供中", "Partial": "一部対応", "Preview": "プレビュー",
           "Deprecated": "非推奨", "GA": "GA", "Advantage": "優位",
           "Parity": "同等", "Gap": "不足", "All": "すべて", "Yes": "あり", "No": "なし"},
    "zh-cn": {"Shipped": "已提供", "Partial": "部分支持", "Preview": "预览",
              "Deprecated": "已弃用", "GA": "GA", "Advantage": "优势",
              "Parity": "持平", "Gap": "差距", "All": "全部", "Yes": "是", "No": "否"},
    "ko": {"Shipped": "제공", "Partial": "부분 지원", "Preview": "미리보기",
           "Deprecated": "사용 중단", "GA": "GA", "Advantage": "우위",
           "Parity": "동등", "Gap": "격차", "All": "전체", "Yes": "예", "No": "아니요"},
    "ru": {"Shipped": "Доступно", "Partial": "Частично", "Preview": "Предпросмотр",
           "Deprecated": "Устарело", "GA": "GA", "Advantage": "Преимущество",
           "Parity": "Паритет", "Gap": "Пробел", "All": "Все", "Yes": "Да", "No": "Нет"},
}


def extract_strings() -> list[str]:
    strings: set[str] = set()
    pages = list(SITE.glob("*.html")) + list((SITE / "apps").glob("*.html"))
    for p in pages:
        if p.name == "404.html":
            continue
        soup = BeautifulSoup(p.read_text(), "html.parser")
        for tag in soup(["script", "style", "svg", "noscript"]):
            tag.decompose()
        for t in soup.find_all(string=True):
            s = str(t).strip()
            if len(s) < 2 or not re.search(r"[A-Za-z]{2}", s):
                continue
            if s.startswith(("http", "//", "/", "{", "#", "data:", "mailto:")):
                continue
            if s in {a["name"] for a in DATA["apps"]}:
                continue
            if s in STATE["en"]:
                continue
            strings.add(s)
        for el in soup.find_all(True):
            for attr in ("placeholder", "title", "aria-label"):
                v = (el.get(attr) or "").strip()
                if len(v) < 2 or not re.search(r"[A-Za-z]{2}", v):
                    continue
                if v.startswith(("http", "//", "/", "{", "#", "data:", "mailto:")):
                    continue
                strings.add(v)
    return sorted(strings, key=lambda s: (len(s), s))


def protect(text: str) -> tuple[str, dict[str, str]]:
    tokens = {}
    out = text
    for i, term in enumerate(sorted(PROTECT, key=lambda term: (-len(term), term))):
        if term in out:
            tok = f"ZXQGB{i}QXZ"
            tokens[tok] = term
            out = out.replace(term, tok)
    return out, tokens


def restore(text: str, tokens: dict[str, str]) -> str | None:
    for tok, term in tokens.items():
        pattern = r"\s*".join(tok)
        text, count = re.subn(pattern, lambda _: term, text, flags=re.IGNORECASE)
        if not count:
            return None
    return text if text and not TOKEN_PREFIX.search(text) else None


def translate(text: str, lang: str) -> str:
    url = ("https://translate.googleapis.com/translate_a/single?client=gtx"
           f"&sl=en&tl={urllib.parse.quote(lang)}&dt=t&q=" + urllib.parse.quote(text))
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(5):
        try:
            raw = urllib.request.urlopen(req, timeout=45).read().decode("utf-8")
            data = json.loads(raw)
            return "".join(part[0] for part in data[0] if part[0])
        except Exception:
            time.sleep(1.5 * (attempt + 1))
    return ""


def batches(strings: list[str], max_chars: int = 1800):
    cur, size = [], 0
    for s in strings:
        if cur and size + len(s) + len(SEP) > max_chars:
            yield cur
            cur, size = [], 0
        cur.append(s)
        size += len(s) + len(SEP)
    if cur:
        yield cur


def run_lang(lang: str, strings: list[str]):
    path = OUT / f"content-{lang}.json"
    previous: dict[str, str] = json.loads(path.read_text()) if path.exists() else {}
    cache = {key: value for key, value in previous.items() if not TOKEN_PREFIX.search(value)}
    if cache != previous:
        path.write_text(json.dumps(cache, ensure_ascii=False, indent=1) + "\n")
    missing = [s for s in strings if s not in cache or not cache[s]]
    print(f"{lang}: {len(strings)} strings, {len(missing)} missing", flush=True)
    if not missing:
        return
    jobs = list(batches(missing))
    started = time.time()

    def one(job):
        joined = "\n" + SEP + "\n"
        payload, maps = [], []
        for s in job:
            p, m = protect(s)
            payload.append(p)
            maps.append(m)
        text = joined.join(payload)
        out = translate(text, lang)
        parts = out.split(SEP)
        if len(parts) != len(job):
            # Fallback: translate one by one when the sentinel is mangled.
            parts = []
            for p in payload:
                parts.append(translate(p, lang))
        for s, p, m in zip(job, parts, maps):
            value = restore(p.strip(), m)
            if value is not None:
                cache[s] = value

    with cf.ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(one, jobs))
    # Manual status overrides always win.
    for src, val in STATE[lang].items():
        cache[src] = val
    path.write_text(json.dumps(cache, ensure_ascii=False, indent=1) + "\n")
    print(f"{lang}: done in {time.time()-started:.1f}s", flush=True)


def main():
    only = sys.argv[1:] or LANGS
    strings = extract_strings()
    (ROOT / "data" / "text-strings.json").write_text(
        json.dumps(strings, ensure_ascii=False, indent=1) + "\n")
    print(f"extracted={len(strings)}", flush=True)
    for lang in only:
        run_lang(lang, strings)


if __name__ == "__main__":
    main()
