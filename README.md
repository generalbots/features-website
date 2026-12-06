# General Bots — Features & Parity

A source-backed, app-by-app feature comparison for the **General Bots** suite.

**Live site:** https://features.generalbots.org/
(also published from this repository through GitHub Pages)

DNS: `*.generalbots.org` wildcard → `173.249.36.192`; Caddy site block and deploy notes in [`deploy/`](deploy/).

![Home, dark](docs/screenshot-home-dark.png)

## What this is

General Bots ships 72 apps. This site maps **1,101 capability rows** across
those apps and puts each app next to the strongest products **for that kind of
work**:

| Kind of app | Reference products |
|---|---|
| Chat, browser, research, memory | ChatGPT · Claude · Gemini · Perplexity |
| Docs, sheets, slides, drive, mail | Google Workspace · Microsoft 365 · Notion · Dropbox |
| CRM, billing, HR, KYC, support | Salesforce · HubSpot · QuickBooks · Workday · Zendesk · Onfido |
| Vibe, editor, terminal, deploy | Cursor · Replit · VS Code · Vercel |
| Self-hosted infrastructure | n8n · Grafana · Supabase · Moodle · Frigate |

Each app page has a competitor line-up, a capability table (General Bots state vs
three competitors), and a **source link on every General Bots row** into the
open-source repository.

## The site

- **General board** — every capability, filterable by category, app, General Bots
  state, position and capability group. Left rail, live counts, search.
- **Per-app pages** — 72 pages, each with its own competitor line-up and table.
- **Methodology** — how rows are extracted, what *Shipped / Partial / Advantage /
  Parity / Gap* mean, and the accuracy limits.
- **Sources** — every vendor product page used, with HTTP check result and page
  title recorded at check time.
- **10 languages** — English, Portuguese, Spanish, French, German, Italian,
  Japanese, Simplified Chinese, Korean and Russian. See
  [`docs/TRANSLATIONS.md`](docs/TRANSLATIONS.md) for the translation/review
  workflow. Locale paths (`/pt/`,
  `/ja/apps/chat.html`, …) redirect to the canonical `?lang=` URL in production
  and also work as static redirects on GitHub Pages. The English edition is the
  source of truth; non-English content is machine-translated and cached per
  locale (`data/i18n/content-<lang>.json`), with technical names and evidence
  links preserved.
- **White / dark theme**, responsive down to 320 px, reduced-motion and keyboard
  support, print styles.

## How the data is built

The feature data is **extracted, not hand-typed**:

```bash
python3 scripts/extract_catalog.py   # registry + botbook -> data/catalog.json
python3 scripts/build_data.py        # competitors + positions -> data/site.json
python3 scripts/check_sources.py     # vendor pages -> data/competitor-sources.json
python3 scripts/build_site.py        # -> site/
python3 scripts/check_i18n.py        # 10 locale routes + catalogs
python3 scripts/check_site.py        # internal links and anchors
```

## CI and deploy

Every path to production runs the same verification: rebuild from
`generalbots/generalbots` `main`, check i18n, check internal links and anchors,
and fail if the committed `data/` or `site/` differs from the rebuild.

| Workflow | Trigger | What it does |
|---|---|---|
| `ci.yml` | pull request, manual | verify only |
| `deploy-srv1.yml` | push to `main`, manual | verify → deploy to the `proxy` container → curl the live URLs |
| `pages.yml` | push to `main`, manual | verify → GitHub Pages mirror |

The SRV1 deploy needs the `SRV1_HOST`, `SRV1_USER` and `SRV1_PASS` secrets.
A push that changes generated output without committing the rebuild fails
before anything is deployed.

Inputs are read from a checkout of
[`generalbots/generalbots`](https://github.com/generalbots/generalbots)
(set `GB_ROOT` to its path; CI clones it into `_generalbots`):

- `botserver/src/apps/registry/entries*.rs` — the app registry served at
  `/api/apps/catalog` (id, title, category, description, icon).
- `botbook/src/07-user-interface/apps/*.md` — the documented app surface.
- `botbook/src/07-user-interface/app-support-matrix.md` and `botserver/.product`
  — Supported vs Preview tier.

The extractor keeps **app tier** separate from **capability state**: a Preview app
can still have shipped capabilities, and a documented “local only / not
implemented” note becomes *Partial* instead of being counted as shipped.

## Design

The surface follows [`docs/DESIGN-SYSTEM.md`](docs/DESIGN-SYSTEM.md) from the
General Bots repository:

- orange accent `#F28C28`, paper `#FFF8F2` in light mode;
- 4 px spacing scale, 12/20 px radii, the shared shadow and motion tokens;
- Fira Sans headings, Inter body, self-hosted woff2 (no CDN);
- focus ring via `box-shadow`, reduced-motion, AA contrast.

The near-black paper, glass panels and prism edge follow
[generalbots.org](https://generalbots.org). See
[`docs/DESIGN-NOTES.md`](docs/DESIGN-NOTES.md) for the token mapping.

## Repository layout

```
archive/                 the 30 Nov 2026 GB7 page, kept for comparison
data/catalog.json        extracted apps + documented features
data/site.json           comparison dataset (positions, competitors)
data/competitor-sources.json  vendor pages checked on 2026-12-03
scripts/                 extraction, comparison and static rendering
site/                    the generated static site (committed, deployable)
site/lang/               10 UI catalogs
docs/                    design notes, design system copy, screenshots
```

## Deploy

Production is the proxy container on SRV1:

```
/opt/gbo/data/websites/sites.pragmatismo.com.br/gb7features
```

The host has its own `features.generalbots.org` Caddy site block, so future
deploys only need to replace the directory. Publish `site/` there (see
`.github/workflows/deploy-srv1.yml`; it uses the same `SRV1_*` secrets as the
website repository). `site/` is also deployable to any static host or GitHub
Pages.

## Copyright and trademarks

No competitor copy, screenshots, logos or marketing text is reproduced.
Competitor names are trademarks of their owners and are used nominatively, only
to identify the product being compared. All comparison descriptions are original
summaries. General Bots is open source under the MIT license.

## License

MIT — see [LICENSE](LICENSE). Made in Brazil.
