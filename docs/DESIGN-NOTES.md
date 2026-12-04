# Design notes — token mapping

This site applies the General Bots design system (`docs/DESIGN-SYSTEM.md`,
canonical source `botui/ui/suite/css/identity-tokens.css`) to a public web
surface, while keeping the near-black paper, glass and prism language of
generalbots.org.

## Tokens used

| Design-system token | Site value | Where |
|---|---|---|
| `--id-accent` | `#F28C28` | CTAs, active controls, links, prism fallback |
| `--id-accent-hover` | `#D4751C` | primary button hover |
| `--id-accent-text` | `#F5A45B` dark / `#B45309` light | accent text on paper, AA contrast |
| `--id-accent-soft` | `rgb(242 140 40 / .12)` | active pills, highlight panels |
| `--id-paper` | `#FFF8F2` | light-mode page background |
| `--id-ink` | `#EDEDED` dark / `#2C2C2C` light | headings and strong text |
| `--id-text` | `#B5B5BD` / `#4B5563` | body copy |
| `--id-muted` | `#85858F` / `#5F6673` | secondary copy |
| `--id-line` | `rgb(255 255 255 / .11)` / `rgb(44 44 44 / .14)` | borders |
| `--id-surface-solid` | `#111114` / `#FFFFFF` | cards and sticky headers |
| `--id-success` / `-warn` / `-danger` | `#4ADE80` / `#FBBF24` / `#F87171` (light: darker) | position and state pills |
| `--id-space-1…10` | 4, 8, 12, 16, 20, 24, 32, 40 px | spacing |
| `--id-radius-control` | 12 px | buttons, inputs |
| `--id-radius-card` | 20 px | cards, tables, hero |
| `--id-radius-pill` | 999 px | badges |
| `--id-shadow-card` | `0 1px 2px rgb(0 0 0 / .3)` | cards |
| `--id-shadow-float` | deep lift | dropdowns, hover |
| `--id-ease` | `cubic-bezier(.22, 1, .36, 1)` | hover and drawer motion |
| `--id-dur-fast/normal/medium` | 150 / 200 / 350 ms | transitions |
| `--id-focus` | `0 0 0 2px var(--accent-text)` | `:focus-visible`, never `outline` |
| Font body | Inter (variable, self-hosted) | `site/assets/fonts/` |
| Font headings | Fira Sans 400/600 (self-hosted) | `site/assets/fonts/` |

## Surface language

- **Paper**: `#050505` dark, `#FFF8F2` light — the same near-black / paper pair
  as generalbots.org and the design system.
- **Prism**: the brand rainbow `#FF5A1F → #FFD31A → #2FE33A → #1A5CFF → #8A2BE2`
  is a 1–2 px edge on the hero and footer, never a background wash.
- **Glass**: cards use a translucent surface plus a hairline border, no heavy
  blur; sticky table headers use a more opaque solid to keep contrast.
- **Density**: 13 px table body, 10.5 px mono labels, 15 px prose. Line height
  1.5–1.75.

## Accessibility

- Every state has a text label, not colour alone.
- Accent text meets WCAG AA on both papers; muted text is used only for
  secondary content.
- Focus is always visible (`box-shadow` token).
- `prefers-reduced-motion` disables the hue sweep and transitions.
- Tables keep a `<caption>`, real `<th scope>` and reading order; the filter rail
  is keyboard reachable and the mobile drawer exposes `aria-expanded`.
- Light/dark is a user choice, persisted; no flash-of-wrong-theme because the
  `<head>` script sets the attribute before paint.

## Layout

- 1560 px max width, 288 px filter rail, 32 px gutter.
- Below 860 px the rail becomes an off-canvas drawer; below 560 px the app grid
  becomes one column and stats stay 2 × 2.
- Tables scroll horizontally instead of hiding columns; captions and evidence
  links remain available.

## Why not copy generalbots.org CSS

The marketing site is a generated React artifact with page-specific inline
styles and a `--gb-*` token set. Reusing it would import a runtime and fight the
design system. This site re-implements the *look* with the design-system tokens
and ships plain HTML/CSS with no framework or CDN, which is what the proxy
`file_server` needs.

## Multilingual

The UI catalogues are `site/lang/<code>.json`; the header switch stores the
choice and sets `<html lang>`. Page content — hero copy, app descriptions,
feature names/descriptions, methodology and sources — is translated into the
nine non-English locales by `scripts/translate_content.py` and cached in
`data/i18n/content-<lang>.json`. The browser applies the dictionary by exact
text-node match, including after table re-renders. English remains the source of
truth; a banner says so in non-English locales.
