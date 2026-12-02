"""Check source navigation and witness records for the original 49-page outline."""

from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "data/original"


def load(name):
    return json.loads((ORIGINAL / name).read_bytes())


def byte_range(text, size):
    match = re.fullmatch(r"b(\d+)-(\d+)", text)
    if not match:
        raise ValueError(f"Invalid byte range {text}")
    start, end = map(int, match.groups())
    if not 0 <= start < end <= size:
        raise ValueError(f"Byte range {text} outside {size} bytes")
    return start, end


def check():
    config = json.loads((ROOT / "data/record/outline.json").read_bytes())
    anchors = load("anchors.json")
    navigation = load("lean-navigation.json")
    witnesses = load("witnesses.json")
    if anchors["paper"] != config["paper"] or navigation["revision"] != config["lean"]["revision"]:
        raise ValueError("Original navigation refers to a different paper or proof")
    pdf = anchors["pdf_marks"]
    if len(pdf["pages"]) != anchors["paper"]["pages"] or set(anchors["read_order"]) - pdf["marks"].keys():
        raise ValueError("Page or reading order disagrees with the original")
    for record, mark in pdf["marks"].items():
        byte_range(mark["at"], pdf["text_bytes"])
        for page, x0, y0, x1, y1 in mark["boxes"]:
            if page < 1 or page > len(pdf["pages"]):
                raise ValueError(f"No page {page} for {record}")
            width, height = pdf["pages"][page - 1]
            if not (0 <= x0 <= x1 <= width and 0 <= y0 <= y1 <= height):
                raise ValueError(f"Invalid PDF box for {record}")
    for key, cite in anchors["bibliography"].items():
        if cite["destination"] != "cite." + key or not 1 <= cite["page"] <= len(pdf["pages"]):
            raise ValueError(f"Incorrect reference destination for {key}")
    declarations = config["declarations"]
    source = ROOT / "lean/src"
    seen = set()
    for module, rows in navigation["modules"].items():
        rel = module.replace(".", "/") + ".lean"
        size = len((source / rel).read_bytes().splitlines())
        for row in rows:
            key = row["id"]
            upstream_path, source_name = declarations[key]
            if (upstream_path != rel or not ("." + row["name"]).endswith("." + source_name)
                    or key in seen):
                raise ValueError(f"Source declaration mismatch at {key}")
            seen.add(key)
            for link in row["links"]:
                lo, hi = link["lines"]
                if not 1 <= lo <= hi <= size or link["mark"] not in pdf["marks"]:
                    raise ValueError(f"Invalid reverse link for {key}")
    if seen != declarations.keys():
        raise ValueError("Missing reverse declaration entries")
    for edge in navigation["proof_edges"]:
        payload = (source / declarations[edge["from"]][0]).read_bytes()
        for span in edge["spans"]:
            lo, hi = byte_range(span, len(payload))
            if payload[lo:hi].decode() != edge["spelling"] or payload[:lo].count(b"\n") + 1 != edge["line"]:
                raise ValueError(f"Lean reference span moved at {span}")
    for k in ("main", "appendix"):
        record = witnesses[k]
        if sha256((ORIGINAL / record["file"]).read_bytes()).hexdigest() != record["source_sha256"]:
            raise ValueError(f"{record['file']} disagrees with the witness receipt")
    for name, witness in witnesses["appendix"]["declarations"].items():
        if witness["status"] != "passed" or set(witness["axioms"]) - set(config["lean"]["permitted_axioms"]):
            raise ValueError(f"Unexpected appendix witness status for {name}")
    replay = witnesses["upstream_modules"]
    if replay["receipt"]["revision"] != navigation["revision"] or replay["modules"].keys() != navigation["modules"].keys():
        raise ValueError("Independent module replay index disagrees with the selected modules")
    print(f"Verified {len(pdf['marks'])} original marks, {len(seen)} declarations, "
          f"{len(navigation['proof_edges'])} source edges and {len(witnesses['appendix']['declarations'])} appendix witnesses.")


if __name__ == "__main__":
    check()
