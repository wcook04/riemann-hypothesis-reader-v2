#!/usr/bin/env python3
"""Rebuild the short paper and its linked supplement using Tectonic."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from refresh import refresh, section_parts

PAPER = Path(__file__).resolve().parent
DATA = PAPER.parent / "data"
SHORT = "Rubinstein-short"
SUPPLEMENT = "Rubinstein-expansions"
FULL = "Rubinstein-full-edition"
# The edition date fixes the PDF timestamps and trailer identifiers.
EDITION_EPOCH = "1796169600"  # 2026-12-02 00:00:00 UTC
LABEL = re.compile(r"\\label\{([^}]+)\}")


def compile_tex(tex: Path) -> None:
    subprocess.run(
        ["tectonic", "--keep-logs", "--keep-intermediates", "--synctex", tex.name],
        cwd=tex.parent,
        env={**os.environ, "SOURCE_DATE_EPOCH": EDITION_EPOCH, "TZ": "UTC"},
        check=True,
    )
    log = tex.with_suffix(".log").read_text()
    if re.search(r"(undefined references|Reference .+ undefined|Citation .+ undefined|Overfull \\[hv]box)", log):
        raise SystemExit(f"Resolve references or layout warnings in {tex.name} before publishing.")


def supplement_source(short: Path, expansions: list[dict]) -> str:
    text = short.read_text()
    lines, parts = section_parts(text)
    section_text = {name: " ".join("".join(lines[start:end]).split()) for name, _, start, end in parts}
    titles = {name: title or name for name, title, _, _ in parts}
    numbers = dict(re.findall(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}", short.with_suffix(".aux").read_text()))
    own = {label for item in expansions for label in LABEL.findall(item["tex"])}

    def resolve(content: str) -> str:
        def convert(match: re.Match) -> str:
            kind, label = match.groups()
            if label in own or label not in numbers:
                return match.group()
            return f"({numbers[label]})" if kind == "eqref" else numbers[label]
        return re.sub(r"\\(eqref|ref)\{([^}]+)\}", convert, content)

    def anchor(item: dict) -> str:
        phrase = " ".join(item["anchor_quote"].split())
        label = LABEL.search(phrase)
        if label and label[1] in numbers:
            kind = "equation" if label[1].startswith("eq:") else "statement"
            return f"{kind} {numbers[label[1]]}"
        if phrase.startswith(r"\begin{"):
            return re.sub(r"\\begin\{[^}]+\}\[([^]]+)\]", r"\1", phrase)
        if phrase.startswith(r"\paragraph{"):
            return phrase.removeprefix(r"\paragraph{").rstrip("}")
        if phrase.startswith(r"\lambda_") and phrase.count("$") % 2:
            phrase = "$" + phrase
        return resolve(phrase)

    def position(item: dict) -> tuple[int, int]:
        section = item["section"]
        quote = " ".join(item["anchor_quote"].split())
        return list(section_text).index(section), section_text[section].index(quote)

    preamble = text.split(r"\begin{document}", 1)[0]
    preamble = preamble[:preamble.index(r"\title[")] + r"\setlength{\emergencystretch}{3em}" + "\n"
    # The expansions preserve equation tags from several source sections. Give
    # PDF destinations independent identities when two displayed tags coincide.
    preamble = preamble.replace(r"\usepackage[colorlinks=", r"\usepackage[hypertexnames=false,colorlinks=")
    chapters = [preamble, r"\begin{document}", r"\title{Expansions of the short edition}",
                r"\maketitle",
                r"Each heading names a passage in the short edition. Equation and theorem numbers in references to the paper follow that edition.",
                r"Adapted from Michael O. Rubinstein's \href{https://hexagonmath.org/2611.01258v2}{outline} (v1.5.6, \href{https://creativecommons.org/licenses/by/4.0/}{CC BY 4.0}). This supplement accompanies Will Cook's reading edition and includes AI-assisted proofs, examples and source notes."]
    for item in sorted(expansions, key=position):
        chapters.append(r"\section{" + item["title"] + r"}\label{exp:" + item["id"] + "}")
        chapters.append(r"\noindent\emph{Opens at \lq\lq " + anchor(item) + "'' in " + titles[item["section"]] + ".}")
        chapters.append(resolve(item["tex"].strip()))
    full = (PAPER / "Rubinstein-full-edition.tex").read_text()
    bibliography = re.search(r"\\begin\{thebibliography\}.*?\\end\{thebibliography\}", full, re.S)
    if not bibliography:
        raise ValueError("Full edition bibliography missing")
    return "\n\n".join([*chapters, bibliography.group(), r"\end{document}", ""])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", type=Path, help="Retain TeX logs, auxiliary files and PDFs here.")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        build = args.build_dir.resolve() if args.build_dir else Path(tmp)
        if build == PAPER:
            raise SystemExit("Use a separate build directory for intermediate files.")
        build.mkdir(parents=True, exist_ok=True)
        short = build / f"{SHORT}.tex"
        shutil.copyfile(PAPER / short.name, short)
        compile_tex(short)
        supplement = build / f"{SUPPLEMENT}.tex"
        expansions = json.loads((DATA / "expansions.json").read_text())
        supplement.write_text(supplement_source(short, expansions))
        compile_tex(supplement)
        # Reuse the frozen full source to resolve every expansion's exact PDF page.
        # The full typesetting outputs stay in the scratch directory.
        full = build / f"{FULL}.tex"
        shutil.copyfile(PAPER / full.name, full)
        compile_tex(full)
        refresh(PAPER.parent, build)
        for source in (short.with_suffix(".pdf"), supplement, supplement.with_suffix(".pdf")):
            shutil.copyfile(source, PAPER / source.name)
        subprocess.run(
            [sys.executable, str(PAPER.parent / "tools/build_reader.py"), "--numbers-from", str(build)],
            check=True,
        )


if __name__ == "__main__":
    main()
