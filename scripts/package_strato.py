#!/usr/bin/env python3
"""Create an upload ZIP with only the public static site and .htaccess."""

import argparse
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from localize import LANGUAGES, PAGES, build, route


def package(destination):
    build()
    files = {ROOT / name for name in (".htaccess", "favicon.svg", "social-preview.png")}
    files.update(ROOT / "assets/cv" / f"georg-szekely-{language}.pdf" for language in LANGUAGES)
    for language in LANGUAGES:
        files.update(ROOT / route(language, page).lstrip("/") / "index.html" for page in PAGES)
    for directory in ("_astro", "assets"):
        files.update(path for path in (ROOT / directory).rglob("*") if path.is_file())
    for path in files:
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing or unsafe deployment file: {path}")
    destination = destination.resolve()
    if destination.is_relative_to(ROOT) and not destination.is_relative_to(ROOT / "dist"):
        raise ValueError("Inside this repository, save generated archives only under dist/.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(destination, "w", ZIP_DEFLATED) as archive:
        for path in sorted(files):
            info = ZipInfo.from_file(path, path.relative_to(ROOT).as_posix())
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes())
    print(f"Created {destination} with {len(files)} public files, including .htaccess.")
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist/mindnet-strato.zip")
    args = parser.parse_args()
    package(args.output)
