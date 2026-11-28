# mindnet.solutions

Static consulting website with German, English, French, Spanish, and Italian editions.

| Language | Homepage |
| --- | --- |
| Deutsch | `/` |
| English | `/en/` |
| Français | `/fr/` |
| Español | `/es/` |
| Italiano | `/it/` |

Each edition includes the homepage, project history (`projekthistorie/`), legal notice (`impressum/`), and privacy notice (`datenschutz/`). Existing German URLs remain valid. The language selector opens the equivalent page and preserves the current section and query string. Without JavaScript, language links are shown instead.

## Update the site

1. Edit the German HTML in `localization/templates/`.
2. Update `localization/translations.json`. Each translation row contains the German source, then English, French, Spanish, and Italian. Product names, organisation names, and other intentionally unchanged text are listed separately.
3. Run `python3 scripts/localize.py` with Python 3.10 or newer. Missing or empty translations stop generation instead of silently falling back to German.
4. Run `python3 -m unittest discover -s tests` and commit the templates, translations, assets, and generated pages together.

The shared original design is in `_astro/Layout.D3oo_yX0.css`. Language-selector styles and behaviour are in `assets/languages.css` and `assets/languages.js`. No framework installation or server-side runtime is needed.

## Preview and hosting

Serve the repository root with a static HTTP server, for example `python3 -m http.server 3000`, and open `http://localhost:3000/`. Root-relative asset URLs require HTTP serving rather than opening HTML files directly.

For hosting, upload `index.html`, `_astro/`, `assets/`, `favicon.svg`, `social-preview.png`, `projekthistorie/`, `impressum/`, `datenschutz/`, `en/`, `fr/`, `es/`, and `it/` to the domain root. The `localization/`, `scripts/`, and `tests/` directories are development files and do not need to be deployed.

All editions retain the imported site's `noindex` setting and legal draft notices. The shared social-preview image remains the original German-language brand artwork. Translations preserve the stated working languages (German and English) and academic qualifications.
