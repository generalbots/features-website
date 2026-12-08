/* General Bots — features & parity. No dependencies. */
(() => {
  "use strict";

  const root = (window.__GBF__ && window.__GBF__.root) || "";
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  const GB_REPO = "https://github.com/generalbots/generalbots/blob/main/";

  /* ---------------- theme ---------------- */
  const themeBtn = $("#themeToggle");
  function paintTheme() {
    const t = document.documentElement.dataset.theme === "light" ? "light" : "dark";
    if (themeBtn) {
      $(".i-sun", themeBtn).style.display = t === "light" ? "none" : "block";
      $(".i-moon", themeBtn).style.display = t === "light" ? "block" : "none";
      themeBtn.setAttribute("aria-label", t === "light" ? "Switch to dark theme" : "Switch to light theme");
    }
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", t === "light" ? "#fff8f2" : "#050505");
  }
  paintTheme();
  themeBtn?.addEventListener("click", () => {
    const next = document.documentElement.dataset.theme === "light" ? "dark" : "light";
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem("gbf-theme", next); } catch (_) {}
    paintTheme();
  });

  /* ---------------- language ---------------- */
  const langSel = $("#langSelect");
  const LANGS = ["en", "pt", "es", "fr", "de", "it", "ja", "zh-cn", "ko", "ru"];
  let catalog = {};
  let content = {};
  let langSeq = 0;
  const textOriginals = new WeakMap();
  const textLast = new WeakMap();
  const attrOriginals = new WeakMap();
  const EN = {
    "nav.overview": "Overview", "nav.apps": "All apps", "nav.method": "Methodology",
    "filters.search": "Search capabilities, apps…", "filters.category": "Category",
    "filters.state": "General Bots state", "filters.position": "Position",
    "filters.tag": "Capability group", "filters.apps": "Apps",
    "filters.reset": "Reset filters",
    "filters.note": "Filters apply to the board. App cards follow category, state and search.",
    "filters.noteApp": "Filters apply to this app's capability table.",
    "app.lineup": "Line-up",
    "app.capabilityTable": "Capability table",
    "app.parityPicture": "Parity picture",
    "app.comparedWith": "Compared with",
    "app.documentedRows": "documented rows",
    "app.howToRead": "How to read this.",
    "app.readMethod": "Read the methodology",
    "app.filterPlaceholder": "Filter this app\u2026",
    "filter.partial": "Partial",
    "app.prev": "\u2190 Previous app",
    "app.next": "Next app \u2192",
    "app.adv": "advantage",
    "app.parityWord": "parity",
    "app.gapWord": "gaps",
    "app.partialWord": "partial / local-only",
    "app.capabilities": "capabilities",
    "app.competitors": "competitors",
    "app.sourceBacked": "source-backed",
    "table.showing": "Showing",
    "table.of": "of",
    "home.rowsAcross": "rows across every app",
    "app.shown": "shown",
    "table.capability": "Capability", "table.gb": "General Bots", "table.app": "App",
    "table.best": "Best of market", "table.position": "Position", "table.source": "Source",
    "table.more": "Show more capabilities",
    "filter.all": "All", "filter.advantage": "Advantage", "filter.parity": "Parity",
    "filter.gap": "Gap",
    "stats.apps": "Apps mapped", "stats.features": "Capability rows",
    "stats.advantages": "Advantages", "stats.gaps": "Open gaps",
    "section.apps": "Pick an app", "section.appsHint": "Each app gets its own competitor line-up and table",
    "section.board": "General board",
    "i18n.notice": "Machine-translated edition. The English page is the authoritative wording; technical names and evidence links are preserved.",
    "source.link": "source ↗", "shown": "shown", "showing": "Showing"
  };

  async function loadLang(code) {
    const seq = ++langSeq;
    if (code !== "en") {
      document.documentElement.classList.add("i18n-pending");
      setTimeout(() => document.documentElement.classList.remove("i18n-pending"), 8000);
    }
    if (code === "en") {
      catalog = {};
      content = {};
      document.documentElement.dataset.lang = "en";
      document.documentElement.lang = "en";
      applyLang();
      applyContent(document);
      document.documentElement.classList.remove("i18n-pending");
      return;
    }
    let nextCatalog = {};
    try {
      const r = await fetch(`${root}lang/${code}.json`, { cache: "no-cache" });
      if (r.ok) nextCatalog = await r.json();
    } catch (_) {}
    let nextContent = {};
    try {
      const r = await fetch(`${root}i18n/content-${code}.json`, { cache: "no-cache" });
      if (r.ok) {
        nextContent = Object.fromEntries(Object.entries(await r.json()).filter(
          ([, value]) => !/Z\s*X\s*Q\s*G\s*B/i.test(value)
        ));
      }
    } catch (_) {}
    if (seq !== langSeq) return;
    catalog = nextCatalog;
    content = nextContent;
    document.documentElement.dataset.lang = code;
    document.documentElement.lang = code === "pt" ? "pt-BR" : (code === "zh-cn" ? "zh-CN" : code);
    applyLang();
    applyContent(document);
    document.documentElement.classList.remove("i18n-pending");
  }

  function applyContent(scope) {
    const dict = content || {};
    const tr = (k, fallback) => (catalog && catalog[k]) || fallback;
    const dynamic = (v) => {
      let out = v;
      out = out.replace(/^(\s*)Showing (\d[\d,]*) of (\d[\d,]*)(\s*)$/,
        (m, a, b, c, d) => `${a}${tr("table.showing", "Showing")} ${b} ${tr("table.of", "of")} ${c}${d}`);
      out = out.replace(/^(\s*)(\d[\d,]*) shown(\s*)$/,
        (m, a, n, b) => `${a}${n} ${tr("app.shown", "shown")}${b}`);
      out = out.replace(/^(\s*)(\d[\d,]*) rows across every app(\s*)$/,
        (m, a, n, b) => `${a}${n} ${tr("home.rowsAcross", "rows across every app")}${b}`);
      return out;
    };
    const rootNode = scope || document;
    const walker = document.createTreeWalker(rootNode, NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) {
      const el = node.parentElement;
      if (!el || el.closest("script,style,svg,noscript,code,pre,kbd,samp,[data-i18n]")) continue;
      const current = node.nodeValue;
      let orig = textOriginals.get(node);
      const last = textLast.get(node);
      if (orig === undefined || (last !== undefined && current !== last)) {
        orig = current;
        textOriginals.set(node, current);
      }
      const key = orig.trim();
      const dynamicKey = /^(Showing \d[\d,]* of \d[\d,]*|\d[\d,]* shown|\d[\d,]* rows across every app)$/.test(key);
      let value = dynamicKey ? dynamic(key) : dict[key];
      if (value == null) value = dynamic(key);
      const rendered = value == null ? orig : orig.replace(key, value);
      node.nodeValue = rendered;
      textLast.set(node, rendered);
    }
    (rootNode.querySelectorAll ? rootNode.querySelectorAll("[placeholder],[title],[aria-label]") : []).forEach((el) => {
      if (el.hasAttribute("data-i18n-placeholder")) return;
      const saved = attrOriginals.get(el) || {};
      let changed = false;
      for (const attr of ["placeholder", "title", "aria-label"]) {
        const current = el.getAttribute(attr);
        if (current == null || !current.trim()) continue;
        if (!(attr in saved)) saved[attr] = current;
        if (attr === "title" && /(botbook\/|botserver\/|\.md$)/.test(saved[attr])) continue;
        const key = saved[attr].trim();
        const value = dict[key];
        if (value != null) { el.setAttribute(attr, saved[attr].replace(key, value)); changed = true; }
        else el.setAttribute(attr, saved[attr]);
      }
      if (changed) attrOriginals.set(el, saved);
      else attrOriginals.set(el, saved);
    });
  }

  function applyLang() {
    const t = (k) => (catalog && catalog[k]) || EN[k];
    $$("[data-i18n]").forEach((el) => {
      const v = t(el.dataset.i18n);
      if (v) el.textContent = v;
    });
    $$("[data-i18n-placeholder]").forEach((el) => {
      const v = t(el.dataset.i18nPlaceholder);
      if (v) el.setAttribute("placeholder", v);
    });
    if (langSel) langSel.value = document.documentElement.dataset.lang || "en";
  }

  const initialLang = document.documentElement.dataset.lang || "en";
  // Arriving through /pt/ or ?lang=pt must survive the next internal link.
  try { localStorage.setItem("gbf-lang", initialLang); } catch (_) {}
  if (langSel) langSel.value = initialLang;
  loadLang(initialLang);
  langSel?.addEventListener("change", () => {
    const code = langSel.value;
    try { localStorage.setItem("gbf-lang", code); } catch (_) {}
    loadLang(code);
    const u = new URL(location.href);
    u.searchParams.set("lang", code);
    history.replaceState(null, "", u);
  });

  /* ---------------- mobile rail ---------------- */
  const rail = $("#rail");
  const railToggle = $("#railToggle");
  const mobileMedia = window.matchMedia("(max-width: 860px)");
  const railScrim = document.createElement("button");
  railScrim.type = "button";
  railScrim.className = "rail-scrim";
  railScrim.setAttribute("aria-label", "Close filters");
  rail?.insertAdjacentElement("afterend", railScrim);

  function setRail(open) {
    if (!rail) return;
    if (open) rail.dispatchEvent(new CustomEvent("gbf:reset-rail"));
    rail.classList.toggle("open", open);
    document.body.classList.toggle("rail-open", open);
    railToggle?.setAttribute("aria-expanded", String(open));
    if (open) $("#q", rail)?.focus({ preventScroll: true });
  }
  railToggle?.addEventListener("click", () => setRail(!rail.classList.contains("open")));
  railScrim.addEventListener("click", () => { setRail(false); railToggle?.focus(); });
  rail?.addEventListener("click", (e) => {
    if (mobileMedia.matches && e.target.closest("a")) setRail(false);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !$(".panel-dialog[open]") && rail?.classList.contains("open")) {
      e.preventDefault();
      setRail(false);
      railToggle?.focus();
    }
  });
  mobileMedia.addEventListener("change", () => setRail(false));

  /* ---------------- helpers ---------------- */
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[c]));
  const label = (s) => ({
    ga: "GA", preview: "Preview", deprecated: "Deprecated", shipped: "Shipped",
    partial: "Partial", yes: "Yes", no: "No", advantage: "Advantage",
    parity: "Parity", gap: "Gap"
  }[s] || s);
  const pill = (s) => `<span class="state ${esc(s)}">${esc(label(s))}</span>`;
  const cellLabel = (text, key = "") => `<span class="cell-label"${key ? ` data-i18n="${esc(key)}"` : ""}>${esc(text)}</span>`;
  const ico = (s) => {
    const ch = s === "yes" ? "✓" : s === "partial" ? "◐" : "—";
    return `<span class="ico ${esc(s)}" title="${esc(label(s))}">${ch}</span>`;
  };
  const source = (e) => e
    ? `<a class="evidence" href="${GB_REPO}${esc(e)}" target="_blank" rel="noopener" title="${esc(e)}">source ↗</a>`
    : `<span class="evidence">—</span>`;

  function appRow(r) {
    const bestName = r.bn || "";
    return `<tr data-app="${esc(r.a)}" data-pos="${esc(r.p)}" data-state="${esc(r.s)}" data-tag="${esc(r.t)}" data-cat="${esc(r.c)}" data-appstate="${esc(r.cs)}">
  <td class="cap"><div class="appref">${esc(r.an)}</div><div class="name">${esc(r.n)}</div><div class="desc">${esc(r.d)}</div></td>
  <td>${cellLabel("General Bots", "table.gb")}${pill(r.s)}</td>
  <td class="cell-center">${cellLabel("Best of market", "table.best")}<div class="ico-cell">${ico(r.b)}<span class="lbl">${esc(bestName)}</span></div></td>
  <td>${cellLabel("Position", "table.position")}${pill(r.p)}</td>
  <td>${cellLabel("Source", "table.source")}${source(r.e)}</td>
</tr>`;
  }

  /* ---------------- edition switch ---------------- */
  const ED_KEY = "gbf-edition";
  function currentEdition() {
    try { return localStorage.getItem(ED_KEY) === "lite" ? "lite" : "standard"; }
    catch (e) { return "standard"; }
  }
  function paintEdition(ed) {
    const sel = $("#editionSelect");
    if (sel) sel.value = ed;
    $$(".edition-option").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.edition === ed)));
  }
  function filterCardsByEdition(ed) {
    $$(".app-card").forEach((card) => {
      card.style.display = (ed === "lite" && card.dataset.edition !== "lite") ? "none" : "";
    });
  }
  function applyEdition(value) {
    const ed = value === "lite" ? "lite" : "standard";
    try { localStorage.setItem(ED_KEY, ed); } catch (e) { /* ignore */ }
    paintEdition(ed);
    filterCardsByEdition(ed);
    document.dispatchEvent(new CustomEvent("gbf:edition", { detail: ed }));
  }
  paintEdition(currentEdition());
  filterCardsByEdition(currentEdition());
  $("#editionSelect")?.addEventListener("change", (e) => applyEdition(e.target.value));

  /* ---------------- collapsible panels ---------------- */
  $$("[data-pane-toggle]").forEach((btn) => {
    const key = btn.dataset.paneToggle;
    const pane = key === "rail" ? $("#rail") : btn.closest(".pane");
    if (!pane) return;
    const store = `gbf-pane-${key}`;
    let closed = false;
    try { closed = localStorage.getItem(store) === "1"; } catch (e) { closed = false; }
    function apply() {
      pane.classList.toggle("is-collapsed", closed);
      const ws = pane.closest(".workspace");
      if (ws) {
        ws.classList.toggle("cards-collapsed", !!$("#paneCards", ws)?.classList.contains("is-collapsed"));
      }
      if (key === "rail") $(".shell")?.classList.toggle("rail-collapsed", closed);
      btn.setAttribute("aria-expanded", String(!closed));
      const action = `${closed ? "Expand" : "Collapse"} ${btn.dataset.panelLabel || "panel"}`;
      btn.setAttribute("aria-label", action);
      btn.title = action;
      const text = $(".sr-only", btn);
      if (text) text.textContent = action;
    }
    if (key === "rail") {
      pane.addEventListener("gbf:reset-rail", () => { closed = false; apply(); });
    }
    apply();
    btn.addEventListener("click", () => {
      if (key === "rail" && mobileMedia.matches) {
        setRail(false);
        railToggle?.focus();
        return;
      }
      closed = !closed;
      try { localStorage.setItem(store, closed ? "1" : "0"); } catch (e) { /* private mode */ }
      apply();
    });
  });

  /* ---------------- feature explorer panel focus ---------------- */
  const explorer = $(".feature-explorer");
  const tableFocus = $("[data-pane-focus='table']");
  if (tableFocus) {
    const setTableMaximized = (maximized) => {
      explorer.classList.toggle("table-maximized", maximized);
      const action = maximized ? "Restore comparison table" : "Maximize comparison table";
      tableFocus.setAttribute("aria-expanded", String(maximized));
      tableFocus.setAttribute("aria-label", action);
      tableFocus.title = action;
    };
    tableFocus.hidden = false;
    tableFocus.addEventListener("click", () => setTableMaximized(!explorer.classList.contains("table-maximized")));
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && !e.defaultPrevented && !$(".panel-dialog[open]") && explorer.classList.contains("table-maximized")) {
        setTableMaximized(false);
        tableFocus.focus({ preventScroll: true });
      }
    });
  }

  const panelDialog = $(".panel-dialog");
  if (panelDialog?.showModal) {
    explorer.classList.add("has-panel-dialog");
    const panels = {
      rail: ["#railPanel", "filterHeading"],
      cards: ["#paneCards", "appsHeading"]
    };
    for (const [key, [selector, heading]] of Object.entries(panels)) {
      const panel = $(selector);
      const button = $(`[data-pane-focus='${key}']`, panel);
      const label = button.dataset.panelLabel;
      const setAction = (action) => {
        button.setAttribute("aria-label", `${action} ${label}`);
        button.title = `${action} ${label}`;
      };
      button.hidden = false;
      function togglePanel(opener) {
        if (panelDialog.open) {
          panelDialog.close();
          return;
        }
        const placeholder = document.createComment("focused panel");
        const scrollArea = $(".pane-body, .rail-content", panel);
        const scrollTop = scrollArea.scrollTop;
        panel.before(placeholder);
        panelDialog.append(panel);
        panelDialog.setAttribute("aria-labelledby", heading);
        setAction("Restore");
        panelDialog.showModal();
        scrollArea.scrollTop = scrollTop;
        button.focus();
        panelDialog.addEventListener("close", () => {
          const focusedScroll = scrollArea.scrollTop;
          placeholder.replaceWith(panel);
          setAction("Maximize");
          scrollArea.scrollTop = focusedScroll;
          const restoreFocus = [opener, button, railToggle].find(el => el?.getClientRects().length);
          restoreFocus?.focus({ preventScroll: true });
        }, { once: true });
      }
      button.addEventListener("click", () => togglePanel(button));
      if (key === "cards") {
        const opener = $(".compact-apps", explorer);
        opener.hidden = false;
        opener.addEventListener("click", (e) => {
          if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
          e.preventDefault();
          togglePanel(opener);
        });
      }
    }
  }

  /* ---------------- dismissible heroes ---------------- */
  const heroKey = "gbf-hero:" + (location.pathname.replace(/^\/(pt|es|fr|de|it|ja|zh-cn|ko|ru)(?=\/|$)/, "") || "/");
  $$(".hero").forEach((hero) => {
    let hidden = false;
    try { hidden = localStorage.getItem(heroKey) === "1"; } catch (e) { hidden = false; }
    if (hidden) { hero.remove(); return; }
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "hero-close";
    btn.setAttribute("aria-label", "Dismiss intro");
    btn.title = "Dismiss intro";
    btn.textContent = "×";
    btn.addEventListener("click", () => {
      hero.remove();
      try { localStorage.setItem(heroKey, "1"); } catch (e) { /* ignore */ }
    });
    hero.appendChild(btn);
  });

  /* ---------------- dismissible translation banner ---------------- */
  try {
    if (localStorage.getItem("gbf-i18n-dismissed") === "1") {
      $$(".translation-banner").forEach((b) => { b.hidden = true; });
    }
  } catch (e) { /* ignore */ }
  $$("[data-close-banner]").forEach((btn) => btn.addEventListener("click", () => {
    const banner = btn.closest(".translation-banner");
    if (banner) banner.hidden = true;
    try { localStorage.setItem("gbf-i18n-dismissed", "1"); } catch (e) { /* ignore */ }
  }));

  /* ---------------- general board ---------------- */
  const rowsEl = $("#rows");
  const rowsData = window.__ROWS__;
  if (rowsData && rowsEl) {
    const PAGE = 80;
    let shown = PAGE;
    let state = { q: "", cat: new Set(), appstate: new Set(), pos: new Set(),
                  tag: new Set(), app: new Set(), edition: currentEdition() };

    const counts = { cat: {}, appstate: {}, pos: {}, tag: {} };
    rowsData.forEach((r) => {
      counts.cat[r.c] = (counts.cat[r.c] || 0) + 1;
      counts.appstate[r.cs] = (counts.appstate[r.cs] || 0) + 1;
      counts.pos[r.p] = (counts.pos[r.p] || 0) + 1;
      counts.tag[r.t] = (counts.tag[r.t] || 0) + 1;
    });
    counts.pos.partial = rowsData.filter((r) => r.s === "partial").length;
    $$("[data-count]").forEach((el) => {
      const [k, v] = el.dataset.count.split(":");
      el.textContent = (counts[k] && counts[k][v]) || 0;
    });

    const filtered = () => {
      const q = state.q.toLowerCase();
      return rowsData.filter((r) => {
        if (state.edition === "lite" && r.ed !== "lite") return false;
        if (state.cat.size && !state.cat.has(r.c)) return false;
        if (state.appstate.size && !state.appstate.has(r.cs)) return false;
        if (state.pos.size) {
          let match = state.pos.has(r.p);
          if (!match && state.pos.has("partial") && r.s === "partial") match = true;
          if (!match) return false;
        }
        if (state.tag.size && !state.tag.has(r.t)) return false;
        if (state.app.size && !state.app.has(r.a)) return false;
        if (q && !(`${r.n} ${r.d} ${r.an} ${r.bn}`.toLowerCase().includes(q))) return false;
        return true;
      });
    };

    const empty = $("#emptyState");
    const more = $("#moreRows");
    const countEl = $("#resultCount");
    const totalEl = $("#resultTotal");

    function render(reset = true) {
      if (reset) shown = PAGE;
      const list = filtered();
      rowsEl.innerHTML = list.slice(0, shown).map(appRow).join("");
      if (countEl) countEl.textContent = `Showing ${Math.min(shown, list.length)} of ${list.length}`;
      if (totalEl) totalEl.textContent = list.length.toLocaleString();
      if (more) more.parentElement.style.display = list.length > shown ? "" : "none";
      empty.hidden = list.length > 0;
      $("#boardWrap").style.display = list.length ? "" : "none";
      filterCards();
      applyLang();
      applyContent(rowsEl);
      if (countEl) applyContent(countEl);
    }

    more?.addEventListener("click", () => { shown += PAGE; render(false); });

    function syncSeg() {
      $$("[data-pos-filter]").forEach((b) => {
        const v = b.dataset.posFilter;
        b.setAttribute("aria-pressed", String(v === "all" ? state.pos.size === 0 : state.pos.has(v)));
      });
    }
    $$("[data-pos-filter]").forEach((b) => b.addEventListener("click", () => {
      const v = b.dataset.posFilter;
      state.pos.clear();
      if (v !== "all") state.pos.add(v);
      $$('input[name="pos"]').forEach((i) => { i.checked = state.pos.has(i.value); });
      syncSeg();
      render();
    }));

    function bindChecks(name, setter) {
      $$(`input[name="${name}"]`).forEach((inp) => inp.addEventListener("change", () => {
        const selected = state[setter];
        if (inp.checked) selected.add(inp.value); else selected.delete(inp.value);
        if (name === "pos") syncSeg();
        render();
      }));
    }
    for (const name of ["cat", "appstate", "pos", "tag", "app"]) bindChecks(name, name);

    let timer;
    $("#q")?.addEventListener("input", (e) => {
      clearTimeout(timer);
      timer = setTimeout(() => { state.q = e.target.value.trim(); render(); }, 120);
    });
    $("#resetFilters")?.addEventListener("click", () => {
      clearTimeout(timer);
      state = { q: "", cat: new Set(), appstate: new Set(), pos: new Set(), tag: new Set(), app: new Set(), edition: currentEdition() };
      $$("#railPanel input[type=checkbox]").forEach((i) => { i.checked = false; });
      const q = $("#q"); if (q) q.value = "";
      syncSeg();
      render();
    });

    function filterCards() {
      let visible = 0;
      $$("#appGrid .app-card").forEach((card) => {
        let ok = true;
        if (state.edition === "lite" && card.dataset.edition !== "lite") ok = false;
        if (state.cat.size && !state.cat.has(card.dataset.cat)) ok = false;
        if (state.appstate.size && !state.appstate.has(card.dataset.state)) ok = false;
        if (state.app.size && !state.app.has(card.dataset.id)) ok = false;
        if (state.q && !card.dataset.name.includes(state.q.toLowerCase())) ok = false;
        card.style.display = ok ? "" : "none";
        if (ok) visible++;
      });
      const emptyApps = $("#emptyApps");
      if (emptyApps) emptyApps.hidden = visible > 0;
    }
    document.addEventListener("gbf:edition", (e) => {
      state.edition = e.detail;
      render();
    });

    render();
    syncSeg();
  }

  /* ---------------- per-app table ---------------- */
  const app = window.__APP__;
  const appRows = $("#rows");
  if (app && appRows && !rowsData) {
    let q = "";
    const positions = new Set();
    const tags = new Set();
    // The category/state filters are not meaningful inside one app.
    ["filters.category", "filters.state", "filters.apps"].forEach((k) => {
      const el = document.querySelector(`[data-i18n="${k}"]`);
      if (el && el.closest(".filter-group")) el.closest(".filter-group").remove();
    });
    const count = $("#appCount");
    const toolbar = $$("[data-pos-filter]");
    const positionChecks = $$('input[name="pos"]');
    const tagChecks = $$('input[name="tag"]');
    const searches = $$("#appQ, #q");
    const syncPositions = () => {
      toolbar.forEach((button) => {
        const value = button.dataset.posFilter;
        button.setAttribute("aria-pressed", String(value === "all" ? !positions.size : positions.has(value)));
      });
      positionChecks.forEach((input) => { input.checked = positions.has(input.value); });
    };
    const draw = () => {
      const list = app.rows.filter((r) => {
        if (positions.size && !positions.has(r.p) && !(positions.has("partial") && r.s === "partial")) return false;
        if (tags.size && !tags.has(r.t)) return false;
        if (q && !(`${r.n} ${r.d}`.toLowerCase().includes(q.toLowerCase()))) return false;
        return true;
      });
      appRows.innerHTML = list.map((r) => `<tr data-pos="${esc(r.p)}">
  <td class="cap"><div class="name">${esc(r.n)}</div><div class="desc">${esc(r.d)}</div></td>
  <td>${cellLabel("General Bots", "table.gb")}${pill(r.s)}</td>
  ${r.ps.map((s, i) => `<td class="cell-center">${cellLabel(app.competitors?.[i] || "Competitor")}${ico(s)}</td>`).join("")}
  <td>${cellLabel("Position", "table.position")}${pill(r.p)}</td>
  <td>${cellLabel("Source", "table.source")}${source(r.e)}</td>
</tr>`).join("");
      if (count) count.textContent = `${list.length} shown`;
      applyLang();
      applyContent(appRows);
      if (count) applyContent(count);
    };
    toolbar.forEach((button) => button.addEventListener("click", () => {
      positions.clear();
      if (button.dataset.posFilter !== "all") positions.add(button.dataset.posFilter);
      syncPositions();
      draw();
    }));
    searches.forEach((input) => input.addEventListener("input", () => {
      q = input.value.trim();
      searches.forEach((other) => { if (other !== input) other.value = input.value; });
      draw();
    }));
    positionChecks.forEach((input) => input.addEventListener("change", () => {
      if (input.checked) positions.add(input.value); else positions.delete(input.value);
      syncPositions();
      draw();
    }));
    tagChecks.forEach((inp) => inp.addEventListener("change", () => {
      if (inp.checked) tags.add(inp.value); else tags.delete(inp.value);
      draw();
    }));
    $("#resetFilters")?.addEventListener("click", () => {
      q = "";
      searches.forEach((input) => { input.value = ""; });
      positions.clear();
      syncPositions();
      tags.clear();
      tagChecks.forEach((input) => { input.checked = false; });
      draw();
    });
    draw();
  }
})();
