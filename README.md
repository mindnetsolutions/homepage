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

For STRATO Apache hosting at `https://mindnet.solutions`, run `python3 scripts/package_strato.py` to create `dist/mindnet-strato.zip`. Upload the extracted contents, including `.htaccess`, to the webspace directory assigned to the domain. See [the STRATO deployment guide](hosting/STRATO.md) for the full procedure. The site is public and does not require a password. The archive contains only public files; source templates, Git metadata, tests, scripts and documentation are excluded.

All editions retain the imported site's `noindex` setting and legal draft notices. The shared social-preview image remains the original German-language brand artwork. Translations preserve the stated working languages (German and English) and academic qualifications.
