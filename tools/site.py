"""Build the verified reader and its downloadable editions for a static HTTP server."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from build_certificate_view import build_certificate_view
from build_comparison_links import build_comparison_links
from build_lean_view import build_lean_view
from build_passage_context import build_passage_context
from build_questions import build_questions
from build_search import build_search

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
WEB = ROOT / "web"


def copy_documents(index: dict, site: Path) -> None:
    documents = index["documents"]
    for entry in documents.values() if isinstance(documents, dict) else documents:
        url = entry if isinstance(entry, str) else entry.get("url") or entry["href"]
        link = urlsplit(url)
        if link.scheme == "https" and link.netloc:
            continue
        rel = Path(link.path.removeprefix("./"))
        if link.netloc or link.scheme or rel.is_absolute() or ".." in rel.parts or rel.parts[:1] != ("paper",):
            raise ValueError(f"Unexpected document address: {url}")
        dest = site / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, dest)


def main() -> None:
    BUILD.mkdir(exist_ok=True)
    if not (WEB / "node_modules").is_dir():
        subprocess.run(["npm", "ci", "--no-audit", "--no-fund"], cwd=WEB, check=True)
    with tempfile.TemporaryDirectory(dir=BUILD) as tmp:
        site = Path(tmp) / "site"
        subprocess.run(["npm", "run", "build"], cwd=WEB, check=True)
        shutil.copytree(WEB / "dist", site)
        subprocess.run(
            [sys.executable, str(ROOT / "tools/build_reader.py"), "--out", str(site / "data")],
            cwd=ROOT, check=True,
        )
        for name in ("guide.json", "declarations.json", "topics.json"):
            shutil.copyfile(ROOT / "data" / name, site / "data" / name)
        for source in sorted((ROOT / "data/record").glob("*.json")):
            dest = site / "data/record" / source.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, dest)
        for name in ("LICENSE", "NOTICE", "THIRD_PARTY.md"):
            shutil.copyfile(ROOT / name, site / name)
        shutil.copytree(ROOT / "provenance/web-licenses", site / "provenance/web-licenses")
        original = site / "data/original"
        original.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / "data/original/anchors.json", original / "anchors.json")
        index = json.loads((site / "data/reader.json").read_text())
        copy_documents(index, site)
        build_passage_context(ROOT, site)
        build_lean_view(ROOT, site)
        build_questions(ROOT, site)
        build_search(ROOT, site)
        build_certificate_view(ROOT, site)
        build_comparison_links(ROOT, site)
        (site / ".nojekyll").touch()
        subprocess.run([sys.executable, str(ROOT / "tools/check_site.py"), str(site)], check=True)
        # Preserve the last working site if a build or a resource copy fails.
        current = BUILD / "site"
        old = Path(tmp) / "previous"
        if current.exists():
            os.replace(current, old)
        try:
            os.replace(site, current)
        except OSError:
            if old.exists():
                os.replace(old, current)
            raise
    print("Reader ready in build/site")


if __name__ == "__main__":
    main()
