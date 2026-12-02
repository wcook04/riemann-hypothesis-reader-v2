#!/usr/bin/env python3
"""Prepare editable edition sources or check a review copy without modifying the published edition."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import check_backend as backend

SHORT = "paper/Rubinstein-short.tex"
INPUTS = (SHORT, "data/rows.json", "data/expansions.json")
ENV = re.compile(r"\\(begin|end)\{([^}]+)\}")
REF = re.compile(r"\\(?:eq|c|C|auto|page)?ref\{([^}]+)\}")
CITE = re.compile(r"\\cite[pt]?\*?(?:\[[^\]]*\])*\{([^}]+)\}")
RELATIONS = {"same", "special_case", "different_normalisation", "analogue", "stronger_needed"}


def pins(root):
    return {name: backend.digest(root / name) for name in INPUTS}


def copy_inputs(src, out):
    for name in INPUTS:
        dest = out / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / name, dest)


def environments(text, name, document=False):
    stack = []
    opened = 0
    for kind, env in ENV.findall(backend.uncomment(text)):
        if kind == "begin":
            stack.append(env)
            opened += env == "document"
        elif not stack or stack.pop() != env:
            raise ValueError(f"{name}: unmatched end of {env}")
    backend.check(not stack, f"{name}: unclosed environments {stack}")
    backend.check(opened == int(document), f"{name}: unexpected number of document environments")


def coverage(base_rows, proposed, historical, anchors):
    dropped = {(r["layer"], r["id"]) for r in proposed["dropped"] if (r.get("reason") or "").strip()}
    layer_names = {"notes": "adapted_notes", "ties": "adapted_ties", "literature_ties": "literature_ties"}
    placed = {kind: {r["id"] for r in proposed[kind]} for kind in backend.KINDS}
    for kind, layer in layer_names.items():
        for r in base_rows[kind]:
            backend.check(r["id"] in placed[kind] or (layer, r["id"]) in dropped,
                          f"{r['id']}: removed without a recorded reason")
    original_only = 0
    for r in historical:
        if not r.get("quote"):
            backend.check(r.get("tex_lines") is None and r.get("anchor_id") in anchors,
                          f"{r['id']}: missing original anchor for a literature tie")
            original_only += 1
        else:
            backend.check(r["id"] in placed["literature_ties"] or ("literature_ties", r["id"]) in dropped,
                          f"{r['id']}: full-edition literature tie omitted")
    return original_only


def references(text, labels, bibliography, owner):
    clean = backend.uncomment(text)
    missing = set(REF.findall(clean)) - labels
    cites = {key.strip() for group in CITE.findall(clean) for key in group.split(",")}
    backend.check(not missing, f"{owner}: unresolved references {sorted(missing)}")
    backend.check(cites <= bibliography, f"{owner}: unresolved citations {sorted(cites - bibliography)}")


def validate(root, base_rows):
    data = root / "data"
    tex = (root / SHORT).read_text()
    lines = tex.splitlines(keepends=True)
    ranges = {s["section"]: s["tex_lines"] for s in backend.read(data / "sections.json")}
    sections = {key: "".join(lines[a-1:b]) for key, (a, b) in ranges.items()}
    offsets = {key: a for key, (a, _) in ranges.items()}
    exps = backend.read(data / "expansions.json")
    rows = backend.read(data / "rows.json")
    layer = backend.read(data / "short-layer.json")
    environments(tex, "short paper", document=True)
    printed = backend.LABEL.findall(backend.uncomment(tex))
    exp_labels = [k for x in exps for k in backend.LABEL.findall(backend.uncomment(x["tex"]))]
    duplicates = sorted(k for k, n in Counter(printed + exp_labels).items() if n > 1)
    backend.check(not duplicates, f"duplicate labels: {duplicates}")
    sbib = set(backend.BIB.findall(backend.uncomment(tex)))
    fbib = set(backend.BIB.findall(backend.uncomment((root / "paper/Rubinstein-full-edition.tex").read_text())))
    decls = backend.read(data / "declarations.json")
    proof = backend.LeanSources(ROOT / "lean")
    direct = backend.verify_direct_links("short paper", tex, decls, proof)
    backend.same_unique_ids(exps, layer["expansions"], "expansions")
    references(tex, set(printed), sbib, "short paper")
    labels = set(printed + exp_labels)
    for x in exps:
        backend.unique_span(sections[x["section"]], x["anchor_quote"], x["id"])
        environments(x["tex"], x["id"])
        references(x["tex"], labels, fbib, x["id"])
        direct += backend.verify_direct_links(x["id"], x["tex"], decls, proof)
    targets = {"short": {"labels": set(printed), "citations": sbib},
               "expansions": {"labels": set(exp_labels), "citations": fbib}}
    backend.verify_rows((rows, layer, exps), sections, offsets, tex, decls, targets, backend.original_pages(root))
    for row in rows["ties"]:
        name = row["lean_name"]
        declaration = decls[name]
        proof.check_range(declaration.get("qualified_name", name), declaration["path"], row["lines"])
    for row in rows["literature_ties"]:
        backend.check(row["relation"] in RELATIONS, f"{row['id']}: unknown literature relation")
    anchors = {r["anchor_id"] for r in backend.read(data / "record/annotations.json")["annotations"]}
    originals = coverage(base_rows, rows, backend.read(data / "record/literature-ties.json")["ties"], anchors)
    return {
        "sections": len(sections),
        "expansions": len(exps),
        "original_only_literature_ties": originals,
        "lean_source_links": direct,
        **{kind: len(rows[kind]) for kind in backend.KINDS},
    }


def check(overlay):
    with TemporaryDirectory(prefix="rh-review-") as folder:
        stage = Path(folder)
        for name in ["paper", "data"]:
            shutil.copytree(ROOT / name, stage / name)
        current = pins(stage)
        baseline_rows = backend.read(stage / "data/rows.json")
        if overlay:
            backend.check(backend.read(overlay / "base.json") == current,
                          "Review copy was prepared against another edition. Prepare a new copy and rebase the edits.")
            copy_inputs(overlay, stage)
        proposed = pins(stage)
        subprocess.run([sys.executable, str(ROOT / "paper/refresh.py"), "--root", str(stage)], check=True,
                       stdout=subprocess.DEVNULL)
        return {"base": current, "proposed": proposed, "checked": validate(stage, baseline_rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--prepare", type=Path, metavar="NEW_FOLDER", help="create a pinned editable copy")
    options.add_argument("--proposal", type=Path, metavar="FOLDER", help="check an edited review copy")
    args = parser.parse_args()
    try:
        if args.prepare:
            args.prepare.mkdir(parents=True, exist_ok=False)
            copy_inputs(ROOT, args.prepare)
            (args.prepare / "base.json").write_text(json.dumps(pins(args.prepare), indent=2) + "\n")
        else:
            print(json.dumps(check(args.proposal), indent=2))
    except (OSError, KeyError, TypeError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Review failed: {exc}\n")


if __name__ == "__main__":
    main()
