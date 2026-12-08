"""Walk the exported paper and check that each annotation and expansion opens from the HTML."""

import argparse
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urlsplit


class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.marks = Counter()
        self.math = 0
        self.katex = 0
        self.errors = []
        self.targets = set()

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        classes = attr.get("class", "").split()
        if tag == "button" and "data-anchor" in attr:
            self.marks[attr["data-anchor"]] += 1
            if not attr.get("aria-label"):
                self.errors.append("unlabelled evidence control")
        if tag == "math":
            self.math += 1
        if tag == "span" and "katex-html" in classes and attr.get("aria-hidden") == "true":
            self.katex += 1
        if tag == "span" and "math" in classes:
            self.errors.append("unrendered formula")
        if tag == "merror" or "katex-error" in classes:
            self.errors.append("formula failed to render")
        if attr.get("data-target-id") and attr.get("data-target-kind") in ("section", "expansion"):
            self.targets.add((attr["data-target-kind"], attr["data-target-id"]))


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_source_views(site, index):
    data = site / "data"
    library = read(data / "lean/index.json")
    declarations = library["declarations"]
    citations = read(data / "declarations.json")
    assert citations.keys() <= declarations.keys()
    assert all(name in declarations for name in library["aliases"].values())
    outline_notes = read(data / "record/outline.json")["lean_notes"]
    proof_notes = {
        f"proof:{name}:{note['lines'][0]}-{note['lines'][1]}": note
        for name, record in citations.items()
        for note in record.get("proof_notes", [])
    }
    for item in index["expansions"]:
        assert item.get("explanation", "").strip(), item["id"]
        explanation = Markup()
        explanation.feed(item["explanationHtml"])
        assert not explanation.errors, (item["id"], explanation.errors)
        assert explanation.math == explanation.katex, item["id"]
    counted_notes = set()
    for module in set(declarations.values()):
        bundle = read(data / "lean/modules" / (module + ".json"))
        assert bundle["name"] == module
        line_count = len(bundle["source"].splitlines())
        for name, decl in bundle["declarations"].items():
            assert declarations[name] == module
            first, last = decl["declarationLines"]
            assert 1 <= first <= decl["lines"][0] <= decl["lines"][1] <= last <= line_count, name
            cited = citations.get(name, {})
            if qualified := cited.get("qualified_name"):
                original = bundle["declarations"][qualified]
                assert decl["declarationLines"] == original["declarationLines"], (module, name)
                for key in ("notes", "short", "original", "uses", "usedBy", "trails"):
                    assert decl[key] == original[key], (module, name, key)
            assert decl["title"].strip() and decl["summary"].strip(), (module, name)
            for note in decl["notes"]:
                if note["id"] in proof_notes:
                    lo, hi = note["lines"]
                    assert first <= lo <= hi <= last, (module, name, note["id"])
                    assert {k: v for k, v in note.items() if k != "id"} == proof_notes[note["id"]]
                counted_notes.add(note["id"])
            assert all(link["name"] in declarations for link in decl["uses"] + decl["usedBy"])
    assert counted_notes == outline_notes.keys() | proof_notes.keys()

    questions = read(data / "questions.json")
    prompts = read(data / "section-questions.json")
    wording = {q["key"]: q["question"] for q in questions["questions"]}
    ids = set(wording)
    assert prompts.keys() == questions["by"]["section"].keys()
    for section, keys in questions["by"]["section"].items():
        assert prompts[section] == {
            "count": len(keys),
            "prompts": [{"key": key, "question": wording[key]} for key in keys[:3]],
        }, section
    assert len(ids) == len(questions["questions"])
    for group, keys in questions["by"].items():
        valid = index["rowLocations"].keys() if group == "record" else {
            doc["id"] for doc in index[group + "s"]
        }
        assert keys.keys() <= valid
        assert all(set(qids) <= ids for qids in keys.values())
    for q in questions["questions"]:
        answer = read(data / q["file"])
        assert answer["key"] == q["key"] and answer["source"].startswith("#")
        assert answer.get("answer") or answer.get("answerHtml")
    comparisons = read(data / "comparison-links.json")
    result_ids = {r["result_id"] for r in read(data / "record/result-comparisons.json")["results"]}
    for label, target in comparisons.items():
        assert target["owner"] == index["labels"][label]["id"], label
        assert all(item["id"] in result_ids for item in target["results"])
    certificates = read(data / "certificates.json")
    files = [certificates["receipt"], *(card["evidence"] for card in certificates["cards"].values() if card.get("evidence"))]
    assert all((site / file).is_file() for file in files)
    print(f"Checked {len(ids)} question destinations and {len(counted_notes)} annotated Lean line ranges.")


def context_destinations(data):
    graphs = {}
    for kind, filename in (("argument", "argument-graph"), ("proof", "proof-map"), ("evidence", "evidence-graph")):
        graph = read(data / "record" / (filename + ".json"))
        graphs[kind] = {node["id"] for node in graph.get("nodes", [])} | {
            edge[end] for edge in graph["edges"] for end in ("from", "to")
        }
    return (graphs, read(data / "original/anchors.json")["pdf_marks"]["marks"],
            read(data / "lean/index.json")["declarations"])


def check_context(site, doc, index, destinations):
    graphs, original_marks, lean_names = destinations
    owner = doc["id"]
    context = read(site / "data/context" / (owner + ".json"))
    assert context["owner"] == owner and context["anchors"].keys() == doc["anchors"].keys(), owner
    expansions = {row["id"] for row in index["expansions"]}
    for anchor, groups in context["anchors"].items():
        mark = doc["anchors"][anchor]
        selections = set(mark["records"] + mark["expansions"])
        assert groups.keys() == {"notes", "lean", "maps", "original", "expansions", "sources"}, (owner, anchor)
        for items in groups.values():
            for item in items:
                assert item["records"] and set(item["records"]) <= selections, (owner, anchor, item)
                assert item["basis"] in ("exact", "surrounding", "section") and item["via"], (owner, anchor)
        assert all(row["id"] in doc["records"] for row in groups["notes"]), (owner, anchor)
        assert all(row["name"] in lean_names for row in groups["lean"]), (owner, anchor)
        assert all(row["id"] in graphs[row["kind"]] for row in groups["maps"]), (owner, anchor)
        assert all(row["id"] in original_marks for row in groups["original"]), (owner, anchor)
        assert all(row["id"] in expansions for row in groups["expansions"]), (owner, anchor)


def check(site):
    index = read(site / "data/reader.json")
    owners = {(kind, row["id"]) for kind, group in (("section", "sections"), ("expansion", "expansions"))
              for row in index[group]}
    destinations = context_destinations(site / "data")
    overview = index["overview"]
    assert len(set(overview["nodes"])) == len(overview["nodes"]) == 14
    for node in overview["nodes"]:
        assert node in overview["routes"] and node in overview["titles"], node
    section_ids = {section["id"] for section in index["sections"]}
    assert "front" not in overview["bySection"]
    for section, position in overview["bySection"].items():
        assert section in section_ids and position["node"] in overview["nodes"], section
        if position["exact"]:
            target = overview["routes"][position["node"]]
            assert target["kind"] == "section" and target["id"] == section, section
    for target in overview["routes"].values():
        if record := target.get("record"):
            assert {key: target[key] for key in ("kind", "id", "anchor")} == index["rowLocations"][record]
        else:
            label = index["labels"][target["label"]]
            assert (target["kind"], target["id"]) == (label["kind"], label["id"])
    locations = {}
    opened = Counter()
    formulas = 0
    annotation_formulas = 0
    for group, kind in (("sections", "section"), ("expansions", "expansion")):
        for item in index[group]:
            doc = read(site / item["file"])
            owner = doc["id"]
            assert owner == item["id"], item["file"]
            check_context(site, doc, index, destinations)
            markup = Markup()
            markup.feed(doc["html"])
            annotations = Markup()
            assert markup.marks == Counter(doc["anchors"].keys()), f"{owner}: controls differ from the data"
            for anchor, entry in doc["anchors"].items():
                opened.update(entry["expansions"])
                for rid in entry["records"]:
                    assert rid in doc["records"] and rid not in locations, f"{owner}: misplaced record {rid}"
                    locations[rid] = {"kind": kind, "id": owner, "anchor": anchor}
            for rid, row in doc["records"].items():
                assert locations.get(rid, {}).get("id") == owner, f"{rid}: inaccessible"
                for field in ("html", "statementHtml", "referenceHtml"):
                    annotations.feed(row.get(field, ""))
                for qa in row.get("questionsHtml", []):
                    annotations.feed(qa["question"])
                    annotations.feed(qa["answer"])
            assert not markup.errors, (owner, markup.errors)
            assert not annotations.errors, (owner, annotations.errors)
            assert markup.math == markup.katex, f"{owner}: manuscript formula bypassed KaTeX HTML"
            assert annotations.math == annotations.katex, f"{owner}: annotation formula bypassed KaTeX HTML"
            targets = markup.targets | annotations.targets
            assert not targets - owners, (owner, targets - owners)
            annotation_formulas += annotations.math
            if kind == "expansion":
                annotation_formulas += markup.math
            else:
                formulas += markup.math
    assert locations == index["rowLocations"], "published deep links differ from the rendered anchors"
    assert opened == Counter(row["id"] for row in index["expansions"]), "each expansion needs a source control"
    for url in index["documents"].values():
        if not urlsplit(url).scheme:
            assert (site / url).read_bytes().startswith(b"%PDF-"), url
    for path in ("index.html", "data/search.json", "data/topics.json", "data/guide.json", "data/declarations.json", "data/original/anchors.json",
                 "data/record/annotations.json", "data/record/argument-graph.json", "data/record/result-comparisons.json"):
        assert (site / path).stat().st_size, path
    check_source_views(site, index)
    assert annotation_formulas, "no rendered annotation formulas"
    print(f"Checked {len(owners)} documents, {len(locations)} openable records, "
          f"{formulas} manuscript formulas and {annotation_formulas} annotation and expansion formulas in KaTeX.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", nargs="?", type=Path, default=Path(__file__).resolve().parents[1] / "build/site")
    check(parser.parse_args().site)
