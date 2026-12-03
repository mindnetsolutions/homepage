#!/usr/bin/env python3
"""Generate the static language editions from German templates and translations."""

from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = {
    "de": ("Deutsch", "de_DE", "Sprache"),
    "en": ("English", "en_GB", "Language"),
    "fr": ("Français", "fr_FR", "Langue"),
    "es": ("Español", "es_ES", "Idioma"),
    "it": ("Italiano", "it_IT", "Lingua"),
}
PAGES = ("index.html", "projekthistorie/index.html", "impressum/index.html", "datenschutz/index.html")
ORIGIN = "https://mindnet.solutions"
FLAGS = {
    "de": '<rect width="30" height="20" fill="#ffce00"/><path fill="#d00" d="M0 0h30v13.33H0z"/><path d="M0 0h30v6.67H0z"/>',
    "en": '<path fill="#012169" d="M0 0h30v20H0z"/><path stroke="#fff" stroke-width="4" d="m0 0 30 20M30 0 0 20"/><path stroke="#c8102e" stroke-width="1.6" d="m0 0 30 20M30 0 0 20"/><path stroke="#fff" stroke-width="7" d="M15 0v20M0 10h30"/><path stroke="#c8102e" stroke-width="4" d="M15 0v20M0 10h30"/>',
    "fr": '<path fill="#fff" d="M0 0h30v20H0z"/><path fill="#002395" d="M0 0h10v20H0z"/><path fill="#ed2939" d="M20 0h10v20H20z"/>',
    "es": '<path fill="#aa151b" d="M0 0h30v20H0z"/><path fill="#f1bf00" d="M0 5h30v10H0z"/>',
    "it": '<path fill="#fff" d="M0 0h30v20H0z"/><path fill="#009246" d="M0 0h10v20H0z"/><path fill="#ce2b37" d="M20 0h10v20H20z"/>',
}


def route(language, page):
    prefix = "" if language == "de" else f"/{language}"
    suffix = "" if page == "index.html" else "/" + page.removesuffix("index.html").rstrip("/")
    return prefix + suffix + "/"


def language_picker(language, page):
    links = []
    for code, (name, _, _) in LANGUAGES.items():
        url = route(code, page)
        current = ' aria-current="page"' if code == language else ""
        flag = f'<svg viewBox="0 0 30 20" width="24" height="16" aria-hidden="true" focusable="false">{FLAGS[code]}</svg>'
        links.append(f'<a class="language-link" href="{url}" lang="{code}" hreflang="{code}" aria-label="{name}" title="{name}"{current}>{flag}</a>')
    label = LANGUAGES[language][2]
    return (
        f'<div class="language-picker" role="group" aria-label="{label}">'
        + "".join(links) + '</div>'
    )


class Localizer(HTMLParser):
    def __init__(self, language, page, catalog, unchanged):
        super().__init__(convert_charrefs=True)
        self.language, self.page = language, page
        self.catalog, self.unchanged = catalog, unchanged
        self.output = []

    def translate(self, text):
        if not text.strip() or self.language == "de":
            return text
        key = text.strip()
        if key in self.unchanged:
            return text
        if key not in self.catalog:
            raise ValueError(f"Missing translation for {key!r} ({self.language})")
        value = self.catalog[key][self.language]
        if not value.strip():
            raise ValueError(f"Empty translation for {key!r} ({self.language})")
        return text[:len(text) - len(text.lstrip())] + value + text[len(text.rstrip()):]

    def local_url(self, value):
        parts = urlsplit(value)
        if parts.scheme or parts.netloc or not parts.path.startswith("/"):
            return value
        if parts.path == "/assets/cv/georg-szekely-de.pdf":
            return urlunsplit(("", "", f"/assets/cv/georg-szekely-{self.language}.pdf", parts.query, parts.fragment))
        paths = {route("de", page) for page in PAGES}
        if parts.path not in paths:
            return value
        prefix = "" if self.language == "de" else f"/{self.language}"
        return urlunsplit(("", "", prefix + parts.path, parts.query, parts.fragment))

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "html":
            attributes["lang"] = self.language
        if tag == "meta":
            key = attributes.get("property", attributes.get("name", ""))
            if key == "og:locale":
                attributes["content"] = LANGUAGES[self.language][1]
            elif key == "og:url":
                attributes["content"] = ORIGIN + route(self.language, self.page)
            elif key in ("description", "og:title", "og:description", "og:image:alt", "twitter:title", "twitter:description", "twitter:image:alt"):
                attributes["content"] = self.translate(attributes["content"])
        for key in ("aria-label", "alt", "title"):
            if key in attributes:
                attributes[key] = self.translate(attributes[key])
        if "href" in attributes:
            attributes["href"] = self.local_url(attributes["href"])
        rendered = "".join(" " + key if value is None else f' {key}="{escape(value, quote=True)}"' for key, value in attributes.items())
        self.output.append(f"<{tag}{rendered}>")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag == "head":
            self.output.append(f'<link rel="canonical" href="{ORIGIN}{route(self.language, self.page)}">')
            for code in LANGUAGES:
                self.output.append(f'<link rel="alternate" hreflang="{code}" href="{ORIGIN}{route(code, self.page)}">')
            self.output.append(f'<link rel="alternate" hreflang="x-default" href="{ORIGIN}{route("de", self.page)}">')
            self.output.append('<link rel="stylesheet" href="/assets/languages.css"><script src="/assets/languages.js" defer></script>')
        if tag == "header":
            # Insert next to the primary navigation, inside .header-inner.
            previous = self.output.pop()
            if previous != "</div>":
                raise ValueError("Unexpected header template; review language picker placement")
            self.output.extend((language_picker(self.language, self.page), previous))
        self.output.append(f"</{tag}>")

    def handle_data(self, text):
        self.output.append(escape(self.translate(text), quote=False))

    def handle_decl(self, declaration):
        self.output.append(f"<!{declaration}>")

    def handle_comment(self, data):
        self.output.append(f"<!--{data}-->")


def build():
    data = json.loads((ROOT / "localization/translations.json").read_text())
    catalog = {}
    for source, *values in data["translations"]:
        if source in catalog or len(values) != 4:
            raise ValueError(f"Invalid translation row: {source!r}")
        catalog[source] = dict(zip(("en", "fr", "es", "it"), values, strict=True))
    for language in LANGUAGES:
        for page in PAGES:
            parser = Localizer(language, page, catalog, set(data["unchanged"]))
            parser.feed((ROOT / "localization/templates" / page).read_text())
            parser.close()
            destination = ROOT / route(language, page).lstrip("/") / "index.html"
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text("".join(parser.output) + "\n")
    print("Generated 20 pages in de, en, fr, es and it.")


if __name__ == "__main__":
    build()
