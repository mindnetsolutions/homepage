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


def route(language, page):
    prefix = "" if language == "de" else f"/{language}"
    suffix = "" if page == "index.html" else "/" + page.removesuffix("index.html").rstrip("/")
    return prefix + suffix + "/"


def language_picker(language, page):
    options = []
    links = []
    for code, (name, _, _) in LANGUAGES.items():
        url = route(code, page)
        selected = " selected" if code == language else ""
        options.append(f'<option value="{url}" lang="{code}"{selected}>{name}</option>')
        current = ' aria-current="page"' if code == language else ""
        links.append(f'<a href="{url}" lang="{code}" hreflang="{code}"{current}>{name}</a>')
    label = LANGUAGES[language][2]
    return (
        '<div class="language-picker">'
        f'<label for="site-language">{label}</label>'
        '<select id="site-language" class="language-select" aria-describedby="language-hint">'
        + "".join(options) + '</select>'
        f'<span id="language-hint" class="visually-hidden">{HINTS[language]}</span>'
        '<noscript><style>.language-picker>label,.language-picker>select,.language-picker>span{display:none}</style>'
        f'<div class="language-links" aria-label="{label}">' + "".join(links) + '</div></noscript></div>'
    )


HINTS = {
    "de": "Die Auswahl öffnet diese Seite in der gewählten Sprache.",
    "en": "Selecting a language opens this page in that language.",
    "fr": "La sélection ouvre cette page dans la langue choisie.",
    "es": "La selección abre esta página en el idioma elegido.",
    "it": "La selezione apre questa pagina nella lingua scelta.",
}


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
