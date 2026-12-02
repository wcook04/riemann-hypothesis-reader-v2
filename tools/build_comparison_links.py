"""Connect retained source labels to the archive's original/full result comparisons."""

import argparse
from pathlib import Path

from build_reader import write_json
from check_backend import check, digest, read


def build_comparison_links(root, site):
    data = root / "data"
    index = read(site / "data/reader.json")
    layer = read(data / "short-layer.json")
    archive = read(data / "record/result-comparisons.json")
    marks = read(data / "original/anchors.json")["pdf_marks"]["marks"]
    full_digest = digest(root / "paper/Rubinstein-full-edition.tex")
    check(layer["adapted_edition_sha256"] == archive["adapted_edition_sha256"] == full_digest,
          "Comparisons and short-edition coverage must refer to the same full edition")
    check(layer["edition"]["sha256"] == digest(root / "paper/Rubinstein-short.tex"),
          "Comparison coverage does not belong to the current short edition")
    coverage = {row["label"]: row for row in layer["coverage"]}
    documents = {row["id"]: row["file"] for row in index["sections"] + index["expansions"]}
    links = {}
    html = {}
    for result in archive["results"]:
        label = result["anchor_id"]
        fate = coverage.get(label)
        if not fate:
            continue
        target = index["labels"].get(label)
        if fate["fate"] in {"kept", "shortened"} and fate["where"] == label:
            check(target and target["kind"] == "section", f"{label}: short-edition target missing")
        elif fate["fate"] == "expansion":
            check(target and target["kind"] == "expansion" and target["id"] == fate["where"],
                  f"{label}: expansion target differs from its recorded destination")
        else:
            # Merged or re-used names do not identify a retained original result.
            continue
        owner = target["id"]
        if label not in links:
            if owner not in html:
                html[owner] = read(site / documents[owner])["html"]
            check(label in marks and html[owner].count(f'id="loc-{label}"') == 1,
                  f"{label}: missing original anchor or unique rendered bookmark in {owner}")
            links[label] = {"owner": owner, "results": []}
        links[label]["results"].append({
            "id": result["result_id"], "title": result["title"], "page": result["original_pdf_page"],
        })
    write_json(site / "data/comparison-links.json", links)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, required=True)
    build_comparison_links(Path(__file__).resolve().parents[1], parser.parse_args().site)
