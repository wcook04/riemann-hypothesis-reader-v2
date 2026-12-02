"""Index the short margin questions and the author's-outline questions, with explicit passage mappings."""

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import quote, urlencode

from build_search import archive, editorial, prose, read


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )


def build_questions(root, site):
    data = site / "data"
    index = read(data / "reader.json")
    records = root / "data/record"
    outline = read(records / "outline.json")
    marks = read(root / "data/original/anchors.json")["pdf_marks"]["marks"]
    notes = read(records / "annotations.json")["annotations"]
    titles = dict(outline["claim_titles"])
    titles.update((key, row["title"]) for key, row in outline["passages"].items())
    titles.update(
        (f"step:{i}", row["heading"]) for i, row in enumerate(outline["steps"], 1)
    )
    titles.update(
        ("appendix:" + k, e["title"])
        for k, e in outline["appendix"]["examples"].items()
    )
    titles["appendix"] = outline["appendix"]["title"]
    catalog, answer_text = [], {}
    by_anchor, by_record = defaultdict(list), defaultdict(list)
    by_expansion, by_section = defaultdict(list), defaultdict(list)

    def add(key, kind, anchor, title, q, source, payload, category=""):
        file = "question/" + sha256(key.encode()).hexdigest()[:20] + ".json"
        catalog.append(
            {
                "key": key,
                "edition": kind,
                "owner": anchor,
                "place": title,
                "question": q,
                "category": category,
                "file": file,
            }
        )
        answer_text[key] = (
            prose(payload["answerHtml"])
            if "answerHtml" in payload
            else editorial(payload["answer"])
        )
        write(data / file, {**payload, "key": key, "source": source})

    for note in notes:
        anchor = note["anchor_id"]
        for q in note.get("questions", []):
            key = f"outline:{anchor}/{q['id']}"
            source = archive("notes", anchor) + "/question/" + quote(q["id"], safe="")
            page = (marks.get(anchor, {}).get("boxes") or [[None]])[0][0]
            add(
                key,
                "outline",
                anchor,
                titles.get(anchor, anchor),
                editorial(q["question"]),
                source,
                {
                    "answer": q["answer"],
                    "question": q["question"],
                    "page": page,
                    "evidence": q.get("evidence", []),
                    "depth": q.get("depth", ""),
                },
                q.get("kind", ""),
            )
            by_anchor[anchor].append(key)
    mapped = {
        n["id"]: n["maps_from"]
        for n in read(records / "adapted-layer.json")["notes"]
        if n.get("maps_from")
    }
    mapped.update(
        {
            r["id"]: r["anchor_id"]
            for r in read(records / "literature-ties.json")["ties"]
            if r.get("anchor_id")
        }
    )
    section_labels = {
        s["section"]: s["labels"] for s in read(root / "data/sections.json")
    }
    for owner in [*index["sections"], *index["expansions"]]:
        doc = read(site / owner["file"])
        group = owner["id"]
        expansion = owner.get("section")
        section = expansion or group
        collection = by_expansion[group] if expansion else by_section[section]
        for rid, row in doc["records"].items():
            for n, (q, html) in enumerate(
                zip(
                    row.get("questions", []), row.get("questionsHtml", []), strict=True
                ),
                1,
            ):
                key = f"short:{rid}/{n}"
                args = {"expansion": group, "owner": group} if expansion else {}
                args.update(
                    {"anchor": index["rowLocations"][rid]["anchor"], "record": rid}
                )
                source = "#/read/" + quote(section, safe="") + "?" + urlencode(args)
                add(
                    key,
                    "short",
                    rid,
                    owner["title"],
                    editorial(q["question"]),
                    source,
                    {"answerHtml": html["answer"], "questionHtml": html["question"]},
                )
                by_record[rid].append(key)
            by_record[rid].extend(by_anchor.get(mapped.get(rid), []))
            collection.extend(by_record[rid])
        labels = (
            owner.get("labels", []) if expansion else section_labels.get(section, [])
        )
        for label in labels:
            collection.extend(by_anchor.get(label, []))
        if expansion:
            by_section[section].extend(collection)

    def unique(mapping):
        return {k: list(dict.fromkeys(items)) for k, items in mapping.items() if items}

    groups = {
        g: unique(mapping)
        for g, mapping in [
            ("section", by_section),
            ("expansion", by_expansion),
            ("record", by_record),
        ]
    }
    if len(catalog) != len({c["key"] for c in catalog}):
        raise ValueError("Duplicate public question ID")
    write(data / "questions.json", {"questions": catalog, "by": groups})
    questions = {entry["key"]: entry["question"] for entry in catalog}
    write(data / "section-questions.json", {
        section: {
            "count": len(keys),
            "prompts": [{"key": key, "question": questions[key]} for key in keys[:3]],
        }
        for section, keys in groups["section"].items()
    })
    write(data / "question-search.json", answer_text)
    print(
        f"Indexed {len(catalog)} answered questions, linked to {len(groups['section'])} short-paper sections."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    root = Path(__file__).resolve().parents[1]
    parser.add_argument("site", nargs="?", type=Path, default=root / "build/site")
    build_questions(root, parser.parse_args().site)
