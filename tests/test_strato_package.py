"""The deployment archive must contain the site, but no development files."""

import importlib.util
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("package_strato", ROOT / "scripts/package_strato.py")
packager = importlib.util.module_from_spec(spec)
spec.loader.exec_module(packager)


class StratoPackageTests(unittest.TestCase):
    def test_archive_is_flat_complete_and_contains_only_public_files(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "upload.zip"
            packager.package(output)
            with ZipFile(output) as archive:
                names = set(archive.namelist())
                self.assertEqual(len(names), 31)
                self.assertIn(".htaccess", names)
                self.assertIn("index.html", names)
                self.assertIn("assets/languages.js", names)
                for language in ("de", "en", "fr", "es", "it"):
                    self.assertIn(f"assets/cv/georg-szekely-{language}.pdf", names)
                self.assertNotIn(b"AuthType", archive.read(".htaccess"))
                for prefix in ("", "en/", "fr/", "es/", "it/"):
                    for page in ("index.html", "projekthistorie/index.html", "impressum/index.html", "datenschutz/index.html"):
                        self.assertIn(prefix + page, names)
                for name in names:
                    self.assertEqual((archive.getinfo(name).external_attr >> 16) & 0o777, 0o644)
                    self.assertFalse(name.startswith((".git/", "localization/", "scripts/", "tests/", "hosting/", "dist/")))
                    self.assertNotIn(".htpasswd", name)
                    self.assertEqual(archive.read(name), (ROOT / name).read_bytes())


if __name__ == "__main__":
    unittest.main()
