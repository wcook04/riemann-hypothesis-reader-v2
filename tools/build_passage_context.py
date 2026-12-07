"""Build data/context/<owner>.json from verified source spans and authored associations.

Each document has owner, section, anchors. Each anchor has notes, lean, maps, original,
expansions and sources arrays. Empty means no supported link. Every item identifies
the selection IDs it applies to in records, including expansion-only selections.
basis is exact (attached, overlapping or explicitly cited), surrounding (an enclosing
result/proof or the expansion's documented source), or section. via identifies the
relation that supports each join. A formal verdict belongs to its named record.

notes entries point to owner + id in the reader's records. lean entries carry a
canonical name, catalogue_key, catalogue_name, cited_name, path, lines, role and
source edition. maps entries carry kind and canonical node id. A shared evidence
edge records its two endpoints, edge ID and historical fidelity. original entries
identify an original-outline mark, its title and PDF page. Enclosing result joins
record scope_edition, scope_owner and scope_lines. sources identify pinned Lean,
literature, outline citations, archived files or a full-edition source interval.
"""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
import re

from build_reader import THEOREMS, write_json
from check_backend import LABEL, check, digest, read, tex_lines

KINDS = ("notes", "lean", "maps", "original", "expansions", "sources")
BASIS = {"exact": 0, "surrounding": 1, "section": 2}
RESULTS = set(THEOREMS.split("|"))
ENVS = RESULTS | {"equation", "align", "gather", "proof"}
TOKEN = re.compile(r"\\(begin|end|label)\{([^}]+)\}")
MARKDOWN = re.compile(r"\]\(#(mark|lean):([^()\s]+)\)")
COMMENT = re.compile(r"(?<!\\)%[^\n]*")


@dataclass
class Scope:
    name: str
    start: int
    end: int = 0
    labels: list = field(default_factory=list)


def scopes(text):
    """Return complete source environments, with inner display labels kept separate."""
    visible = COMMENT.sub(lambda m: " " * len(m[0]), text)
    opened, finished = [], []
    for match in TOKEN.finditer(visible):
        event, name = match.groups()
        if event == "label":
            if opened:
                opened[-1].labels.append(name)
            continue
        if name not in ENVS:
            continue
        if event == "begin":
            opened.append(Scope(name, match.start()))
        elif opened and opened[-1].name == name:
            block = opened.pop()
            block.end = match.end()
            if name == "proof" and not block.labels:
                previous = next((s for s in reversed(finished) if s.end <= block.start), None)
                if previous and previous.name in RESULTS and not visible[previous.end:block.start].strip():
                    block.labels = list(previous.labels)
            finished.append(block)
    return sorted((s for s in finished if s.labels), key=lambda s: s.end - s.start)


def enclosing(blocks, start, end):
    return [s for s in blocks if s.start <= start < end <= s.end]


def overlap(a, b):
    return a["start"] < b["end"] and b["start"] < a["end"]


def graph_ids(graph):
    return {s["id"] for s in graph.get("nodes", [])} | {
        e[end] for e in graph["edges"] for end in ("from", "to")
    }


def expansion_source(expansion, full, offsets, blocks, sections, examples):
    source = expansion["source"]
    if not source.get("tex_lines"):
        return []
    a, b = source["tex_lines"]
    first, last = sections[source["section"]]
    check(first <= a <= b <= last, f"{expansion['id']}: incorrect full-edition section")
    start, end = offsets[a - 1], offsets[b]
    found = list(re.finditer(r"\s+".join(map(re.escape, source["quote"].split())), full[start:end]))
    check(len(found) == 1, f"{expansion['id']}: full-edition source locator changed")
    left, right = start + found[0].start(), start + found[0].end()
    quote = full[left:right]
    labels = [(k, [a, b]) for k in LABEL.findall(quote)]
    for block in enclosing(blocks, left, right):
        bounds = [bisect_right(offsets, block.start), bisect_right(offsets, block.end - 1)]
        labels.extend((label, bounds) for label in block.labels)
    if source["section"] == "sec-examples" and quote.startswith(r"\subsection"):
        # Appendix A.5 was repurposed. Verify the heading as well as the number.
        plain = " ".join(quote.replace(r"\times", " × ").replace("$", "").split())
        for key, row in examples.items():
            if "{" + row["pdf_anchor"] in plain:
                labels.append(("appendix:" + key, [a, b]))
    return labels


class Context:
    def __init__(self):
        self.items = {kind: {} for kind in KINDS}

    def add(self, category, selected, basis, via, **value):
        # Keep distinct source records, edge judgments, and paths; merge selection
        # IDs only when the entire displayed association has the same provenance.
        key = (basis, via, tuple((k, tuple(v) if isinstance(v, list) else v) for k, v in value.items()))
        items = self.items[category]
        if key not in items:
            items[key] = {**value, "basis": basis, "via": via, "records": []}
        records = items[key]["records"]
        if selected not in records:
            records.append(selected)

    def result(self):
        def rank(item):
            return (BASIS[item["basis"]], item.get("role") == "secondary",
                    item["basis"] == "section" and item["via"] not in {"outline-section", "full-source-section"})
        return {kind: sorted(rows.values(), key=rank)
                for kind, rows in self.items.items()}


class Sources:
    def __init__(self, root):
        data = root / "data"
        record = data / "record"
        self.declarations = read(data / "declarations.json")
        outline = read(record / "outline.json")
        self.aliases = {key: row[1] for key, row in outline["declarations"].items()}
        # Some original catalogue entries spell a namespace-relative declaration.
        # Link spellings only at the same pinned declaration head in the same file.
        locations = defaultdict(list)
        for name, rec in self.declarations.items():
            locations[(rec["path"], rec["lines"][0])].append(name)
        self.symbols = {}
        for names in locations.values():
            qualified = {self.declarations[name]["qualified_name"] for name in names
                         if self.declarations[name].get("qualified_name")}
            check(len(qualified) <= 1, f"conflicting qualified names: {names}")
            canonical = next(iter(qualified), max(names, key=len))
            check(all(name == canonical or canonical.endswith("." + name) for name in names),
                  f"ambiguous Lean names at the same declaration head: {names}")
            historical = [name for name in names if self.declarations[name]["catalogue_key"]]
            check(len(historical) <= 1, f"conflicting original catalogue IDs: {names}")
            source_key = canonical if canonical in names else max(names, key=len)
            for name in [*names, canonical]:
                self.symbols[name] = (canonical, historical[0] if historical else None, source_key)
        self.steps = {row["section"]: f"step:{n}" for n, row in enumerate(outline["steps"], 1)}
        self.passage_steps = {k: r["step"] for k, r in outline["passages"].items()}
        self.titles = dict(outline["claim_titles"])
        self.titles.update((k, r["title"]) for k, r in outline["passages"].items())
        self.titles.update((f"step:{n}", r["heading"]) for n, r in enumerate(outline["steps"], 1))
        self.titles["appendix"] = outline["appendix"]["title"]
        self.examples = outline["appendix"]["examples"]
        self.titles.update(("appendix:" + k, r["title"]) for k, r in self.examples.items())
        self.original = {a["anchor_id"]: a for a in read(record / "annotations.json")["annotations"]}
        self.marks = read(data / "original/anchors.json")["pdf_marks"]["marks"]
        self.mapped = {n["id"]: n["maps_from"] for n in read(record / "adapted-layer.json")["notes"]
                       if n.get("maps_from")}
        self.old_literature = {r["id"]: r for r in read(record / "literature-ties.json")["ties"]}
        self.files = read(record / "calculation-index.json")
        self.graphs = {}
        for name, filename in (("argument", "argument-graph"), ("proof", "proof-map"), ("evidence", "evidence-graph")):
            graph = read(record / (filename + ".json"))
            self.graphs[name] = graph_ids(graph)
            if name == "argument":
                self.route = [s["anchor_id"] for s in graph["route"]]
            if name == "evidence":
                self.formal = defaultdict(list)
                for edge in graph["edges"]:
                    if edge["from"].startswith("lean:") and edge["to"].startswith("anchor:"):
                        self.formal[edge["from"]].append(edge)

    def lean(self, context, selected, reference, basis, via, role, **detail):
        spelling = self.aliases.get(reference, reference)
        check(spelling in self.symbols, f"{selected}: missing declaration for {reference}")
        name, old, source_key = self.symbols[spelling]
        rec = self.declarations[source_key]
        original = self.declarations[old] if old else {}
        context.add("lean", selected, basis, via, name=name, catalogue_key=original.get("catalogue_key"),
                    catalogue_name=old, cited_name=reference,
                    title=rec.get("title") or original.get("title"),
                    summary=rec.get("summary") or original.get("summary"),
                    path=rec["path"], lines=rec["lines"], role=role, **detail)
        catalogue = original.get("catalogue_key")
        if role == "primary":
            context.add("sources", selected, basis, via, kind="lean", id=name, owner="lean",
                        url=rec["url"], lines=rec["lines"], record=detail["record"])
        key = "lean:" + str(catalogue)
        if key in self.graphs["evidence"]:
            context.add("maps", selected, basis, via, kind="evidence", id=key, **detail)
        return key

    def mark(self, context, selected, key, basis, via, **detail):
        if key not in self.marks:
            return
        page = self.marks[key]["boxes"][0][0]
        context.add("original", selected, basis, via, id=key, title=self.titles[key], page=page, **detail)
        for name, ids in self.graphs.items():
            node = "anchor:" + key if name == "evidence" else key
            if node in ids:
                context.add("maps", selected, basis, via, kind=name, id=node, **detail)
        original = self.original.get(key, {})
        if original.get("evidence") and basis != "section":
            context.add("sources", selected, basis, via, kind="outline-citations", owner="outline", id=key)
            for citation in original["evidence"]:
                files = self.files.get(citation["locator"], {})
                for field, relation in (("files", "cited-file"), ("related_files", "related-calculation")):
                    for path in files.get(field, []):
                        context.add("sources", selected, basis, relation, kind="supplement",
                                    owner="outline", id=path, original=key)
        if basis != "section":
            return original.get("lean_ids", [])


def build_passage_context(root, site):
    data = root / "data"
    layer = read(data / "short-layer.json")
    index = read(site / "data/reader.json")
    check(index["edition"] == layer["edition"]["sha256"] == digest(root / "paper/Rubinstein-short.tex"),
          "wrong short-edition source")
    check(layer["adapted_edition_sha256"] == digest(root / "paper/Rubinstein-full-edition.tex"),
          "wrong full-edition source")
    sources = Sources(root)
    short = (root / "paper/Rubinstein-short.tex").read_text().splitlines(keepends=True)
    full = (root / "paper/Rubinstein-full-edition.tex").read_text()
    full_lines = full.splitlines(keepends=True)
    line_offsets = [0]
    for line in full_lines:
        line_offsets.append(line_offsets[-1] + len(line))
    full_scopes = scopes(full)
    parts = {row["section"]: row for row in read(data / "sections.json")}
    exps = {e["id"]: e for e in layer["expansions"]}
    full_sections = {s["name"]: s["lines"] for s in read(data / "record/adapted-layer.json")["edition"]["sections"]}
    origins = {eid: expansion_source(exp, full, line_offsets, full_scopes, full_sections, sources.examples)
               for eid, exp in exps.items()}
    section_origins = {row["section"]: sources.mapped[row["id"]] for row in layer["notes"]
                       if row.get("section") and row["quote"].startswith(r"\section")
                       and sources.mapped.get(row["id"]) == "appendix"}
    retained = {}
    for source in layer["coverage"]:
        label = source["label"]
        location = index["labels"].get(label, {})
        if (source["fate"] in {"kept", "shortened"} and source["where"] == label and location.get("kind") == "section"
            or source["fate"] == "expansion" and source["where"] == location.get("id") and location.get("kind") == "expansion"):
            retained[label] = location["id"]
    stats = Counter()
    for descriptor in index["sections"] + index["expansions"]:
        doc = read(site / descriptor["file"])
        owner = doc["id"]
        section = descriptor.get("section", owner)
        expansion = exps.get(owner)
        if expansion:
            text = expansion["tex"]
            first = 1
        else:
            first, last = parts[owner]["tex_lines"]
            text = "".join(short[first - 1:last])
        blocks = scopes(text)
        local = {rid: sel for anchor in doc["anchors"].values() for rid, sel in anchor["sources"].items()}
        records = doc["records"]
        statement_records = defaultdict(list)
        for rid, sel in local.items():
            match = text[sel["start"]:sel["end"]]
            check(match and match.split() == sel["quote"].split(), f"{owner}/{rid}: quote disagrees with source span")
            for block in enclosing(blocks, sel["start"], sel["end"]):
                if rid in records:
                    statement_records[block.start].append(rid)
        section_label = next((s for s in parts[section]["labels"] if s in sources.steps), None)
        step = sources.steps.get(section_label) or section_origins.get(section)
        source_section = expansion["source"]["section"] if expansion else section
        source_step = next((id for label, id in sources.steps.items()
                            if label in parts.get(source_section, {}).get("labels", [])), None)
        section_stop = next((s for s in sources.route if retained.get(s) == section
                             or (step and sources.passage_steps.get(s) == step)), None)
        source_stop = next((s for s in sources.route if source_step and sources.passage_steps.get(s) == source_step), None)
        payload = {"owner": owner, "section": section, "anchors": {}}
        for aid, anchor in doc["anchors"].items():
            context = Context()
            for selected, sel in anchor["sources"].items():
                exact = [rid for rid, other in local.items() if overlap(sel, other)]
                related = enclosing(blocks, sel["start"], sel["end"])
                nearby = []
                for block in related:
                    group = [rid for rid in statement_records[block.start] if rid not in exact]
                    if group:
                        nearby = sorted(group, key=lambda rid: abs(local[rid]["start"] - sel["start"]))
                        break
                exact_rows = [r for r in exact if r in records]
                notes = [r for r in exact_rows if records[r]["kind"] == "notes"]
                surrounding_notes = [r for r in nearby if records[r]["kind"] == "notes"][:1]
                for rid in notes or surrounding_notes:
                    basis = "exact" if rid in notes else "surrounding"
                    via = "selected-note" if rid == selected else "overlapping-note" if rid in notes else "enclosing-result-note"
                    context.add("notes", selected, basis, via, id=rid, owner=owner, kind="notes")
                if not notes and selected in records:
                    # A formal comparison or literature tie also has its own authored prose.
                    context.add("notes", selected, "exact", "record-commentary", id=selected,
                                owner=owner, kind=records[selected]["kind"])
                marks = {}
                def add_mark(key, basis, via, **detail):
                    if key == "appendix" or (key and key.startswith("step:")):
                        basis = "section"
                    if key in sources.marks and (key not in marks or BASIS[basis] < BASIS[marks[key][0]]):
                        marks[key] = (basis, via, detail)
                formal_nodes = []
                primary_nodes = []
                for rid in exact_rows:
                    row = records[rid]
                    if rid in sources.mapped:
                        add_mark(sources.mapped[rid], "exact", "authored-note-mapping")
                    if row["kind"] == "literature_ties":
                        old = sources.old_literature.get(rid, {})
                        if old.get("ref") == row["ref"]:
                            add_mark(old.get("anchor_id"), "exact", "literature-record-mapping")
                        context.add("sources", selected, "exact", "literature-tie", kind="literature",
                                    id=rid, owner=owner, status=row["source_status"], url=row["source_url"])
                    if row["kind"] == "ties":
                        via = "selected-tie" if selected == rid else "overlapping-tie"
                        node = sources.lean(context, selected, row["lean_name"], "exact", via, "primary",
                                            record=rid, verdict=row["verdict"], source="short")
                        formal_nodes.append(node)
                        primary_nodes.append(node)
                    for kind, ref in MARKDOWN.findall(row.get("note", "")):
                        if kind == "mark":
                            add_mark(ref, "exact", "editorial-citation")
                        elif ref != row.get("lean_name"):
                            formal_nodes.append(sources.lean(context, selected, ref, "exact", "inline-lean", "secondary",
                                                            record=rid, source="short"))
                if not formal_nodes:
                    for rid in [r for r in nearby if records[r]["kind"] == "ties"][:2]:
                        row = records[rid]
                        sources.lean(context, selected, row["lean_name"], "surrounding", "enclosing-result-tie",
                                     "secondary", record=rid, verdict=row["verdict"], source="short")
                for eid in exact:
                    if eid in exps:
                        context.add("expansions", selected, "exact", "expansion-attachment", id=eid)
                for eid in dict.fromkeys([owner, *exact]):
                    if eid in exps and exps[eid]["source"].get("tex_lines"):
                        bounds = exps[eid]["source"]["tex_lines"]
                        context.add("sources", selected, "surrounding", "expansion-full-source",
                                    kind="full-edition", owner="full", id=eid, lines=bounds,
                                    path="paper/Rubinstein-full-edition.tex")
                for label in LABEL.findall(sel["quote"]):
                    if retained.get(label) == owner:
                        add_mark(label, "exact", "retained-label")
                for label in re.findall(r"\\(?:eqref|ref)\{([^}]+)\}", sel["quote"]):
                    if label in retained:
                        add_mark(label, "exact", "cited-result")
                for block in related:
                    for label in block.labels:
                        if retained.get(label) == owner:
                            add_mark(label, "surrounding", "enclosing-proof" if block.name == "proof" else "enclosing-result",
                                     scope_edition="expansion" if expansion else "short", scope_owner=owner,
                                     scope_lines=tex_lines(text, block.start, block.end, first))
                if not any(mark[0] != "section" for mark in marks.values()):
                    for eid in [owner, *exact]:
                        for label, bounds in origins.get(eid, []):
                            add_mark(label, "surrounding", "expansion-full-source", scope_edition="full",
                                     scope_owner=exps[eid]["source"]["section"], scope_lines=bounds,
                                     source_lines=exps[eid]["source"]["tex_lines"])
                for key, (basis, via, detail) in marks.items():
                    references = sources.mark(context, selected, key, basis, via, **detail) or []
                    if not formal_nodes:
                        for ref in references:
                            sources.lean(context, selected, ref, basis, "outline-annotation-target",
                                         "secondary", original=key, source="outline")
                # If an exact short declaration also has an original evidence edge, expose
                # that actual connection, keeping its edge and source distinct from a local result.
                if not any(mark[0] != "section" for mark in marks.values()):
                    for node in dict.fromkeys(primary_nodes or formal_nodes):
                        for edge in sources.formal.get(node, []):
                            key = edge["to"].removeprefix("anchor:")
                            if key.startswith("step:"):
                                continue
                            context.add("original", selected, "exact", "evidence-edge", id=key,
                                        title=sources.titles[key], page=sources.marks[key]["boxes"][0][0],
                                        through=node, edge=edge["id"], relation=edge["kind"],
                                        fidelity=edge["fidelity"])
                            for kind in ("argument", "proof"):
                                if key in sources.graphs[kind]:
                                    context.add("maps", selected, "exact", "evidence-edge", kind=kind, id=key,
                                                through=node, edge=edge["id"], relation=edge["kind"],
                                                fidelity=edge["fidelity"])
                if step:
                    sources.mark(context, selected, step, "section", "outline-section")
                if source_step and source_step != step:
                    sources.mark(context, selected, source_step, "section", "full-source-section")
                if section_stop:
                    context.add("maps", selected, "section", "section-route-stop", kind="argument", id=section_stop)
                if source_step != step and source_stop and source_stop != section_stop:
                    context.add("maps", selected, "section", "full-source-route-stop", kind="argument", id=source_stop)
            result = context.result()
            payload["anchors"][aid] = result
            stats["anchors"] += 1
            for key, values in result.items():
                if values:
                    stats[key] += 1
        write_json(site / "data/context" / (owner + ".json"), payload)
        stats["documents"] += 1
    return dict(stats)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, required=True)
    print(build_passage_context(Path(__file__).resolve().parents[1], parser.parse_args().site))
