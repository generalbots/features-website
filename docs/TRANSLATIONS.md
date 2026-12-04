# Translations

Every page is available in ten languages:

`en` · `pt` · `es` · `fr` · `de` · `it` · `ja` · `zh-cn` · `ko` · `ru`

## How it works

- **English is the source of truth.** `site/*.html` and `site/apps/*.html` are
  generated in English.
- `scripts/translate_content.py` extracts every visible text node and attribute
  (placeholder, title, aria-label) and translates unique strings through the
  public Google Translate endpoint, batched and cached.
- Results are stored per locale in `data/i18n/content-<locale>.json` and copied
  to `site/i18n/content-<locale>.json` at build time.
- `site/assets/app.js` fetches the dictionary for the selected locale and
  applies it to static text and to tables after every re-render. A non-English
  page is hidden until its dictionary is applied, so English never flashes.
- Product and app names are protected with tokens before translation.
- UI labels (`site/lang/<locale>.json`) are hand-reviewed; status words
  (`Shipped`, `Partial`, `Preview`, `Advantage`, `Parity`, `Gap`) have explicit
  overrides in `translate_content.py` so a machine never turns “Shipped” into
  “Sent”.

## Reviewing a translation

1. Open the locale, e.g. `https://features.generalbots.org/pt/apps/chat.html`.
2. Find the English source string.
3. Edit it in `data/i18n/content-pt.json` (and `site/i18n/content-pt.json`, or
   rebuild to copy it), then redeploy.

The English page remains authoritative for wording; the banner on every
non-English page says so. Technical names, competitor names and evidence links
are preserved rather than translated.

## Regenerating

```bash
python3 scripts/build_site.py
python3 scripts/translate_content.py            # all locales, only new strings
python3 scripts/check_i18n.py                   # routes + catalogs
```

The translator is resumable: existing entries stay, missing ones are added.
