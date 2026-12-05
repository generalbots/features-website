#!/usr/bin/env python3
"""Extract the General Bots app catalog and documented features.

Sources (read-only inputs, not vendored):
  * botserver/src/apps/registry/entries*.rs  — authoritative app registry
  * botbook/src/07-user-interface/apps/*.md  — per-app documentation
  * botserver/.product                        — launcher split / supported tier

Output: data/catalog.json
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from extra_features import EXTRA

GB = Path(os.environ.get("GB_ROOT", "/home/rodriguez/src/generalbots"))
REG = GB / "botserver/src/apps/registry"
DOCS = GB / "botbook/src/07-user-interface/apps"
OUT = Path(__file__).resolve().parent.parent / "data/catalog.json"

CATEGORY_LABELS = {
    "ai": "AI & Assistants",
    "business": "Business",
    "office": "Office & Productivity",
    "dev": "Development",
    "system": "System & Tools",
}

SUPPORTED = {
    "chat", "drive", "browser", "clock-widget", "jukebox", "player",
    "calculator", "notes", "photos", "timer", "weather", "integrations",
    "about", "settings",
}

DOC_ALIAS = {"templates": "templates.md", "templates-app": "templates-app.md"}

# Display names where the registry title is an internal nickname.
NAME_OVERRIDE = {"drive": "Drive"}

SKIP_HEADINGS = {
    "keyboard shortcuts", "api endpoints", "api reference", "tips & tricks",
    "troubleshooting", "related pages", "see also", "navigation", "overview",
    "quick suggestions",
    "query parameters", "create room request", "create campaign request",
    "usage", "accessing player", "direct url", "from chat", "from drive",
    "what changed in this page", "opening it", "when to use something else",
    "a caution for real use", "what it does", "why it matters", "limits",
    "security note", "before you empty it", "where the data comes from",
    "choosing between the planning apps", "choosing between the time apps",
    "how this relates to the preview switch", "widgets versus apps",
    "api", "limits of this page", "why it is useful", "when to open it",
    "before deploying", "a note about production", "why it is worth opening",
    "why ownership transfer is separate", "why it exists", "the data path",
}

PLATFORM_FEATURES = [
    {
        "name": "AI assistant can operate it",
        "description": "The same agent that chats can open this app and act on it through typed app actions, with the result returned to the conversation.",
        "status": "ga",
        "origin": "platform",
    },
    {
        "name": "Single sign-on and role-based access",
        "description": "Shared identity, roles, consent scopes and per-tenant isolation from the platform, not a separate account per app.",
        "status": "ga",
        "origin": "platform",
    },
    {
        "name": "Self-hosted or managed deployment",
        "description": "The whole suite — this app included — runs on your own infrastructure or as a managed service.",
        "status": "ga",
        "origin": "platform",
    },
]


def lite_edition_apps() -> set[str]:
    """Apps shipped by the GB Lite / government desktop product file."""
    cfg = GB / "botserver/.product.gblite"
    try:
        text = cfg.read_text()
    except OSError:
        return {"chat", "drive"}
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("apps="):
            return {a.strip() for a in line.split("=", 1)[1].split(",") if a.strip()}
    return {"chat", "drive"}


def parse_registry():
    apps = {}
    for path in [REG / "entries.rs", REG / "entries_extra.rs"]:
        src = path.read_text()
        for block in re.findall(r"AppSpec \{(.*?)\n\s*\},?\s*\)?", src, re.S):
            def field(name):
                m = re.search(rf'{name}:\s*"((?:[^"\\]|\\.)*)"', block)
                return m.group(1).replace('\\"', '"').replace("\\n", " ") if m else ""

            app_id = field("id")
            if not app_id:
                continue
            apps[app_id] = {
                "id": app_id,
                "name": NAME_OVERRIDE.get(app_id, field("title")),
                "category": field("category"),
                "categoryLabel": CATEGORY_LABELS.get(field("category"), field("category")),
                "color": field("color"),
                "path": field("url"),
                "description": field("description"),
                "keywords": field("keywords"),
                "icon": field("icon"),
            }
    return apps


def clean(text: str, limit: int = 300) -> str:
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[`*_>#|]", " ", text)
    text = re.sub(r"\s+", " ", text).strip(" -–—")
    if len(text) > limit:
        cut = text[:limit]
        text = cut.rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return text


def first_paragraph(section: str) -> str:
    buf = []
    for line in section.splitlines():
        s = line.strip()
        if not s:
            if buf:
                break
            continue
        if s.startswith("|"):
            if buf:
                break
            cells = [c.strip() for c in s.strip("|").split("|")]
            if re.match(r"^:?-{2,}", cells[0] or ""):
                continue
            return clean(" — ".join(c for c in cells if c)[:400])
        if s.startswith(("-", "*", "1.", "2.", "3.")):
            if buf:
                break
            buf.append(s.lstrip("-*0123456789. "))
        elif s.startswith("#"):
            break
        else:
            buf.append(s)
        if len(" ".join(buf)) > 300:
            break
    return clean(" ".join(buf))


def section(lines, header_re):
    start = None
    for i, line in enumerate(lines):
        if re.match(header_re, line.strip(), re.I):
            start = i + 1
            break
    if start is None:
        return ""
    end = len(lines)
    for j in range(start, len(lines)):
        if re.match(r"^##\s+", lines[j]):
            end = j
            break
    return "\n".join(lines[start:end])


def table_features(body: str, status_from_notes: bool = True) -> list[dict]:
    """Read capability tables: | Capability | Notes/Status |."""
    out, seen = [], set()
    header = None
    for line in body.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) < 2:
            continue
        if re.match(r"^:?-{2,}", cells[0]):
            continue
        if header is None:
            header = [c.lower() for c in cells]
            if not any(k in " ".join(header) for k in
                       ("capability", "feature", "action", "control", "notes",
                        "description", "status", "purpose", "behavior")):
                return []
            if any(header[0].startswith(k) for k in
                   ("stage", "area", "widget", "field", "setting", "option",
                    "plan", "step", "type", "report")):
                return []
            continue
        name = clean(cells[0], 90)
        if not name or name.lower() in seen or len(name) < 3:
            continue
        desc = clean(" ".join(cells[1:]), 320)
        desc = re.sub(r"^(available|partial|local preview|local only|yes|no)\s*[—:-]?\s+", "",
                      desc, flags=re.I)
        status = None
        blob = " ".join(cells).lower()
        if "not implemented" in blob or "local only" in blob or "local preview" in blob:
            status = "partial"
        elif any(h in " ".join(header) for h in ("status",)):
            first = cells[1].lower() if len(cells) > 1 else ""
            if first.startswith("partial") or "partial" in first:
                status = "partial"
            elif first.startswith("local"):
                status = "partial"
            elif first.startswith("available"):
                status = "ga"
        seen.add(name.lower())
        out.append({"name": name, "description": desc, "tableStatus": status})
    return out


def extract_features(doc: Path, app: dict) -> list[dict]:
    if not doc.exists():
        return []
    text = doc.read_text()
    lines = text.splitlines()
    features = []

    for header in (r"^##\s+(features|core features|key features)\s*$",
                   r"^##\s+what the shipped editor exposes\s*$",
                   r"^##\s+what it does\s*$"):
        body = section(lines, header)
        if not body:
            continue
        if re.search(r"^###\s+", body, re.M):
            for chunk in re.split(r"^###\s+", body, flags=re.M)[1:]:
                title_line, _, rest = chunk.partition("\n")
                title = clean(title_line, 90)
                if not title or title.lower() in SKIP_HEADINGS:
                    continue
                if re.search(r"^\|", rest, re.M):
                    rows = table_features(rest)
                    if len(rows) >= 3:
                        features.extend(rows)
                        continue
                desc = first_paragraph(rest)
                features.append({"name": title, "description": desc})
        else:
            rows = table_features(body)
            if len(rows) >= 3:
                features.extend(rows)
            else:
                desc = first_paragraph(body)
                if desc:
                    features.append({"name": app["name"], "description": desc})
        if len(features) >= 4:
            break

    if len(features) < 3:
        # No feature section: use the documented H3 capabilities across the page.
        for chunk in re.split(r"^###\s+", text, flags=re.M)[1:]:
            title_line, _, rest = chunk.partition("\n")
            title = clean(title_line, 90)
            if not title or title.lower() in SKIP_HEADINGS:
                continue
            desc = first_paragraph(rest)
            if desc and title.lower() not in {f["name"].lower() for f in features}:
                features.append({"name": title, "description": desc})
            if len(features) >= 8:
                break

    # Deduplicate, keep order, and drop table-of-values fragments that are not
    # capabilities (a stage list, a field legend, a shortcut chip row).
    seen, unique = set(), []
    headerish = re.compile(r"^[A-Za-z /(.)]+\s+[—–-]\s+[A-Za-z /(.)]+$")
    for f in features:
        key = f["name"].lower()
        if key in seen or not f.get("description"):
            continue
        desc = f["description"].strip()
        if headerish.match(desc) and len(desc) < 48:
            continue
        if (len(desc) < 64 and " — " in desc and
                desc.split(" — ")[0] in {"Calendar", "Label", "Mode", "Type",
                                          "Option", "Filter", "Chart", "Function"}):
            continue
        if f["name"].startswith(("📊", "📧", "📅", "❓")):
            continue
        f["name"] = re.sub(r"^[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]+\s*", "",
                           f["name"]).strip()
        if app["id"] == "chat" and key in {
                "tables", "infographic", "cards", "list", "comparison",
                "timeline", "markdown", "chart"}:
            f["name"] = f"Response format: {f['name']}"
        seen.add(key)
        unique.append(f)
    return unique


def app_status(app_id: str) -> str:
    if app_id in SUPPORTED:
        return "ga"
    if app_id == "clock":
        return "deprecated"
    return "preview"


def main():
    registry = parse_registry()
    lite = lite_edition_apps() | {"about", "settings"}
    catalog = []
    for app_id, app in registry.items():
        doc_name = DOC_ALIAS.get(app_id, f"{app_id}.md")
        doc = DOCS / doc_name
        app["edition"] = "lite" if app_id in lite else "standard"
        feats = extract_features(doc, app)
        base = app_status(app_id)
        for f in feats:
            blob = f"{f['name']} {f['description']}".lower()
            # App tier and capability state are separate: an app can be Preview
            # while a documented capability is shipped in the code.
            f["status"] = "shipped"
            if f.get("tableStatus") == "partial":
                f["status"] = "partial"
            if any(k in blob for k in ("local only", "local preview", "not implemented")):
                f["status"] = "partial"
            elif "partial" in blob:
                f["status"] = "partial"
            f["evidence"] = f"botbook/src/07-user-interface/apps/{doc_name}"
            f.pop("tableStatus", None)
        have = {f["name"].lower() for f in feats}
        for name, desc, ev in EXTRA.get(app_id, []):
            if name.lower() in have:
                continue
            feats.append({"name": name, "description": desc, "status": "shipped",
                          "evidence": ev})
            have.add(name.lower())
        if not feats:
            # Keep every registry app represented, even when it has no page yet.
            feats = [
                {"name": f"{app['name']} workspace",
                 "description": app["description"],
                 "status": "shipped",
                 "evidence": "botserver/src/apps/registry/entries.rs"},
                {"name": "Suite window and data model",
                 "description": f"{app['name']} runs as a window in the suite with the shared identity, data store and audit layer.",
                 "status": "shipped",
                 "evidence": "botserver/src/apps/registry/entries.rs"},
            ]
        if app_id == "drive":
            app["category"] = "office"
            app["categoryLabel"] = CATEGORY_LABELS["office"]
        app["status"] = base
        app["tier"] = "Supported" if base == "ga" else "Preview"
        app["doc"] = f"botbook/src/07-user-interface/apps/{doc_name}"
        app["features"] = feats + PLATFORM_FEATURES
        catalog.append(app)

    order = ["chat", "drive", "browser", "docs", "sheet", "slides", "paper", "mail",
             "calendar", "tasks", "crm", "analytics", "vibe", "integrations"]
    catalog.sort(key=lambda a: (order.index(a["id"]) if a["id"] in order else 99,
                                a["category"], a["name"]))
    OUT.write_text(json.dumps({"generatedFrom": {
        "registry": "botserver/src/apps/registry",
        "docs": "botbook/src/07-user-interface/apps",
    }, "apps": catalog}, indent=1) + "\n")
    total = sum(len(a["features"]) for a in catalog)
    print(f"apps={len(catalog)} features={total}")
    for a in catalog:
        print(f"  {a['id']:13} {a['status']:9} features={len(a['features']):2}  {a['name']}")


if __name__ == "__main__":
    main()
