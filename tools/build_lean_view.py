"""Build the annotated Lean source viewer from the pinned modules and editorial records."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_bytes())


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")


def build_lean_view(root: Path, site: Path):
    data = root / "data"
    registry = read(data / "declarations.json")
    outline = read(data / "record/outline.json")
    original = read(data / "original/lean-navigation.json")
    rows = read(data / "rows.json")
    additional_ranges = read(data / "lean-declaration-ranges.json")["modules"]
    consumed_ranges = set()
    expansions = {x["id"]: x["section"] for x in read(data / "expansions.json")}
    revision = outline["lean"]["revision"]
    if revision != original["revision"]:
        raise ValueError("Original and current Lean pins disagree")
    aliases = {}
    published_ranges = {}
    for module, entries in original["modules"].items():
        for entry in entries:
            key, name = entry["id"], entry["name"]
            aliases[key] = name
            published_ranges[name] = (module, entry["lines"])
            if name not in registry:
                source, _ = outline["declarations"][key]
                registry[name] = {"path": "grh/src/" + source, "lines": entry["lines"],
                                  **outline["lean_labels"][key]}
    modules = {}
    pointers = {}
    by_name = {}
    for name, rec in registry.items():
        rel = Path(rec["path"]).relative_to("grh/src")
        key = ".".join(rel.with_suffix("").parts)
        if key not in modules:
            raw = (root / "lean/src" / rel).read_bytes()
            modules[key] = {"name": key, "path": str(rel), "sha256": sha256(raw).hexdigest(),
                            "source": raw.decode(), "declarations": {}, "references": []}
        doc = modules[key]
        lo, hi = rec["lines"]
        if not 1 <= lo <= hi <= len(doc["source"].splitlines()):
            raise ValueError(f"Bad source location for {name}")
        entry = {"lines": [lo, hi], "title": rec.get("title"), "summary": rec.get("summary"),
                 "notes": [], "short": [], "original": [], "uses": [], "usedBy": [], "trails": []}
        qualified = rec.get("qualified_name", name)
        if qualified in published_ranges:
            module, bounds = published_ranges[qualified]
            if module != key:
                raise ValueError(f"Declaration and citation disagree for {name}: {module}, {key}")
        else:
            supplement = additional_ranges.get(str(rel), {})
            if supplement.get("sha256") != doc["sha256"] or name not in supplement.get("ranges", {}):
                raise ValueError(f"Missing verified declaration range for {name} in {rel}")
            bounds = supplement["ranges"][name]
            consumed_ranges.add((str(rel), name))
        first, last = bounds
        if not 1 <= first <= lo <= hi <= last <= len(doc["source"].splitlines()):
            raise ValueError(f"Declaration and citation disagree for {name}: {first}–{last}, {lo}–{hi}")
        entry["declarationLines"] = bounds
        for note in rec.get("proof_notes", []):
            start, end = note["lines"]
            if not first <= start <= end <= last:
                raise ValueError(f"Proof note outside the declaration for {name}: {start}–{end}")
            if not note["title"].strip() or not note["text"].strip():
                raise ValueError(f"Empty proof note for {name}: {start}–{end}")
            entry["notes"].append({"id": f"proof:{name}:{start}-{end}", **note})
        doc["declarations"][name] = entry
        by_name[name] = entry
        pointers[name] = key
    for note_id, note in outline["lean_notes"].items():
        name = aliases[note["declaration"]]
        doc = modules[pointers[name]]
        lo, hi = note["lines"]
        if not 1 <= lo <= hi <= len(doc["source"].splitlines()):
            raise ValueError(f"Bad annotation location for {note_id}")
        by_name[name]["notes"].append({"id": note_id, **{k: note[k] for k in ("lines", "title", "text", "paper")}})
    for row in rows["ties"]:
        name = row["lean_name"]
        section = expansions[row["expansion"]] if row.get("expansion") else row["section"]
        by_name[name]["short"].append({"id": row["id"], "section": section,
            **{k: row[k] for k in ("expansion", "quote", "note", "verdict", "lines") if k in row}})
    for row in read(data / "record/phrase-ties.json")["ties"]:
        name = row["lean"]["name"]
        by_name[name]["original"].append({k: row[k] for k in
            ("id", "anchor_id", "fidelity", "role", "explanation", "phrase") if k in row})
    for edge in original["proof_edges"]:
        before, after = aliases[edge["from"]], aliases[edge["to"]]
        doc = modules[pointers[before]]
        raw = doc["source"].encode()
        by_name[before]["uses"].append({"name": after, "line": edge["line"]})
        by_name[after]["usedBy"].append({"name": before, "line": edge["line"]})
        for span in edge["spans"]:
            start, end = map(int, span.lstrip("b").split("-"))
            if raw[start:end].decode() != edge["spelling"]:
                raise ValueError(f"Source reference differs at {span}")
            offset = len(raw[raw.rfind(b"\n", 0, start) + 1:start].decode().encode("utf-16-le")) // 2
            size = len(edge["spelling"].encode("utf-16-le")) // 2
            doc["references"].append({"line": edge["line"], "start": offset, "end": offset + size, "name": after})
    for trail_id, trail in outline["trails"].items():
        ordered = trail["declarations"]
        hops = original["trail_hops"][trail_id]
        if len(hops) != len(ordered) - 1 or trail["passage"] not in outline["passages"]:
            raise ValueError(f"Invalid guided trail: {trail_id}")
        for position, key in enumerate(ordered):
            current = aliases[key]
            step = {"id": trail_id, "title": trail["title"], "passage": trail["passage"],
                    "step": position + 1, "total": len(ordered)}
            if position:
                step["previous"] = aliases[ordered[position - 1]]
            if position < len(hops):
                edges = [original["proof_edges"][i] for i in hops[position]]
                pair = (key, ordered[position + 1])
                if not edges or any((edge["from"], edge["to"]) != pair for edge in edges):
                    raise ValueError(f"Unwitnessed transition {pair} in {trail_id}")
                step["next"] = aliases[ordered[position + 1]]
                step["references"] = [{"line": e["line"], "name": e["spelling"]} for e in edges]
            by_name[current]["trails"].append(step)
    # The short and original editions sometimes cite the same declaration under
    # different spellings. Keep each citation's own selected lines while sharing
    # its verified notes, incoming links, outgoing links and reading trails.
    for name, rec in registry.items():
        qualified = rec.get("qualified_name")
        if not qualified or qualified == name:
            continue
        short, full = by_name[name], by_name[qualified]
        if pointers[name] != pointers[qualified] or short["lines"][0] != full["lines"][0]:
            raise ValueError(f"Aliases resolve to different declarations: {name}, {qualified}")
        for key in ("title", "summary"):
            short[key] = short[key] or full[key]
            full[key] = full[key] or short[key]
        for field in ("notes", "short", "original", "uses", "usedBy", "trails"):
            shared = short[field] + [item for item in full[field] if item not in short[field]]
            short[field] = full[field] = shared
    for name, entry in by_name.items():
        if not (entry["title"] and entry["summary"]):
            raise ValueError(f"Missing reader explanation for {name}")
        entry["notes"].sort(key=lambda note: note["lines"])
    if consumed_ranges != {(path, name) for path, module in additional_ranges.items() for name in module["ranges"]}:
        raise ValueError("The supplemental Lean range inventory has unused entries")
    target = site / "data/lean"
    for key, doc in modules.items():
        write(target / "modules" / (key + ".json"), doc)
    write(target / "index.json", {"revision": revision, "declarations": pointers, "aliases": aliases})
    return {"declarations": len(pointers), "modules": len(modules), "line_notes": len(outline["lean_notes"]),
            "short_ties": len(rows["ties"]), "original_ties": len({tie["id"] for v in by_name.values() for tie in v["original"]})}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, default=ROOT / "build/site")
    print(build_lean_view(ROOT, parser.parse_args().site))
