"""Check the generated site's navigation and language contracts with no dependencies."""

from html.parser import HTMLParser
from pathlib import Path
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = {"de": "", "en": "en/", "fr": "fr/", "es": "es/", "it": "it/"}
PAGES = ("index.html", "projekthistorie/index.html", "impressum/index.html", "datenschutz/index.html")


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.language = None
        self.refs, self.language_links, self.alternates, self.metas = [], [], {}, {}
        self.ids = set()
        self.canonical = None
        self.picker = None
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html": self.language = a["lang"]
        if "id" in a:
            if a["id"] in self.ids: raise ValueError(f'Duplicate ID: {a["id"]}')
            self.ids.add(a["id"])
        for key in ("href", "src"):
            if key in a: self.refs.append(a[key])
        if tag == "a" and "language-link" in a.get("class", "").split(): self.language_links.append(a)
        if "language-picker" in a.get("class", "").split(): self.picker = a
        if tag == "link" and a.get("rel") == "canonical": self.canonical = a["href"]
        if tag == "link" and a.get("rel") == "alternate": self.alternates[a["hreflang"]] = a["href"]
        if tag == "meta": self.metas[a.get("name", a.get("property"))] = a.get("content")


class LocalizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.documents = {ROOT / prefix / page: Document(ROOT / prefix / page) for prefix in EDITIONS.values() for page in PAGES}

    def test_all_twenty_pages_have_locale_metadata_and_accessible_picker(self):
        for lang, prefix in EDITIONS.items():
            for page in PAGES:
                with self.subTest(language=lang, page=page):
                    doc = self.documents[ROOT / prefix / page]
                    url = "https://mindnet.solutions/" + prefix + page.removesuffix("index.html")
                    self.assertEqual(doc.language, lang)
                    self.assertEqual(doc.canonical, url)
                    self.assertEqual(doc.metas["og:url"], url)
                    self.assertTrue(doc.metas["og:locale"].startswith(lang + "_"))
                    self.assertEqual(doc.metas["robots"], "index, follow")
                    self.assertEqual(set(doc.alternates), set(EDITIONS) | {"x-default"})
                    self.assertEqual(doc.picker["role"], "group")
                    self.assertTrue(doc.picker["aria-label"])

    def test_picker_and_alternate_links_keep_the_corresponding_page(self):
        for lang, prefix in EDITIONS.items():
            for page in PAGES:
                doc = self.documents[ROOT / prefix / page]
                self.assertEqual(len(doc.language_links), 5)
                chosen = [link for link in doc.language_links if link.get("aria-current") == "page"]
                self.assertEqual(len(chosen), 1)
                self.assertEqual(chosen[0]["lang"], lang)
                for link in doc.language_links:
                    code = link["lang"]
                    expected = "/" + EDITIONS[code] + page.removesuffix("index.html")
                    self.assertEqual(link["href"], expected)
                    self.assertEqual(link["hreflang"], code)
                    self.assertTrue(link["aria-label"])
                    self.assertEqual(link["title"], link["aria-label"])
                    self.assertEqual(doc.alternates[code], "https://mindnet.solutions" + expected)

    def test_all_local_links_assets_and_sections_exist(self):
        for path, doc in self.documents.items():
            for ref in doc.refs:
                url = urlsplit(ref)
                if url.scheme or url.netloc: continue
                destination = (ROOT / unquote(url.path).lstrip("/") if url.path.startswith("/") else path.parent / unquote(url.path)) if url.path else path
                if destination.is_dir(): destination /= "index.html"
                with self.subTest(page=str(path.relative_to(ROOT)), target=ref):
                    self.assertTrue(destination.is_file())
                    if url.fragment:
                        self.assertIn(unquote(url.fragment), self.documents[destination].ids)

    def test_navigation_remains_in_the_current_language(self):
        for lang, prefix in EDITIONS.items():
            for page in PAGES:
                doc = self.documents[ROOT / prefix / page]
                # Check the main navigation independently of the flag links.
                for section in ("leistungen", "projekte", "profil", "kontakt"):
                    self.assertIn("/" + prefix + "#" + section, doc.refs)
                for legal in ("impressum/", "datenschutz/"):
                    self.assertIn("/" + prefix + legal, doc.refs)

    def test_cv_downloads_match_the_page_language(self):
        for lang, prefix in EDITIONS.items():
            for page in ("index.html", "projekthistorie/index.html"):
                with self.subTest(language=lang, page=page):
                    doc = self.documents[ROOT / prefix / page]
                    downloads = [ref for ref in doc.refs if ref.endswith(".pdf")]
                    self.assertEqual(downloads, [f"/assets/cv/georg-szekely-{lang}.pdf"])


if __name__ == "__main__":
    unittest.main()
