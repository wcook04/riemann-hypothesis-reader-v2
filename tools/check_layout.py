"""Check the public source tree, required release entry points and local documentation links."""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
FAMILIES = {"certificates", "lean", "data", "docs", "paper", "provenance", "tools", "web", ".github"}
ROOT_FILES = {"README.md", "AGENTS.md", "LICENSE", "NOTICE", "THIRD_PARTY.md", ".gitignore"}
REQUIRED = {
    "README.md", "LICENSE", "THIRD_PARTY.md", "docs/mathematical-status.md",
    "data/declarations.json", "data/rows.json", "data/sections.json", "data/guide.json",
    "data/review/round-8.json", "tools/site.py", "tools/check_backend.py",
    "tools/build_reader.py", "tools/check_record.py", "web/index.html", "web/package-lock.json",
    "paper/Rubinstein-short.tex", "paper/Rubinstein-short.pdf",
}


def check(index: bool) -> list[str]:
    names = ["git", "ls-files", "-z"]
    if not index:
        names += ["--cached", "--others", "--exclude-standard"]
    paths = {name.decode() for name in subprocess.check_output(names, cwd=ROOT).split(b"\0") if name}
    problems = [f"Missing {name}" for name in sorted(REQUIRED - paths)]
    for name in sorted(paths):
        parts = Path(name).parts
        if name not in ROOT_FILES and parts[0] not in FAMILIES:
            problems.append(f"Unknown root entry: {name}")
        if {"node_modules", "__pycache__", ".venv", ".DS_Store"} & set(parts) or name.lower().endswith((".pem", ".key")):
            problems.append(f"Generated or private file: {name}")
        if name.endswith(".md") and (len(parts) == 1 or parts[0] == "docs"):
            contents = (subprocess.check_output(["git", "show", ":" + name], cwd=ROOT) if index
                        else (ROOT / name).read_bytes()).decode()
            for target in re.findall(r"\]\(([^)\s]+)\)", contents):
                link = urlsplit(target)
                if not link.scheme and link.path:
                    local = (ROOT / Path(name).parent / unquote(link.path)).resolve()
                    if not local.is_relative_to(ROOT):
                        problems.append(f"{name} links outside the repository: {target}")
                    else:
                        rel = local.relative_to(ROOT).as_posix()
                        if rel != "." and rel not in paths and not any(p.startswith(rel + "/") for p in paths):
                            problems.append(f"Unresolved link in {name}: {target}")
    return problems


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", action="store_true", help="check precisely what is staged")
    issues = check(parser.parse_args().index)
    if issues:
        raise SystemExit("\n".join(issues))
    print("Public layout and documentation links pass.")
