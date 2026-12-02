#!/usr/bin/env python3
"""Check the edition ownership and source addresses of the earlier RH reading records."""
import argparse
from collections import Counter
from graphlib import TopologicalSorter
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RECORD = DATA / "record"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(value, context):
    if not value:
        raise ValueError(context)


def digest(raw):
    return sha256(raw).hexdigest()


def normalize(text):
    return " ".join(text.split())


def span(lines, bounds, context):
    first, last = bounds
    require(1 <= first <= last <= len(lines), f"{context}: invalid inclusive line range {bounds}")
    return lines[first - 1:last]


def ids(rows, key):
    names = [r[key] for r in rows]
    require(len(names) == len(set(names)), f"duplicate {key} in {names[:2]}…")
    return set(names)


def make_guide(outline, guides, graph, comparisons):
    glossary = [{k: row[k] for k in ("term", "tex", "definition", "convention")}
                for row in guides["glossary"]]
    route = []
    for stop in graph["route"]:
        key = stop["anchor_id"]
        if key in outline["claims"]:
            title = outline["claim_titles"][key]
            if "pdf" in outline["claims"][key]:
                page = outline["claims"][key]["pdf"]["page"]
            else:
                pages = {c["original_pdf_page"] for c in comparisons if c["anchor_id"] == key}
                require(len(pages) == 1, f"{key}: missing or ambiguous original display page")
                page = pages.pop()
        else:
            title = outline["passages"][key]["title"]
            page = outline["passages"][key]["pdf"]["page"]
        row = {k: stop[k] for k in ("n", "anchor_id", "statement", "explanation")}
        route.append({**row, "title": title, "original_pdf_page": page})
    return {"glossary": glossary, "route": route}


def check_graphs(db, anchors, declared, bibkeys):
    for name in ("argument-graph", "proof-map"):
        graph = db[name]
        nodes = ids(graph["nodes"], "id")
        allowed = anchors | ({graph["goal"]} if name == "argument-graph" else set())
        require(nodes <= allowed, f"{name}: unknown nodes {nodes - allowed}")
        edges = graph["edges"]
        ids(edges, "id")
        pairs = set()
        prerequisites = TopologicalSorter()
        for edge in edges:
            u, v = edge["from"], edge["to"]
            require(u in nodes and v in nodes and u != v, edge["id"])
            require((u, v) not in pairs, f"{name}: repeats {u} → {v}")
            pairs.add((u, v))
            if (edge.get("main") or
                (name == "argument-graph" and edge["relation"] in {"proves", "uses", "bounds", "chooses"})):
                prerequisites.add(v, u)
        order = list(prerequisites.static_order())
        require(graph["counts"]["nodes"] == len(nodes), f"{name}: stale node count")
        if name == "argument-graph":
            listed = {n["id"]: n for n in graph["nodes"]}
            require(nodes == {key for pair in pairs for key in pair}, f"{name}: endpoint coverage")
            require({r["main_order"] for r in listed.values() if r["main_order"] is not None}
                    == set(range(len(order))), f"{name}: incomplete topological order")
            reachable = {graph["goal"]}
            main = [e for e in edges if e["relation"] in {"proves", "uses", "bounds", "chooses"}]
            for e in sorted(main, key=lambda e: listed[e["to"]]["main_order"], reverse=True):
                require(listed[e["from"]]["main_order"] < listed[e["to"]]["main_order"], e["id"])
                if e["to"] in reachable:
                    reachable.add(e["from"])
            require(reachable == {k for k, r in listed.items() if r["reaches_goal"]}, "goal reachability")
            require(graph["counts"]["reach_goal"] == len(reachable - {graph["goal"]}) and
                    graph["counts"]["inference_edges"] == len(main), "argument-graph counts")
        require(graph["counts"]["edges"] == len(edges), f"{name}: stale edge count")
    graph = db["argument-graph"]
    require([r["n"] for r in graph["route"]] == list(range(1, len(graph["route"]) + 1)),
            "reading route out of order")
    for row in graph["route"]:
        require(row["anchor_id"] in anchors, row["anchor_id"])
        for ref in row["lean"]:
            require(ref.get("library") == "Mathlib" or ref.get("key") in declared, ref)
    for row in graph["theses"]:
        require(set(row["anchors"]) <= anchors, "unknown thesis anchor")

    evidence = db["evidence-graph"]["edges"]
    ids(evidence, "id")
    fidelity = {}
    for edge in evidence:
        pair = (edge["from"], edge["to"], edge["kind"])
        require(fidelity.setdefault(pair, edge["fidelity"]) == edge["fidelity"],
                f"conflicting reports for {pair}")
        for key in pair[:2]:
            kind, name = key.split(":", 1)
            if kind == "anchor":
                require(name in anchors, key)
            elif kind == "lean":
                require(name in declared, key)
            elif kind == "ref":
                require(name in bibkeys, key)
            else:
                require(kind == "mathlib" and name, key)
    require(dict(Counter(r["kind"] for r in evidence)) == db["evidence-graph"]["counts"],
            "stale evidence counts")
    return len(fidelity)


def check_declarations(rows, sources, lean_source):
    lean = sources["lean"]
    blobs = sources["declaration_modules"]
    module_lines = {}
    require(set(blobs) == {r["path"] for r in rows.values()}, "declaration module inventory")
    if lean_source:
        for path, expected in blobs.items():
            project_path = path.removeprefix("grh/") if (lean_source / "lean-toolchain").is_file() else path
            raw = (lean_source / project_path).read_bytes()
            git_blob = sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
            require(git_blob == expected, f"wrong source revision for {path}")
            module_lines[path] = raw.decode().splitlines()
    for name, row in rows.items():
        path = row["path"]
        a, b = row["lines"]
        url = f"{lean['repository']}/blob/{lean['revision']}/{path}#L{a}-L{b}"
        require(a >= 1 and b >= a and row["url"] == url and row["statement"],
                f"{name}: invalid declaration address")
        if lean_source:
            statement = normalize(" ".join(span(module_lines[path], [a, b], name)))
            require(normalize(row["statement"]) in statement, f"{name}: statement absent from lines")
            require(name.split(".")[-1] in statement, f"{name}: name absent from lines")


def check_original(db, raw, sources):
    require(digest(raw) == sources["outline"]["tex"]["sha256"], "wrong original TeX version")
    lines = raw.decode().splitlines(keepends=True)
    for key, row in db["outline"]["passages"].items():
        loc = row["tex"]
        text = "".join(span(lines, loc["lines"], key))
        require(digest(text.encode()) == loc["sha256"], f"{key}: changed original passage")
    for row in db["phrase-ties"]["ties"]:
        text = normalize("".join(span(lines, row["tex_lines"], row["id"])))
        if "selector" in row:
            s = row["selector"]
            require(s["form"] == "normalized-line-span" and 0 <= s["start"] < s["end"] <= len(text),
                    f"{row['id']}: invalid phrase offsets")
            selected = text[s["start"]:s["end"]]
            require(digest(selected.encode()) == s["text_sha256"], f"{row['id']}: phrase digest changed")
        else:
            require(normalize(row["phrase"]) in text, f"{row['id']}: original phrase missing")
    for row in db["result-comparisons"]["results"]:
        chunk = normalize("".join(span(lines, row["original_tex_lines"], row["result_id"])))
        require(normalize(row["original_quote"]) in chunk, row["result_id"])
    for edge in db["argument-graph"]["edges"]:
        for bounds in edge["stated_in"]:
            span(lines, bounds, edge["id"])


def check_full(db, raw, sources):
    require(digest(raw) == sources["full_tex_sha256"], "wrong full-edition source version")
    lines = raw.decode().splitlines()
    for rows, quote, bounds, identifier in (
        (db["adapted-layer"]["notes"], "quote", "tex_lines", "id"),
        (db["adapted-layer"]["ties"], "quote", "tex_lines", "id"),
        (db["literature-ties"]["ties"], "quote", "tex_lines", "id"),
        (db["result-comparisons"]["results"], "adapted_quote", "adapted_tex_lines", "result_id"),
    ):
        for row in rows:
            if not row.get(quote):
                require(row.get("anchor_id") and not row.get(bounds), row[identifier])
                continue
            loc = span(lines, row[bounds], row[identifier])
            require(normalize(row[quote]) in normalize(" ".join(loc)), f"{row[identifier]}: full quote missing")


def check_calculations(sources):
    path = RECORD / "calculation-index.json"
    require(digest(path.read_bytes()) == sources["calculation_index_sha256"], "historical calculation index")
    index = read(path)
    archive = RECORD / "calculations/archive.json"
    require(digest(archive.read_bytes()) == sources["archived_calculations_sha256"], "archival member index")
    for name, entry in read(archive).items():
        require(entry["sha256"] == sources["calculation_files"].get(name), f"archival source mismatch: {name}")
    files = {name for entry in index.values() for name in entry["files"] + entry.get("related_files", [])}
    url_path = RECORD / "url-checks.json"
    require(digest(url_path.read_bytes()) == sources["url_checks_sha256"], "link-check record digest")
    observed = read(url_path)["links"]
    urls = {url for entry in index.values() for url in entry.get("urls", [])}
    require(urls == set(observed), "historical external URL inventory")
    for url in urls:
        require(urlsplit(url).scheme == "https", f"unexpected source URL: {url}")
    for parent, children in sources.get("calculation_file_dependencies", {}).items():
        require(parent in files, f"unknown source for archived dependency: {parent}")
        files.update(children)
    require(files == set(sources["calculation_files"]), "incomplete historical calculation index")
    for name in files:
        require((name.startswith(("paper/calculations/", "data/record/calculations/")) or name == "data/original/witnesses.json") and ".." not in Path(name).parts,
                f"invalid calculation source: {name}")
        require(digest((ROOT / name).read_bytes()) == sources["calculation_files"][name], f"changed calculation: {name}")

    checker = RECORD / "calculations/theta_valuation_checks.py"
    replay = subprocess.run([sys.executable, "-I", str(checker)], check=True, capture_output=True, timeout=60)
    expected = checker.with_suffix(".output.json").read_bytes()
    require(replay.stdout == expected, "theta coefficient output differs from the deposited result")


def check(args):
    sources = read(RECORD / "sources.json")
    check_calculations(sources)
    db = {}
    for name, record in sources["records"].items():
        path = RECORD / name
        raw = path.read_bytes()
        require(digest(raw) == record["sha256"], f"record bytes changed: {name}")
        doc = json.loads(raw)
        db[path.stem] = doc
        if "adapted_edition_sha256" in doc:
            expected = "round6_tex_sha256" if record["owner"] == "round6-and-outline" else "full_tex_sha256"
            require(doc["adapted_edition_sha256"] == sources[expected], f"{name}: wrong edition")
    outline = db["outline"]
    require(outline["paper"] == sources["outline"] and outline["lean"] == sources["lean"], "outline sources")
    require(db["adapted-layer"]["edition"]["sha256"] == sources["full_tex_sha256"], "full edition identity")
    ann = db["annotations"]
    require(ann["paper_sha256"] == sources["outline"]["pdf"]["sha256"] and
            ann["tex_sha256"] == sources["outline"]["tex"]["sha256"] and
            ann["lean_revision"] == sources["lean"]["revision"], "annotation identities")
    anchors = ids(ann["annotations"], "anchor_id")
    declarations = read(DATA / "declarations.json")
    require(digest((DATA / "declarations.json").read_bytes()) == sources["declarations_sha256"],
            "declaration inventory digest")
    check_declarations(declarations, sources, args.lean_source)
    declared = set(outline["declarations"])
    require(declared == {r["catalogue_key"] for r in declarations.values() if r["catalogue_key"]},
            "declaration index keys disagree with original outline")
    known_lean_links = declared | set(declarations)
    for name, doc in db.items():
        for key in re.findall(r"\(#lean:([^\s()]+)\)", json.dumps(doc, ensure_ascii=False)):
            require(key in known_lean_links, f"{name}: unresolved Lean link {key}")
    for row in ann["annotations"]:
        require(set(row.get("lean_ids", [])) <= declared, row["anchor_id"])
        require(all(c["anchor_id"] in anchors for c in row.get("connects", [])), row["anchor_id"])
    for row in db["phrase-ties"]["ties"]:
        require(row["anchor_id"] in anchors and (row["lean"]["key"] in declared or
                row["lean"].get("library") == "Mathlib"), row["id"])
    for row in db["literature-ties"]["ties"]:
        require(not row.get("anchor_id") or row["anchor_id"] in anchors, row["id"])
    for row in db["result-comparisons"]["results"]:
        require(not row.get("anchor_id") or row["anchor_id"] in anchors, row["result_id"])
    for row in db["adapted-layer"]["ties"]:
        require(row["lean_name"] in declarations, row["id"])
    bibkeys = {r["ref"] for r in db["literature-ties"]["ties"]}
    pairs = check_graphs(db, anchors, declared, bibkeys)
    guide = make_guide(outline, db["guides"], db["argument-graph"], db["result-comparisons"]["results"])
    if args.write_guide:
        (DATA / "guide.json").write_text(json.dumps(guide, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    else:
        require(guide == read(DATA / "guide.json"), "guide changed: run tools/check_record.py --write-guide")
    check_full(db, args.full_tex.read_bytes(), sources)
    if args.original_tex:
        check_original(db, args.original_tex.read_bytes(), sources)
    print(f"Checked {len(db)} historical record sets, {len(anchors)} outline anchors, "
          f"{len(declarations)} declaration addresses and {pairs} distinct directed evidence relations.")
    print("Replayed 104 model theta coefficients and 7,000 factorial/digit-sum identities.")
    print("Verified full-edition quotations. Original TeX " +
          ("verified." if args.original_tex else "requires --original-tex for replay."))
    if args.lean_source:
        print(f"Verified source statements in {len(sources['declaration_modules'])} pinned Lean modules.")
    else:
        print("Rechecking Lean statements against module bytes requires --lean-source.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full-tex", type=Path, default=ROOT / "paper/Rubinstein-full-edition.tex")
    original = ROOT / "build/reference/v1.5.7/rh-outline.tex"
    parser.add_argument("--original-tex", type=Path, default=original if original.is_file() else None)
    parser.add_argument("--lean-source", type=Path, default=ROOT / "lean", help="grh-lean checkout or its grh project (default: lean/)")
    parser.add_argument("--write-guide", action="store_true", help="regenerate data/guide.json")
    try:
        check(parser.parse_args())
    except (ValueError, KeyError, TypeError, OSError) as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
