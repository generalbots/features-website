#!/usr/bin/env python3
"""Render the static features & parity site.

Inputs : data/site.json, data/competitor-sources.json, site/lang/*.json
Output : site/ (index.html, apps/<id>.html, methodology.html, sources.html)

No framework, no CDN, no build step at runtime. Every page is complete HTML so
it works from any static host and from the proxy container's file_server.
"""
from __future__ import annotations

import hashlib
import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DATA = json.loads((ROOT / "data/site.json").read_text())
SOURCES = json.loads((ROOT / "data/competitor-sources.json").read_text())
TODAY = DATA["updated"]
ORIGIN = "https://features.generalbots.org"
GB_REPO = "https://github.com/generalbots/generalbots"

def asset_ver(*names: str) -> str:
    h = hashlib.sha256()
    for name in names:
        h.update((SITE / "assets" / name).read_bytes())
    return h.hexdigest()[:10]


VER = asset_ver("styles.css", "app.js")

LANGS = [
    ("en", "English"),
    ("pt", "Português"),
    ("es", "Español"),
    ("fr", "Français"),
    ("de", "Deutsch"),
    ("it", "Italiano"),
    ("ja", "日本語"),
    ("zh-cn", "简体中文"),
    ("ko", "한국어"),
    ("ru", "Русский"),
]

E = html.escape
APPS = DATA["apps"]
BY_ID = {a["id"]: a for a in APPS}
TOTALS = DATA["totals"]


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def svg_icon(inner: str, cls: str = "") -> str:
    return (f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" '
            f'fill="none" stroke="currentColor" stroke-width="1.7" '
            f'stroke-linecap="round" stroke-linejoin="round">{inner}</svg>')


def state_label(s: str) -> str:
    return {"ga": "GA", "preview": "Preview", "deprecated": "Deprecated",
            "shipped": "Shipped", "partial": "Partial",
            "yes": "Yes", "no": "No",
            "advantage": "Advantage", "parity": "Parity", "gap": "Gap"}.get(s, s)


def state_pill(s: str) -> str:
    return f'<span class="state {esc(s)}">{esc(state_label(s))}</span>'


def cell_label(label: str, key: str = "") -> str:
    attr = f' data-i18n="{esc(key)}"' if key else ""
    return f'<span class="cell-label"{attr}>{E(label)}</span>'


def ico(s: str) -> str:
    ch = {"yes": "✓", "partial": "◐", "no": "—"}.get(s, "?")
    return f'<span class="ico {esc(s)}" title="{esc(state_label(s))}">{ch}</span>'


def lang_script(root: str) -> str:
    options = "".join(f'<option value="{c}">{E(n)}</option>' for c, n in LANGS)
    return f'''<div class="top-actions">
  <button class="control icon mobile-only" id="railToggle" aria-label="Filters" aria-expanded="false" title="Filters">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 6h16M7 12h10M10 18h4"/></svg>
  </button>
  <select class="control lang-select edition-select" id="editionSelect" aria-label="Product edition">
    <option value="standard">Standard</option>
    <option value="lite">Lite</option>
  </select>
  <select class="control lang-select" id="langSelect" aria-label="Language">{options}</select>
  <button class="control icon" id="themeToggle" aria-label="Switch theme" title="Switch theme">
    <svg class="i-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
    <svg class="i-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" style="display:none"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/></svg>
  </button>
  <a class="control gh-link" href="https://github.com/generalbots/features-website" target="_blank" rel="noopener">GitHub ↗</a>
</div>'''


def head(title: str, desc: str, root: str, path: str, extra: str = "") -> str:
    canonical = f"{ORIGIN}/{path}" if path else f"{ORIGIN}/"
    return f'''<!DOCTYPE html>
<html lang="en" data-theme="dark" data-root="{root}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#050505">
<meta name="color-scheme" content="dark light">
<link rel="icon" href="{root}assets/gb-favicon-v2.ico" sizes="any">
<link rel="icon" href="{root}assets/gb-favicon-v2.ico" type="image/png">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="General Bots">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{ORIGIN}/assets/og.png?v=1">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{ORIGIN}/assets/og.png?v=1">
<link rel="stylesheet" href="{root}assets/styles.css?v={VER}">
<noscript><style>html.i18n-pending body{{visibility:visible !important}}</style></noscript>
<script>
(function(){{try{{var t=localStorage.getItem('gbf-theme')||'dark';document.documentElement.dataset.theme=t==='light'?'light':(t==='system'&&window.matchMedia('(prefers-color-scheme: light)').matches?'light':'dark');var q=new URLSearchParams(location.search).get('lang');var l=q||localStorage.getItem('gbf-lang')||'en';var seg=location.pathname.split('/');for(var i=0;i<seg.length;i++){{if(['en','pt','es','fr','de','it','ja','zh-cn','ko','ru'].indexOf(seg[i])>=0){{if(!q)l=seg[i];break;}}}}document.documentElement.dataset.lang=l;if(l!=='en')document.documentElement.classList.add('i18n-pending');document.documentElement.lang=(l==='pt'?'pt-BR':(l==='zh-cn'?'zh-CN':(l==='ja'?'ja':(l==='ko'?'ko':l))));}}catch(e){{}}}})();
</script>
{extra}
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>'''


def topbar(root: str, page: str) -> str:
    def cur(p):
        return ' aria-current="page"' if page == p else ""
    return f'''<header class="topbar">
  <div class="topbar-inner">
    <a class="brand" href="{root}index.html" aria-label="General Bots Features home">
      <img src="{root}assets/gb-logo.png" alt="General Bots">
      <span class="slash">/</span>
      <span class="tag">Features</span>
    </a>
    <nav class="nav" aria-label="Main">
      <a href="{root}index.html"{cur("home")} data-i18n="nav.overview">Overview</a>
      <a href="{root}apps/index.html"{cur("apps")} data-i18n="nav.apps">All apps</a>
      <a href="{root}methodology.html"{cur("method")} data-i18n="nav.method">Methodology</a>
      <a href="{root}sources.html"{cur("sources")} data-i18n="nav.sources">Sources</a>
    </nav>
    {lang_script(root)}
  </div>
</header>'''


def footer(root: str) -> str:
    return f'''<footer class="footer">
  <div class="prism-line"></div>
  <div class="footer-inner">
    <div class="left">
      <img src="{root}assets/gb-logo.png" alt="General Bots">
      <span>Feature parity index · refreshed {E(TODAY)} · built in Brazil</span>
      <span class="tagline-it">Ogni app. Ogni capacità. Fianco a fianco.</span>
    </div>
    <div class="links">
      <a href="{root}methodology.html">Methodology</a>
      <a href="{root}sources.html">Competitor sources</a>
      <a href="https://generalbots.org" target="_blank" rel="noopener">generalbots.org</a>
      <a href="https://generalbots.org/privacy/" target="_blank" rel="noopener">Privacy</a>
      <a href="https://generalbots.org/terms/" target="_blank" rel="noopener">Terms</a>
      <a href="https://generalbots.org/magazine/" target="_blank" rel="noopener">Magazine</a>
      <a href="{GB_REPO}/blob/main/TRADEMARKS.md" target="_blank" rel="noopener">Trademarks</a>
      <a href="{GB_REPO}" target="_blank" rel="noopener">Source code (MIT)</a>
    </div>
  </div>
</footer>
<script>window.__GBF__ = {{root:{json.dumps(root)}, updated:{json.dumps(TODAY)}}};</script>
<script src="{root}assets/app.js?v={VER}" defer></script>
</body>
</html>'''


def translation_banner() -> str:
    return ('<div class="translation-banner" role="status">'
            '<span>🌐</span><span data-i18n="i18n.notice">Interface translated. '
            'Feature names and evidence are in English while the English edition is validated.</span>'
            '<button type="button" class="banner-close" data-close-banner '
            'aria-label="Dismiss translation notice" title="Dismiss">×</button>'
            '</div>')


def stat(num, label, cls="", key=""):
    return (f'<div class="stat {cls}"><div class="num">{E(str(num))}</div>'
            f'<div class="lbl" data-i18n="{key}">{E(label)}</div></div>')


def app_card(app: dict, root: str) -> str:
    s = app["stats"]
    total = max(s["total"], 1)
    color = app.get("color") or "#f28c28"
    return f'''<a class="app-card" href="{root}apps/{esc(app['id'])}.html"
   data-id="{esc(app['id'])}" data-name="{esc(app['name'].lower())}" data-cat="{esc(app['category'])}"
   data-state="{esc(app['status'])}" data-edition="{esc(app.get('edition','standard'))}" style="--app-color:{esc(color)}">
  <div class="app-card-top">
    <span class="app-icon">{svg_icon(app['icon'])}</span>
    <div>
      <h3>{E(app['name'])}</h3>
      <div class="cat">{E(app['categoryLabel'])}</div>
    </div>
  </div>
  <p>{E(app['description'])}</p>
  <div>
    <div class="meter" aria-hidden="true">
      <span class="a" style="width:{s['advantages']/total*100:.2f}%"></span>
      <span class="p" style="width:{s['parity']/total*100:.2f}%"></span>
      <span class="g" style="width:{s['gaps']/total*100:.2f}%"></span>
    </div>
    <div class="meta">
      <span class="badge {esc(app['status'])}"><span class="dot"></span>{E(state_label(app['status']))}</span>
      <span class="count"><span>{s['total']} <span data-i18n="app.capabilities">capabilities</span></span><span>{s['advantages']} adv</span></span>
    </div>
  </div>
</a>'''


def filters(include_apps=True, home=False) -> str:
    cats = DATA["categories"]
    cat_html = "".join(
        f'<label class="check"><input type="checkbox" name="cat" value="{esc(c["id"])}">'
        f'<span>{E(c["label"])}</span><span class="c" data-count="cat:{esc(c["id"])}"></span></label>'
        for c in cats)
    state_html = "".join(
        f'<label class="check"><input type="checkbox" name="appstate" value="{v}">'
        f'<span>{E(lbl)}</span><span class="c" data-count="appstate:{v}"></span></label>'
        for v, lbl in [("ga", "Supported"), ("preview", "Preview"), ("deprecated", "Deprecated")])
    pos_html = "".join(
        f'<label class="check"><input type="checkbox" name="pos" value="{v}">'
        f'<span>{E(lbl)}</span><span class="c" data-count="pos:{v}"></span></label>'
        for v, lbl in [("advantage", "Advantage"), ("parity", "Parity"), ("gap", "Gap"),
                       ("partial", "Partial / local-only")])
    tag_html = "".join(
        f'<label class="check"><input type="checkbox" name="tag" value="{v}">'
        f'<span>{E(lbl)}</span><span class="c" data-count="tag:{v}"></span></label>'
        for v, lbl in [("ai", "AI & agents"), ("enterprise", "Enterprise & security"),
                       ("interop", "Interoperability & files"), ("sovereignty", "Sovereignty"),
                       ("local", "Local / offline"), ("core", "Core workflow")])
    app_html = "".join(
        f'<label class="check"><input type="checkbox" name="app" value="{esc(a["id"])}">'
        f'<span>{E(a["name"])}</span><span class="c">{a["stats"]["total"]}</span></label>'
        for a in sorted(APPS, key=lambda x: x["name"].lower()))
    app_group = f'''<details class="filter-group" open>
      <summary>Apps</summary>
      <div class="filter-list app-filter-list">{app_html}</div>
    </details>''' if include_apps else ""
    focus = pane_focus("rail", "filters") if home else ""
    heading_id = ' id="filterHeading"' if home else ""
    return f'''<div class="rail-panel" id="railPanel">
  {pane_toggle("rail", "rail")}
  <div class="rail-heading"><h2{heading_id}>Filters</h2>{focus}</div>
  <div class="rail-content">
  <div class="search-wrap">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.2-3.2"/></svg>
    <input class="search-input" id="q" type="search" placeholder="Search capabilities, apps…" aria-label="Search capabilities and apps" data-i18n-placeholder="filters.search">
  </div>
  <details class="filter-group" open><summary data-i18n="filters.category">Category</summary><div class="filter-list">{cat_html}</div></details>
  <details class="filter-group" open><summary data-i18n="filters.state">General Bots state</summary><div class="filter-list">{state_html}</div></details>
  <details class="filter-group" open><summary data-i18n="filters.position">Position</summary><div class="filter-list">{pos_html}</div></details>
  <details class="filter-group"><summary data-i18n="filters.tag">Capability group</summary><div class="filter-list">{tag_html}</div></details>
  {app_group}
  <div class="rail-actions">
    <button class="btn" id="resetFilters" data-i18n="filters.reset">Reset filters</button>
  </div>
  <p class="rail-note" data-i18n="filters.note">Filters apply to the board. App cards follow category, state and search.</p>
  </div>
</div>'''


def row_payload(app, f):
    return {
        "a": app["id"], "an": app["name"], "c": app["category"], "cs": app["status"],
        "ed": app.get("edition", "standard"),
        "n": f["name"], "d": f["description"], "s": f["status"], "p": f["position"],
        "t": f.get("tag", "core"), "e": f.get("evidence", ""),
        "b": max(f["positions"]) if f.get("positions") else "no",
        "bn": app["competitors"][f["positions"].index(max(f["positions"]))]["name"] if f.get("positions") else "",
    }


def feature_table(rows_html: str, comps: list[dict] | None = None) -> str:
    if comps:
        comp_head = "".join(
            f'<th class="cell-center" scope="col"><span title="{esc(c["vendor"])}">{esc(c["name"])}</span></th>'
            for c in comps)
        comp_note = "<th class=\"cell-center\" scope=\"col\">Best of market</th>"
        min_width = 980
    else:
        comp_head = ""
        comp_note = ""
        min_width = 900
    return f'''<div class="table-wrap">
<table class="features" style="min-width:{min_width}px">
  <caption class="sr-only">General Bots capability comparison</caption>
  <thead><tr>
    <th scope="col" data-i18n="table.capability">Capability</th>
    <th scope="col" data-i18n="table.gb">General Bots</th>
    {comp_head or comp_note}
    <th scope="col" data-i18n="table.position">Position</th>
    <th scope="col" data-i18n="table.source">Source</th>
  </tr></thead>
  <tbody id="rows">{rows_html}</tbody>
</table>
</div>'''


def app_row(app: dict, f: dict, comps: list[dict] | None = None, show_app=True) -> str:
    color = app.get("color") or "#f28c28"
    appref = (f'<div class="appref"><span class="swatch" style="background:{esc(color)}"></span>'
              f'{E(app["name"])}</div>') if show_app else ""
    comp_cells = ""
    if comps:
        comp_cells = "".join(
            f'<td class="cell-center">{cell_label(c["name"])}{ico(s)}</td>'
            for c, s in zip(comps, f["positions"]))
    else:
        best = max(f["positions"]) if f.get("positions") else "no"
        comp_cells = f'<td class="cell-center">{cell_label("Best of market", "table.best")}<div class="ico-cell">{ico(best)}<span class="lbl">{E(next((c["name"] for c, s in zip(app["competitors"], f["positions"]) if s == best), ""))}</span></div></td>'
    src = f.get("evidence", "")
    ev = (f'<a class="evidence" href="{GB_REPO}/blob/main/{esc(src)}" target="_blank" rel="noopener" '
          f'title="{esc(src)}">source ↗</a>') if src else '<span class="evidence">—</span>'
    return f'''<tr data-app="{esc(app['id'])}" data-edition="{esc(app.get('edition','standard'))}" data-pos="{esc(f['position'])}" data-state="{esc(f['status'])}" data-tag="{esc(f.get('tag','core'))}" data-cat="{esc(app['category'])}" data-appstate="{esc(app['status'])}">
  <td class="cap">{appref}<div class="name">{E(f['name'])}</div><div class="desc">{E(f['description'])}</div></td>
  <td>{cell_label("General Bots", "table.gb")}{state_pill(f['status'])}</td>
  {comp_cells}
  <td>{cell_label("Position", "table.position")}{state_pill(f['position'])}</td>
  <td>{cell_label("Source", "table.source")}{ev}</td>
</tr>'''


def workspace_switch(app_view: bool = False) -> str:
    cards_key = "app.lineup" if app_view else "section.apps"
    cards_label = "Line-up" if app_view else "Pick an app"
    table_key = "app.capabilityTable" if app_view else "section.board"
    table_label = "Capability table" if app_view else "General board"
    return f'''<div class="workspace-switch" role="group" aria-label="Choose panel" hidden>
  <button type="button" data-workspace-view="cards" aria-controls="paneCards" aria-pressed="false" data-i18n="{cards_key}">{cards_label}</button>
  <button type="button" data-workspace-view="table" aria-controls="paneTable" aria-pressed="true" data-i18n="{table_key}">{table_label}</button>
</div>'''


def app_page(app: dict, idx: int) -> str:
    root = "../"
    prev_app = APPS[(idx - 1) % len(APPS)]
    next_app = APPS[(idx + 1) % len(APPS)]
    s = app["stats"]
    total = max(s["total"], 1)
    comps = app["competitors"]
    rows = "".join(app_row(app, f, comps=comps, show_app=False) for f in app["features"])
    # competitor score: count of rows where this competitor is yes
    scores = []
    for i, c in enumerate(comps):
        yes = sum(1 for f in app["features"] if f["positions"][i] == "yes")
        part = sum(1 for f in app["features"] if f["positions"][i] == "partial")
        scores.append((yes, part))
    who = [f'''<div class="who gb">
      <div class="top"><span class="mark">GB</span><div><div class="nm">General Bots</div><div class="vd">This edition</div></div></div>
      <div class="type">Open-source · self-hosted</div>
      <div class="bar"><span class="a" style="width:{s['advantages']/total*100:.1f}%"></span><span class="p" style="width:{s['parity']/total*100:.1f}%"></span><span class="g" style="width:{s['gaps']/total*100:.1f}%"></span></div>
      <div class="sub"><span>{s['advantages']} advantages</span><span>{s['parity']} at parity</span></div>
    </div>''']
    for i, c in enumerate(comps):
        yes, part = scores[i]
        src = SOURCES["sources"].get(c["id"], {})
        link = (f'<a href="{esc(c["site"])}" target="_blank" rel="noopener nofollow">'
                f'official page ↗</a>')
        who.append(f'''<div class="who">
      <div class="top"><span class="mark">{E(c['mark'])}</span><div><div class="nm">{E(c['name'])}</div><div class="vd">{E(c['vendor'])}</div></div></div>
      <div class="type">{E(c['type'])}</div>
      <div class="bar"><span class="p" style="width:{yes/total*100:.1f}%"></span><span class="g" style="width:{part/total*100:.1f}%"></span></div>
      <div class="sub"><span>{yes} matched</span><span>{part} partial</span></div>
      <div class="sub" style="margin-top:4px">{link}</div>
    </div>''')
    json_rows = json.dumps([{"n": f["name"], "d": f["description"], "s": f["status"],
                             "p": f["position"], "t": f.get("tag", "core"),
                             "e": f.get("evidence", ""), "ps": f["positions"]}
                            for f in app["features"]])
    extra = f'''<script>window.__APP__ = {{id:{json.dumps(app['id'])}, name:{json.dumps(app['name'])}, competitors:{json.dumps([c['name'] for c in comps])}, rows:{json_rows}}};</script>'''
    return head(f"{app['name']} — feature parity · General Bots",
                f"{app['name']}: {app['description']} Compare {s['total']} documented capabilities with {', '.join(c['name'] for c in comps)}.",
                root, f"apps/{app['id']}.html", extra) + topbar(root, "apps") + f'''
<main class="shell" id="main">
  <div class="rail" id="rail">{translation_banner()}
    {filters(include_apps=False).replace('data-i18n="filters.note"', 'data-i18n="filters.noteApp"')}
  </div>
  <div class="main">
    <div class="breadcrumb"><a href="../index.html">Overview</a><span class="sep">/</span><a href="index.html">Apps</a><span class="sep">/</span><span>{E(app['name'])}</span></div>
    <section class="hero">
      <div class="app-hero">
        <div>
          <p class="eyebrow"><span class="dot"></span><span>{E(app['categoryLabel'])} · {E(state_label(app['status']))}</span></p>
          <h1><span class="app-icon" style="--app-color:{esc(app.get('color','#f28c28'))};display:inline-grid;vertical-align:-4px;margin-right:12px;width:52px;height:52px">{svg_icon(app['icon'])}</span>{E(app['name'])}</h1>
          <p class="app-lede">{E(app['description'])}</p>
          <div class="app-meta">
            <span class="badge {esc(app['status'])}"><span class="dot"></span>{E(state_label(app['status']))}</span>
            <span class="badge" title="Product edition">{E(app.get('edition','standard').title())} edition</span>
            <span class="badge">{s['total']} <span data-i18n="app.capabilities">capabilities</span></span>
            <span class="badge">{len(comps)} <span data-i18n="app.competitors">competitors</span></span>
            <span class="badge" title="Documented in the General Bots source tree" data-i18n="app.sourceBacked">source-backed</span>
          </div>
        </div>
        <div class="app-side">
          <div class="score-card"><div class="k" data-i18n="app.parityPicture">Parity picture</div><div class="v">{s['advantages']} <span style="color:var(--accent-text)" data-i18n="app.adv">advantage</span> · {s['parity']} <span data-i18n="app.parityWord">parity</span></div>
            <div class="s">{s['gaps']} <span data-i18n="app.gapWord">gaps</span> · {s['partial']} <span data-i18n="app.partialWord">partial / local-only</span></div></div>
          <div class="score-card"><div class="k" data-i18n="app.comparedWith">Compared with</div><div class="v" style="font-size:15px;line-height:1.5">{E(' · '.join(c['name'] for c in comps))}</div>
            <div class="s">Best products for this kind of app, based on publicly documented capability.</div></div>
        </div>
      </div>
    </section>

    {workspace_switch(app_view=True)}
    <section class="workspace workspace-app" aria-label="Line-up and capability table">
      <div class="pane pane-cards" id="paneCards">
        <div class="pane-head">
          <div><h2 data-i18n="app.lineup">Line-up</h2><span class="hint">General Bots and the best product in this category</span></div>
        </div>
        {pane_toggle("cards", "paneCards")}
        <div class="pane-body"><div class="lineup">{''.join(who)}</div></div>
      </div>
      <div class="pane pane-table" id="paneTable">
        <div class="pane-head">
          <div><h2 data-i18n="app.capabilityTable">Capability table</h2><span class="hint">{s['total']} <span data-i18n="app.documentedRows">documented rows</span></span></div>
        </div>
        {pane_toggle("table", "paneTable")}
        <div class="pane-body">
    <div class="toolbar" style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:12px">
      <div class="seg" role="group" aria-label="Filter by position">
        <button data-pos-filter="all" aria-pressed="true" data-i18n="filter.all">All</button>
        <button data-pos-filter="advantage" aria-pressed="false" data-i18n="filter.advantage">Advantage</button>
        <button data-pos-filter="parity" aria-pressed="false" data-i18n="filter.parity">Parity</button>
        <button data-pos-filter="gap" aria-pressed="false" data-i18n="filter.gap">Gap</button>
        <button data-pos-filter="partial" aria-pressed="false" data-i18n="filter.partial">Partial</button>
      </div>
      <div class="search-wrap" style="max-width:280px;flex:1"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.2-3.2"/></svg><input class="search-input" id="appQ" type="search" placeholder="Filter this app…" aria-label="Filter this app" data-i18n-placeholder="app.filterPlaceholder"></div>
      <span class="result-count" id="appCount">{s['total']} shown</span>
    </div>
    {feature_table(rows, comps=comps)}
    <div class="legend">
      <span class="it">{ico('yes')} included</span>
      <span class="it">{ico('partial')} limited by plan, region, storage or setup</span>
      <span class="it">{ico('no')} not part of the standard offering</span>
      <span class="it">{state_pill('advantage')} General Bots does more</span>
      <span class="it">{state_pill('parity')} matches the best</span>
      <span class="it">{state_pill('gap')} best product does more</span>
    </div>
    <div class="note"><strong data-i18n="app.howToRead">How to read this.</strong> General Bots rows are documented capabilities from the source tree (evidence link on every row). Competitor rows reflect publicly documented product capability at product level, not every plan, add-on or region; they were checked on {E(TODAY)}. {E(app['name'])} is marked {E(state_label(app['status']))} in the General Bots support matrix. <a href="../methodology.html" data-i18n="app.readMethod">Read the methodology</a>.</div>
        </div>
      </div>
    </section>
    <nav class="pager" aria-label="App navigation">
      <a href="{esc(prev_app['id'])}.html"><div class="dir" data-i18n="app.prev">← Previous app</div><div class="nm">{E(prev_app['name'])}</div></a>
      <a class="next" href="{esc(next_app['id'])}.html"><div class="dir" data-i18n="app.next">Next app →</div><div class="nm">{E(next_app['name'])}</div></a>
    </nav>
  </div>
</main>''' + footer(root)


def pane_toggle(key: str, target: str) -> str:
    panel = {"rail": "filters", "cards": "app panel", "table": "capability table"}[key]
    return (f'<button class="pane-toggle" type="button" data-pane-toggle="{key}" '
            f'data-panel-label="{panel}" aria-expanded="true" aria-controls="{target}" '
            f'aria-label="Collapse {panel}" title="Collapse {panel}">'
            '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            '<path d="m15 18-6-6 6-6"/></svg>'
            f'<span class="sr-only">Collapse {panel}</span></button>')


def pane_focus(key: str, label: str) -> str:
    expand = svg_icon('<path d="M9 4H4v5m11-5h5v5M4 15v5h5m11-5v5h-5"/>')
    restore = svg_icon('<path d="M4 9h5V4m11 5h-5V4M9 20v-5H4m11 5v-5h5"/>')
    controls = 'aria-controls="paneTable" aria-expanded="false" ' if key == "table" else ''
    return (f'<button class="pane-focus" type="button" data-pane-focus="{key}" {controls}'
            f'data-panel-label="{label}" aria-label="Maximize {label}" '
            f'title="Maximize {label}" hidden><span>{expand}</span><span>{restore}</span></button>')


def index_page() -> str:
    root = ""
    cards = "".join(app_card(a, root) for a in APPS)
    rows = []
    for a in APPS:
        for f in a["features"]:
            rows.append(app_row(a, f, show_app=True))
    payload = json.dumps([row_payload(a, f) for a in APPS for f in a["features"]],
                         separators=(",", ":"))
    extra = f'<script>window.__ROWS__={payload};</script>'
    adv, par, gap = TOTALS["advantages"], TOTALS["parity"], TOTALS["gaps"]
    return head("General Bots — features & parity, app by app",
                f"A living map of {TOTALS['apps']} General Bots apps and {TOTALS['features']} documented capabilities, compared with the best product in each category. Source-backed, self-hosted, open source.",
                root, "", extra) + topbar(root, "home") + f'''
<main class="shell feature-home" id="main">
    <section class="hero">
      <p class="eyebrow"><span class="dot"></span>Feature parity · GB7 · refreshed {E(TODAY)}</p>
      <h1>Every app. Every capability. <span class="prism-text">Side by side.</span></h1>
      <p class="lede">A living map of the General Bots suite: what each app does today, what the best product in that category does, and exactly where the parity stands. Every General Bots row links to the source that proves it.</p>
      <div class="hero-actions">
        <a class="btn primary" href="#board">Explore the board</a>
        <a class="btn" href="apps/index.html">Browse all {TOTALS['apps']} apps</a>
        <a class="btn" href="methodology.html">How we compare</a>
      </div>
      <div class="stats">
        {stat(TOTALS['apps'], 'Apps mapped', '', 'stats.apps')}
        {stat(f"{TOTALS['features']:,}", 'Capability rows', '', 'stats.features')}
        {stat(adv, 'Advantages', 'adv', 'stats.advantages')}
        {stat(gap, 'Open gaps', 'gap', 'stats.gaps')}
      </div>
    </section>

    <aside class="rail" id="rail" aria-labelledby="filterHeading">{translation_banner()}{filters(home=True)}</aside>
    <div class="main">
    <section class="workspace" aria-label="Apps and capability board">
      <div class="pane pane-cards" id="paneCards">
        <div class="pane-head">
          <div><h2 id="appsHeading" data-i18n="section.apps">Pick an app</h2><span class="hint" data-i18n="section.appsHint">Each app gets its own competitor line-up and table</span></div>
          {pane_focus("cards", "app tiles")}
        </div>
        {pane_toggle("cards", "paneCards")}
        <div class="pane-body"><div class="app-grid" id="appGrid">{cards}</div>
          <p class="empty" id="emptyApps" hidden>No apps match these filters.</p></div>
      </div>
      <div class="pane pane-table" id="paneTable">
        <div class="pane-head">
          <div><h2 id="board" data-i18n="section.board">General board</h2><span class="hint"><span id="resultTotal">{len(rows):,}</span> rows across every app</span></div>
          <a class="btn compact-apps" href="apps/index.html" data-i18n="section.apps">Pick an app</a>
          {pane_focus("table", "comparison table")}
        </div>
        <div class="pane-body">
    <div class="table-toolbar">
      <div class="seg" role="group" aria-label="Filter by position">
        <button data-pos-filter="all" aria-pressed="true" data-i18n="filter.all">All</button>
        <button data-pos-filter="advantage" aria-pressed="false" data-i18n="filter.advantage">Advantage</button>
        <button data-pos-filter="parity" aria-pressed="false" data-i18n="filter.parity">Parity</button>
        <button data-pos-filter="gap" aria-pressed="false" data-i18n="filter.gap">Gap</button>
      </div>
      <span class="result-count" id="resultCount" role="status">Showing {min(60, len(rows))} of {len(rows)}</span>
    </div>
    <div class="table-wrap" id="boardWrap" tabindex="0" role="region" aria-labelledby="board">
      <table class="features">
        <caption class="sr-only">General board: every documented capability and its parity position</caption>
        <thead><tr>
          <th scope="col" data-i18n="table.capability">Capability</th>
          <th scope="col" data-i18n="table.gb">General Bots</th>
          <th scope="col" class="cell-center" data-i18n="table.best">Best of market</th>
          <th scope="col" data-i18n="table.position">Position</th>
          <th scope="col" data-i18n="table.source">Source</th>
        </tr></thead>
        <tbody id="rows">{''.join(rows[:60])}</tbody>
      </table>
      <div class="more-wrap"><button class="btn" id="moreRows" data-i18n="table.more">Show more capabilities</button></div>
    </div>
    <div class="empty" id="emptyState" hidden><strong>No capabilities match these filters.</strong>Try clearing one filter group or the search box.</div>
    <div class="note"><strong>What “best of market” means.</strong> For each app we pick the strongest products for that specific kind of work — an assistant for chat, an office suite for documents, a vertical SaaS for CRM — and compare the capability, not the marketing. <a href="methodology.html">Methodology, sources and limitations</a>. Competitor names are trademarks of their owners and are used only for factual comparison.</div>
        </div>
      </div>
    </section>
  </div>
  <dialog class="panel-dialog"></dialog>
</main>''' + footer(root)


def apps_index_page() -> str:
    root = "../"
    cards = "".join(app_card(a, root) for a in APPS)
    by_cat = []
    for c in DATA["categories"]:
        subset = [a for a in APPS if a["category"] == c["id"]]
        by_cat.append(f'<div class="section-head"><h2>{E(c["label"])}</h2><span class="hint">{len(subset)} apps</span><span class="line"></span></div>')
        by_cat.append('<div class="app-grid wide">' + "".join(app_card(a, root) for a in subset) + '</div>')
    return head("All apps — General Bots feature parity",
                f"All {TOTALS['apps']} General Bots apps mapped capability by capability, with the best competitor in each category.",
                root, "apps/index.html") + topbar(root, "apps") + f'''
<main class="shell" id="main">
  <aside class="rail" id="rail" aria-label="Filters">{translation_banner()}{filters(include_apps=False)}</aside>
  <div class="main">
    <section class="hero">
      <p class="eyebrow"><span class="dot"></span>{TOTALS['apps']} apps · {TOTALS['features']} capabilities</p>
      <h1>One suite.<br><span class="prism-text">Every kind of work.</span></h1>
      <p class="lede">Browse the whole General Bots product surface. Each card opens a source-backed capability table with the strongest competitors for that app's category.</p>
      <div class="hero-actions"><a class="btn primary" href="../index.html#board">Open the general board</a><a class="btn" href="../methodology.html">Methodology</a></div>
    </section>
    {''.join(by_cat)}
  </div>
</main>''' + footer(root)


def methodology_page() -> str:
    root = ""
    reach = SOURCES["reachable"]
    total = SOURCES["total"]
    return head("Methodology — how the parity tables are built · General Bots",
                "How General Bots builds its feature parity tables: source extraction, app registry, competitor selection, status definitions, limitations and trademark policy.",
                root, "methodology.html") + topbar(root, "method") + f'''
<main class="shell" id="main">
  <aside class="rail" id="rail" aria-label="On this page">{translation_banner()}
    <div class="rail-panel">
      <div class="filter-group" style="border-top:0;margin-top:0;padding-top:0"><summary>On this page</summary>
        <div class="filter-list">
          <a class="check" href="#sources">Data sources</a>
          <a class="check" href="#statuses">Status definitions</a>
          <a class="check" href="#competitors">Choosing competitors</a>
          <a class="check" href="#limits">Limits & accuracy</a>
          <a class="check" href="#legal">Copyright & trademarks</a>
          <a class="check" href="#i18n">Languages</a>
          <a class="check" href="#design">Design system</a>
          <a class="check" href="#update">Updating the site</a>
        </div>
      </div>
    </div>
  </aside>
  <div class="main prose">
    <div class="breadcrumb"><a href="index.html">Overview</a><span class="sep">/</span><span>Methodology</span></div>
    <section class="hero">
      <p class="eyebrow"><span class="dot"></span>Methodology</p>
      <h1><span data-i18n="method.titleA">Claims with a</span> <span class="prism-text" data-i18n="method.titleB">source line.</span></h1>
      <p class="lede">This site is a parity map, not a scoreboard built from marketing pages. General Bots capabilities are extracted from the product's own registry and documentation; competitor capabilities are a conservative reading of their public product pages, checked on {E(TODAY)}.</p>
    </section>

    <h2 id="sources">1. Data sources</h2>
    <p>Every General Bots row points at one of these authorities in the open-source repository:</p>
    <ul>
      <li><strong>App registry</strong> — <code>botserver/src/apps/registry/entries.rs</code> and <code>entries_extra.rs</code> define the app id, title, category, description and icon. This is the same catalog the product serves at <code>/api/apps/catalog</code>.</li>
      <li><strong>Per-app documentation</strong> — <code>botbook/src/07-user-interface/apps/*.md</code> documents the shipped surface, including explicit “local only / not implemented” notes. Those notes are surfaced as <em>Partial</em> rather than counted as shipped.</li>
      <li><strong>Support matrix</strong> — <code>botbook/src/07-user-interface/app-support-matrix.md</code> and <code>botserver/.product</code> decide whether an app is <em>Supported</em> or <em>Preview</em>. App tier is shown separately from capability state.</li>
    </ul>
    <p>The extraction is reproducible: <code>python3 scripts/extract_catalog.py</code> reads the repository and writes <code>data/catalog.json</code>; <code>scripts/build_data.py</code> adds competitors and positions; <code>scripts/build_site.py</code> renders the static pages. No feature text is hand-typed into a table.</p>

    <h2 id="statuses">2. Status definitions</h2>
    <div class="card-grid">
      <div class="mini-card"><div class="k">General Bots</div><div class="v">Supported / Preview</div><p>The app tier from the support matrix. Preview apps ship but are outside the support SLA and may sit behind Preview mode.</p></div>
      <div class="mini-card"><div class="k">Capability</div><div class="v">Shipped / Partial</div><p>Shipped means documented as working in the current tree. Partial means the docs call it local-only, experimental, or not implemented on the server.</p></div>
      <div class="mini-card"><div class="k">Position</div><div class="v">Advantage / Parity / Gap</div><p>Advantage: General Bots ships it and the best competitor does not fully. Parity: both ship it. Gap: the best competitor ships it and General Bots is partial or absent.</p></div>
    </div>
    <p>Competitor cells use three values: <strong>Yes</strong> (part of the standard current offering), <strong>Partial</strong> (limited by plan, region, connected storage, setup or add-on), and <strong>No</strong> (not part of the standard offering). We deliberately avoid “No” where the vendor documents an add-on; those rows become <em>Partial</em>.</p>

    <h2 id="competitors">3. Choosing the competitor line-up</h2>
    <p>There is no single “best AI product”. The right reference changes with the job, so each app gets the strongest products <em>for that kind of app</em>:</p>
    <ul>
      <li><strong>Assistants</strong> — chat, browser, research, memory: ChatGPT, Claude, Gemini, Perplexity.</li>
      <li><strong>Office suites</strong> — docs, sheets, slides, drive, mail: Google Workspace, Microsoft 365, Notion, Dropbox.</li>
      <li><strong>Vertical SaaS</strong> — CRM, billing, HR, KYC, support: Salesforce, HubSpot, QuickBooks, Workday, Zendesk, Onfido.</li>
      <li><strong>Developer tools</strong> — Vibe, editor, terminal, deploy: Cursor, Replit, VS Code, Vercel.</li>
      <li><strong>Open source</strong> — where self-hosting is the point: n8n, Grafana, Supabase, Moodle, Frigate.</li>
    </ul>
    <p><a href="sources.html">The sources page</a> lists every vendor page used, its HTTP check result and the page title recorded on {E(TODAY)}. {reach} of {total} pages answered an automated check; blocked pages are still linked and were read manually where possible.</p>

    <h2 id="limits">4. Limits and accuracy</h2>
    <blockquote>Plans, regions and bundles change constantly. Treat competitor cells as a starting point for a sales conversation, not a contractual statement about another vendor.</blockquote>
    <ul>
      <li>General Bots rows are code-backed but the product moves: re-run the extractor before publishing a new edition.</li>
      <li>Competitor rows are product-level, not a hands-on test of every tier. A “Partial” can mean an enterprise add-on, a regional limit or a connected-storage requirement.</li>
      <li>Feature names are normalized for comparison. Two products can use the same word for different depth; the description states what General Bots means.</li>
      <li>Preview apps are shown with their tier so a customer never mistakes a preview surface for an SLA-covered one.</li>
    </ul>

    <h2 id="legal">5. Copyright and trademarks</h2>
    <p>This site reproduces no competitor copy, screenshots, logos or marketing text. Competitor names and product names are trademarks of their respective owners and are used nominatively, only to identify the product being compared. Descriptions are original summaries written for this site. General Bots itself is open source under the MIT license; the feature data is generated from that repository.</p>

    <h2 id="i18n">6. Languages</h2>
    <p>Every page is available in ten languages: English, Portuguese, Spanish, French, German, Italian, Japanese, Simplified Chinese, Korean and Russian. The English edition is the source of truth: non-English pages are machine-translated from it and cached per locale, while technical names, product names and evidence links are preserved. Review the English wording when a translation matters commercially. The language switcher is in the header and the choice is remembered.</p>

    <h2 id="design">7. Design system</h2>
    <p>The surface follows <code>DESIGN-SYSTEM.md</code> from the General Bots repository: the <code>--id-*</code> token language (orange accent <code>#F28C28</code>, 4px spacing scale, 12/20px radii, shared shadows, motion and focus ring), Fira Sans headings and Inter body text. The near-black paper, glass panels and prism edge follow generalbots.org. Light mode uses the design system's paper tone (<code>#FFF8F2</code>), not a generic white.</p>

    <h2 id="update">8. Updating the site</h2>
    <p>From a checkout of <code>generalbots/generalbots</code> and this repository:</p>
    <pre style="overflow:auto;padding:14px;border:1px solid var(--line);border-radius:12px;background:var(--fill);color:var(--text);font:12px/1.7 var(--font-mono)">python3 scripts/extract_catalog.py
python3 scripts/build_data.py
python3 scripts/build_site.py
python3 scripts/check_sources.py   # refresh the vendor source checks</pre>
    <p>Then publish <code>site/</code> to the static host. The production copy lives at <code>/opt/gbo/data/websites/sites.pragmatismo.com.br/gb7features</code> in the proxy container. The <a href="archive/2026-11-30.html">30 November 2026 edition</a> is kept for comparison, and the repository carries it in <code>archive/</code>.</p>
  </div>
</main>''' + footer(root)


def sources_page() -> str:
    root = ""
    rows = []
    for cid, c in sorted(DATA["competitors"].items(), key=lambda kv: (kv[1]["name"].lower())):
        src = SOURCES["sources"].get(cid, {})
        ok = src.get("ok")
        badge = ('<span class="badge ga"><span class="dot"></span>Reachable</span>' if ok else
                 '<span class="badge preview"><span class="dot"></span>Blocked</span>')
        title = src.get("title") or "—"
        rows.append(f'''<tr>
  <td class="cap"><span class="mark" style="display:inline-grid;place-items:center;width:28px;height:28px;border-radius:8px;border:1px solid var(--line);background:var(--fill);font:700 11px/1 var(--font-head);color:var(--ink);vertical-align:middle;margin-right:8px">{E(c['mark'])}</span><strong style="color:var(--ink)">{E(c['name'])}</strong><div class="desc" style="color:var(--faint);font-size:11px">{E(c['vendor'])} · {E(c['type'])}</div></td>
  <td>{cell_label("Official page")}<a class="source-url" href="{esc(c['site'])}" target="_blank" rel="noopener nofollow">{E(c['site'].replace('https://',''))} ↗</a></td>
  <td>{cell_label("Page title at check time")}<span style="color:var(--muted);font-size:12px">{E(title)}</span></td>
  <td>{cell_label("Check")}{badge}</td>
</tr>''')
    return head("Competitor sources — General Bots parity index",
                f"Official product pages for each competitor column, checked on {TODAY}.",
                root, "sources.html") + topbar(root, "sources") + f'''
<main class="shell" id="main">
  <aside class="rail" id="rail" aria-label="About this page">{translation_banner()}
    <div class="rail-panel"><div class="filter-group" style="border-top:0;margin-top:0;padding-top:0"><summary>Sources</summary>
      <div class="filter-list"><a class="check" href="methodology.html">Methodology</a><a class="check" href="index.html#board">General board</a><a class="check" href="apps/index.html">All apps</a></div>
      <p class="rail-note">{SOURCES['reachable']} of {SOURCES['total']} vendor pages answered an automated HTTP check on {E(TODAY)}. “Blocked” means the vendor’s bot protection refused the automated request; the page is still the official product reference and is linked as such.</p>
    </div></div>
  </aside>
  <div class="main">
    <section class="hero">
      <p class="eyebrow"><span class="dot"></span>Evidence · {SOURCES['reachable']}/{SOURCES['total']} reachable</p>
      <h1><span data-i18n="sources.titleA">Every column has a</span> <span class="prism-text" data-i18n="sources.titleB">receipt.</span></h1>
    </section>
    <div class="table-wrap">
      <table class="features" style="min-width:820px">
        <caption class="sr-only">Competitor product sources</caption>
        <thead><tr><th scope="col">Product</th><th scope="col">Official page</th><th scope="col">Page title at check time</th><th scope="col">Check</th></tr></thead>
        <tbody>{''.join(rows)}</tbody>
      </table>
    </div>
    <div class="note"><strong>Note.</strong> A product-level source confirms the vendor and the category, not every individual cell. Capability cells are a conservative reading of publicly documented features; see <a href="methodology.html#limits">limits and accuracy</a>.</div>
  </div>
</main>''' + footer(root)


def not_found() -> str:
    root = ""
    return head("Not found — General Bots features", "The requested page does not exist.", root, "404.html") + topbar(root, "") + f'''
<main class="shell" id="main"><div class="main" style="grid-column:1/-1;text-align:center;padding:80px 0">
<p class="eyebrow" style="justify-content:center"><span class="dot"></span>404</p>
<h1 style="max-width:none">That page is <span class="prism-text">not in the suite.</span></h1>
<p class="lede" style="margin:18px auto">Try the overview, the app index, or the general board.</p>
<div class="hero-actions" style="justify-content:center"><a class="btn primary" href="index.html">Overview</a><a class="btn" href="apps/index.html">All apps</a></div>
</div></main>''' + footer(root)


def locale_redirect(url: str, code: str) -> str:
    return ('<!DOCTYPE html>\n<html lang="' + code + '">\n<head>\n'
            '<meta charset="utf-8">\n<meta name="robots" content="noindex">\n'
            '<meta http-equiv="refresh" content="0; url=' + url + '">\n'
            '<link rel="canonical" href="' + ORIGIN + '/?lang=' + code + '">\n'
            '<title>General Bots features</title>\n'
            '<script>location.replace(' + json.dumps(url) + ')</script>\n'
            '</head>\n<body><p>Redirecting to <a href="' + url + '">' + url +
            '</a>…</p></body>\n</html>\n')


def main():
    # clean generated html only, keep assets/lang
    for p in SITE.glob("*.html"):
        p.unlink()
    for p in (SITE / "apps").glob("*.html"):
        p.unlink()
    (SITE / "apps").mkdir(exist_ok=True)
    (SITE / "index.html").write_text(index_page())
    (SITE / "apps/index.html").write_text(apps_index_page())
    (SITE / "methodology.html").write_text(methodology_page())
    (SITE / "sources.html").write_text(sources_page())
    (SITE / "404.html").write_text(not_found())
    for i, app in enumerate(APPS):
        (SITE / "apps" / f"{app['id']}.html").write_text(app_page(app, i))
    # Full-content translation dictionaries (English is the source pages).
    i18n = SITE / "i18n"
    i18n.mkdir(exist_ok=True)
    for src in (ROOT / "data" / "i18n").glob("content-*.json"):
        shutil.copyfile(src, i18n / src.name)
    # Language-prefixed entry points. Production redirects these in Caddy;
    # these files make /pt/, /pt/apps/chat.html, ... work on GitHub Pages and
    # any plain static host too.
    for code, _label in LANGS:
        d = SITE / code
        if d.exists():
            shutil.rmtree(d)
        (d / "apps").mkdir(parents=True)
        (d / "index.html").write_text(locale_redirect(f"../?lang={code}", code))
        for page in ("methodology.html", "sources.html"):
            (d / page).write_text(locale_redirect(f"../{page}?lang={code}", code))
        (d / "apps" / "index.html").write_text(
            locale_redirect(f"../../apps/index.html?lang={code}", code))
        for app in APPS:
            (d / "apps" / f"{app['id']}.html").write_text(
                locale_redirect(f"../../apps/{app['id']}.html?lang={code}", code))
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, pri in [("", "1.0"), ("apps/", "0.9"), ("methodology.html", "0.8"),
                      ("sources.html", "0.6")]:
        sitemap.append(f"<url><loc>{ORIGIN}/{path}</loc><changefreq>weekly</changefreq>"
                       f"<priority>{pri}</priority></url>")
    for a in APPS:
        sitemap.append(f"<url><loc>{ORIGIN}/apps/{a['id']}.html</loc>"
                       f"<changefreq>weekly</changefreq><priority>0.7</priority></url>")
    sitemap.append("</urlset>")
    (SITE / "sitemap.xml").write_text("\n".join(sitemap) + "\n")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {ORIGIN}/sitemap.xml\n")
    total_bytes = sum(p.stat().st_size for p in SITE.rglob("*") if p.is_file())
    print(f"pages={len(APPS)+5} files={sum(1 for p in SITE.rglob('*') if p.is_file())} "
          f"bytes={total_bytes:,}")


if __name__ == "__main__":
    main()
