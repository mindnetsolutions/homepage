# mindnet.solutions

Static consulting website with German, English, French, Spanish, and Italian editions.

| Language | Homepage |
| --- | --- |
| Deutsch | `/` |
| English | `/en/` |
| Français | `/fr/` |
| Español | `/es/` |
| Italiano | `/it/` |

Each edition includes the homepage, project history (`projekthistorie/`), legal notice (`impressum/`), and privacy notice (`datenschutz/`). Existing German URLs remain valid. Compact country-flag links open the equivalent page in each language, with a highlighted current language and accessible language names. JavaScript preserves the current section and query string; the links also navigate without JavaScript.

## Update the site

1. Edit the German HTML in `localization/templates/`.
2. Update `localization/translations.json`. Each translation row contains the German source, then English, French, Spanish, and Italian. Product names, organisation names, and other intentionally unchanged text are listed separately.
3. Run `python3 scripts/localize.py` with Python 3.10 or newer. Missing or empty translations stop generation instead of silently falling back to German.
4. Run `python3 -m unittest discover -s tests` and commit the templates, translations, assets, and generated pages together.

The shared original design is in `_astro/Layout.D3oo_yX0.css`. Language-selector styles and behaviour are in `assets/languages.css` and `assets/languages.js`. No framework installation or server-side runtime is needed.

## Printable CVs

The profile and project-history pages link to a single-page A4 PDF in the current language under `assets/cv/`. CVs reuse the translated website's profile, all nine professional projects, education and qualifications. They include clickable contact and full-history links.

After updating the website copy, regenerate the five PDFs before packaging:

```sh
python3 scripts/localize.py
node scripts/build_cvs.cjs
python3 scripts/package_strato.py
```

PDF generation needs Node.js, Playwright and Chromium. The generator uses `/usr/bin/chromium` if available, otherwise Playwright's installed browser; set `CHROMIUM_PATH` to select another executable. The layout is in `scripts/cv-print.css`, and PDF labels are in `localization/cv-labels.json`. The generator stops if content exceeds the A4 layout. Committed PDFs can be uploaded without installing these tools on STRATO.

## Preview and hosting

Serve the repository root with a static HTTP server, for example `python3 -m http.server 3000`, and open `http://localhost:3000/`. Root-relative asset URLs require HTTP serving rather than opening HTML files directly.

For STRATO Apache hosting at `https://mindnet.solutions`, run `python3 scripts/package_strato.py` to create `dist/mindnet-strato.zip`. Upload the extracted contents, including `.htaccess`, to the webspace directory assigned to the domain. See [the STRATO deployment guide](hosting/STRATO.md) for the full procedure. The site is public and does not require a password. The archive contains only public files; source templates, Git metadata, tests, scripts and documentation are excluded.

All editions use the legal notices maintained in `localization/templates/` and `localization/translations.json`. Search indexing is controlled by the robots metadata in the templates. The shared social-preview image remains the original German-language brand artwork. Translations preserve the stated working languages (German and English) and academic qualifications.
