# Upload to STRATO webspace: https://mindnet.solutions

This is a public static website for the webspace associated with `mindnet.solutions`. You can upload the files directly. No PHP, Node.js, database, or Astro installation is required on the server, and visitors do not need a password. Uploading still requires your webspace's file-transfer login.

The ZIP includes `.htaccess` for Apache directory settings; it does not enable password protection. Language directories contain real `index.html` files, so URL rewrites are not needed.

## Deployment target

| Setting | Value |
| --- | --- |
| Public website | `https://mindnet.solutions/` |
| Hosting server supplied by the owner | `58355587.swh.strato-hosting.eu` |
| Absolute webspace directory supplied by the owner | `/mnt/rid/55/87/58355587/htdocs` |

Use the transfer protocol, port, and username shown for this webspace in your STRATO account. The hosting server is the transfer destination; visitors use `https://mindnet.solutions/`. The hostname and filesystem path do not provide login access by themselves.

The absolute directory is a server filesystem path, not a URL prefix. Do not put it in HTML links or the language flag links. This site's `.htaccess` needs no account-specific path because it uses neither authentication nor filesystem rewrite targets.

## 1. Prepare the upload ZIP

Run locally with Python 3.10 or newer:

```sh
python3 scripts/package_strato.py
```

The command regenerates all 20 pages and creates `dist/mindnet-strato.zip` with 31 public files, including five printable A4 CVs in `assets/cv/`. If website copy changed, first regenerate those PDFs with `node scripts/build_cvs.cjs` after `python3 scripts/localize.py` (see the README for browser prerequisites). File permissions in the ZIP are set to `0644` for serving by the webserver. It contains only the website files, directly at the archive root:

```text
.htaccess
index.html
favicon.svg
social-preview.png
_astro/
assets/
projekthistorie/
impressum/
datenschutz/
en/
fr/
es/
it/
```

Git metadata, templates, translation catalogs, scripts, tests, and documentation are excluded. Build the archive again after each site update.

## 2. Find the domain's directory

In your STRATO customer account, confirm that `mindnet.solutions` is assigned to `/mnt/rid/55/87/58355587/htdocs` (or to the matching directory shown in the account interface). Upload the ZIP contents into that directory. If your transfer login starts inside the webspace, its displayed `/` may already correspond to `htdocs`; check the remote directory before uploading rather than creating another `mnt/rid/...` tree.

The site uses root-relative links such as `/assets/languages.js`. Do not deploy it at a URL such as `https://mindnet.solutions/homepage/` or add an extra `homepage` folder unless the domain is explicitly pointed at that folder.

## 3. Back up the current website

Save a copy of the existing files and `.htaccess` before replacing them. If the domain currently serves WordPress, preferably upload the new site into a separate webspace directory and change the domain's directory assignment when ready. This lets you restore the old assignment if needed.

Use this site's `.htaccess` in the target directory. Existing WordPress catch-all rewrites or an inherited authentication block can interfere with the static site; review any parent-directory rules too. Do not delete your WordPress installation or database as part of uploading this site.

## 4. Upload the extracted contents

1. Extract `mindnet-strato.zip` on your computer.
2. Connect to your STRATO webspace with your usual file-transfer client or STRATO file-management tools.
3. Enable display and transfer of hidden files so that `.htaccess` is included.
4. Upload **all extracted files and directories** into the domain's assigned directory. Upload their contents directly, rather than uploading the ZIP itself or an extra enclosing folder.
5. Confirm that `index.html` and `.htaccess` are beside the `en`, `fr`, `es`, `it`, `_astro`, and `assets` directories. If permissions need adjustment, use `0755` for public directories and `0644` for public files.
6. Confirm that the domain has an active SSL certificate and HTTPS enforcement in STRATO. This package does not impose its own HTTPS redirect or HSTS policy.

The `.htaccess` file selects `index.html`, disables directory listings, declares UTF-8, and blocks direct downloads of `.ht*` files. It does not redirect language URLs or send unknown pages to the homepage.

## 5. Check the published site

Open these addresses after the upload:

| Language | Homepage |
| --- | --- |
| Deutsch | https://mindnet.solutions/ |
| English | https://mindnet.solutions/en/ |
| Français | https://mindnet.solutions/fr/ |
| Español | https://mindnet.solutions/es/ |
| Italiano | https://mindnet.solutions/it/ |

Also check `https://mindnet.solutions/fr/projekthistorie/`, `https://mindnet.solutions/en/impressum/`, and `https://mindnet.solutions/it/datenschutz/`. Use the language flag links on a subpage to confirm it stays on the corresponding page. Check that CSS, JavaScript, SVG and PNG files load.

## Troubleshooting

- **500 response:** restore your backed-up `.htaccess` and check STRATO's error log for unsupported directives or inherited parent rules. A Python preview server does not interpret `.htaccess`.
- **403 response:** verify permissions on files and every parent directory, and check for inherited access restrictions.
- **Old website still appears:** check the domain's assigned directory, browser cache, and WordPress rewrite rules. `DirectoryIndex index.html` selects this site's homepage.
- **Missing styles or language pages:** transfer the full archive contents, preserve directory names, and check that the domain serves this directory as `/`.

The archive includes the current legal notices in all five languages. Robots metadata in the source templates controls search indexing. Preparing or pushing the upload package does not upload it to STRATO.

## STRATO references

- [Customising .htaccess](https://www.strato.de/faq/hosting/wie-kann-ich-die-htaccess-anpassen/)
- [Index-file priority and old pages](https://www.strato.de/faq/hosting/ich-habe-neue-seiten-hochgeladen-sehe-aber-immer-noch-die-vorherige-version-woran-kann-das-liegen/)
