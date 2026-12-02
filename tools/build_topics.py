"""Bind the six authored outline topics to the paper, its evidence, and the reader palette."""

import argparse
import collections
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
GRAPH_NAMES = {"argument": "argument-graph", "proof": "proof-map", "evidence": "evidence-graph"}

# The introduction and concordance cover the entire outline. These particular
# expansions revisit named steps, whose topic assignments remain authoritative.
INTRO_STEPS = {
    "intro-analytic": [1, 2, 3], "intro-divisibility": [6, 10],
    "intro-comparison": [8, 9], "intro-admissibility": [9, 10],
    "intro-scales": [10], "intro-certificates": [4, "appendix"],
    "intro-final-allowance": [9], "intro-gram": [8], "intro-examples": ["appendix"],
    "exp-r7-05-constant-ledger": [9],
}


# Opening-page statements reuse results from specific numbered steps. Assign
# their stable record IDs individually: the introduction as a whole is neutral.
INTRO_RECORD_STEPS = {
    "01-n002": 2, "01-n003": 4, "01-n010": 9, "01-n011": 9, "01-n012": 10,
    "01-n021": 15, "01-n022": 15, "r8-cold-surplus": 9,
    "01-t001": 15, "01-t002": 15, "01-t003": 3, "01-t004": 2, "01-t005": 10,
    "01-t010": 8, "01-t011": 9, "01-t012": 9, "01-t013": 10, "01-t014": 10,
    "01-t023": 14, "r8-06-prime-choice": 4, "r8-06-rank": 13, "r8-06-existence": 10,
}


def read(name):
    return json.loads((DATA / (name + ".json")).read_text())


def unique(values):
    return list(dict.fromkeys(values))


def assemble():
    outline = read("record/outline")
    topics = outline["topics"]
    by_step = {step: ident for ident, topic in topics.items() for step in topic["steps"]}
    steps = {f"step:{n}": row for n, row in enumerate(outline["steps"], 1)}
    sec_topics = {row["section"].replace(":", "-"): [by_step[step]] for step, row in steps.items()}
    sec_topics.update({"appendix": [by_step["appendix"]], "sec-examples": [by_step["appendix"]]})
    by = {name: {} for name in ("section", "expansion", "record", "anchor", "phrase", "lean", *GRAPH_NAMES, "comparison")}
    sections = read("sections")
    by["section"] = {row["section"]: sec_topics.get(row["section"], []) for row in sections}
    original = read("original/anchors")
    # The earlier reader emits read_order in original TeX order, beginning at
    # each step, including later unnumbered passages on the same PDF page.
    step = None
    anchors = by["anchor"]
    for key in original["read_order"]:
        if key in by_step:
            step = key
        if key.startswith("appendix:"):
            step = "appendix"
        anchors[key] = [by_step[step]] if step else []
    for key, passage in outline["passages"].items():
        if passage.get("step") in by_step:
            anchors[key] = [by_step[passage["step"]]]
    comparisons = read("record/result-comparisons")["results"]
    for row in comparisons:
        key = row["anchor_id"]
        anchors.setdefault(key, sec_topics.get(row.get("adapted_section"), []))
        by["comparison"][row["result_id"]] = anchors[key]
    for key in original["pdf_marks"]["marks"]:
        anchors.setdefault(key, [])
    labels = {label: by["section"][row["section"]] for row in sections for label in row["labels"]}
    by["expansion"] = exp = {}
    for row in read("expansions"):
        ident = row["id"]
        primary = by["section"][row["section"]] or sec_topics.get(row["source"]["section"], [])
        intro = [by_step[n if n == "appendix" else f"step:{n}"] for n in INTRO_STEPS.get(ident, [])]
        cited = re.findall(r"\\(?:ref|eqref)\{([^}]+)\}", row["tex"])
        exp[ident] = unique(primary or intro or [t for label in cited for t in labels.get(label, [])])
    rows = read("rows")
    lean_votes = collections.defaultdict(collections.Counter)
    def vote(name, assigned):
        if name:
            lean_votes[name].update(assigned)

    declarations = read("declarations")
    for tie in read("record/phrase-ties")["ties"]:
        assigned = anchors[tie["anchor_id"]]
        by["phrase"][tie["id"]] = assigned
        # Three archived display names differ in qualification from the
        # pinned catalogue. Resolve the stable declaration key used by the tie.
        name = tie["lean"]["name"]
        if name not in declarations:
            name = outline["declarations"][tie["lean"]["key"]][1]
        vote(name, assigned)
    for note in outline["lean_notes"].values():
        vote(outline["declarations"][note["declaration"]][1], anchors[note["paper"]])

    for family in ("notes", "ties", "literature_ties"):
        for row in rows[family]:
            assigned = exp[row["expansion"]] if row.get("expansion") else by["section"][row["section"]]
            if row["id"] in INTRO_RECORD_STEPS:
                assigned = [by_step[f"step:{INTRO_RECORD_STEPS[row['id']]}"]]
            by["record"][row["id"]] = assigned
            for name in re.findall(r"\]\(#lean:([^)]+)\)", json.dumps(row)):
                vote(name, assigned)
            if family == "ties":
                vote(row["lean_name"], assigned)
    phrases = []
    annotations = {n["anchor_id"]: n for n in read("record/annotations")["annotations"]}
    for key in original["pdf_marks"]["marks"]:
        assigned = anchors[key]
        record = outline["claims"].get(key) or outline["passages"].get(key) or steps.get(key) or {}
        note = annotations.get(key, {})
        ids = unique(record.get("targets", []) + note.get("lean_ids", []))
        for name in re.findall(r"\]\(#lean:([^)]+)\)", json.dumps(note)):
            vote(name, assigned)
        names = [outline["declarations"][ident][1] for ident in ids if ident in outline["declarations"]]
        for name in names:
            vote(name, assigned)
        for topic in assigned:
            step_key = next((s for s in topics[topic]["steps"] if s == key), record.get("step", topic))
            phrases.append({"section": step_key, "topic": topic, "lean": names})
    def ranked(votes):
        return sorted(votes, key=lambda topic: (-votes[topic], list(topics).index(topic)))
    by["lean"] = {name: ranked(lean_votes[name]) for name in declarations}
    for family, filename in GRAPH_NAMES.items():
        graph = read("record/" + filename)
        nodes = unique([n["id"] for n in graph.get("nodes", [])] +
                       [e[end] for e in graph["edges"] for end in ("from", "to")])
        if family != "evidence":
            by[family] = {node: anchors.get(node, labels.get(node, [])) for node in nodes}
            continue
        evidence = by[family]
        for node in nodes:
            kind, _, key = node.partition(":")
            if kind == "anchor":
                evidence[node] = anchors.get(key, [])
            elif kind == "lean":
                name = outline["declarations"].get(key, [None, key])[1]
                evidence[node] = by["lean"].get(name, [])
        # Associate published references and other support inputs with the
        # original passages they directly support. Do not propagate transitively.
        support = collections.defaultdict(collections.Counter)
        for edge in graph["edges"]:
            source, target = edge["from"], edge["to"]
            if target.startswith("anchor:"):
                support[source].update(evidence.get(target, []))
            elif source.startswith("anchor:"):
                support[target].update(evidence.get(source, []))
        for node in nodes:
            evidence[node] = evidence.get(node) or ranked(support[node])
        # Some mathlib inputs are attached to a lemma they support, without a
        # direct paper edge. Follow one published mathlib-to-mathlib use only.
        lemma_topics = collections.defaultdict(collections.Counter)
        for edge in graph["edges"]:
            source, target = edge["from"], edge["to"]
            if (edge["kind"] == "supports" and source.startswith("mathlib:")
                    and target.startswith("mathlib:") and not evidence[source]):
                lemma_topics[source].update(evidence[target])
        for source, counts in lemma_topics.items():
            evidence[source] = ranked(counts)
    inputs = [{"id": key, "name": topic["title"], "family": key} for key, topic in topics.items()]
    palette = json.loads(subprocess.check_output(
        ["node", "--experimental-strip-types", "web/scripts/topic-colours.ts"],
        cwd=ROOT, input=json.dumps({"families": [{"id": t["id"], "name": t["name"]} for t in inputs],
                                   "topics": inputs, "phrases": phrases}).encode()))
    shades = {row["id"]: row for row in palette["topics"]}
    return {
        "schema": "rh-reader-topics/1",
        "palette_source": "web/src/topics/palette.ts",
        "phrase_style": {"wash": 4, "line": 42, "formula_wash": 8,
                         "hover_wash": 21, "hover_line": 55},
        "families": palette["families"],
        "topics": [{**row, **shades[row["id"]], "title": row["name"], "tone": tone,
                    "steps": topics[row["id"]]["steps"]} for tone, row in enumerate(inputs, 1)],
        "colour_checks": palette["floors"],
        "by": by,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(assemble(), ensure_ascii=False, indent=2) + "\n"
    dest = DATA / "topics.json"
    if args.check:
        if not dest.exists() or dest.read_text() != text:
            raise SystemExit("Topic colours or source assignments have changed; run python3 tools/build_topics.py")
    else:
        dest.write_text(text)
    print("Verified the six source topics, both theme palettes, and their indexed assignments.")


if __name__ == "__main__":
    main()
