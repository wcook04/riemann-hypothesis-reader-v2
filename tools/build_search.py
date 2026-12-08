"""Export the lazy search index from the same documents, IDs and edition records as the reader."""

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import quote, urlencode


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class ReadableText(HTMLParser):
    """Index reading text and each formula's accessible MathML exactly once."""

    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = 0
        self.visual_math = 0

    def handle_starttag(self, tag, attrs):
        if tag == "span":
            if self.visual_math or "katex-html" in dict(attrs).get("class", "").split():
                self.visual_math += 1
        if tag in ("annotation", "button"):
            self.hidden += 1
        if tag in ("p", "div", "h1", "h2", "h3", "li", "br", "math"):
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag == "span" and self.visual_math:
            self.visual_math -= 1
        if tag in ("annotation", "button"):
            self.hidden -= 1
        if tag in ("p", "div", "li", "math"):
            self.parts.append(" ")

    def handle_data(self, data):
        if not self.hidden and not self.visual_math:
            self.parts.append(data)


def prose(html):
    parser = ReadableText()
    parser.feed(html)
    return " ".join("".join(parser.parts).split())


def editorial(value):
    """The archive uses Markdown links and TeX. Preserve searchable names and mathematical text."""
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", value or "")


def short_title(text):
    words = text.split()
    return " ".join(words[:17]) + ("…" if len(words) > 17 else "")


def archive(kind, key):
    return "#archive/" + kind + "/" + quote(key, safe="")


def row(kind, title, context, url, text):
    return {"kind": kind, "title": title, "context": context, "url": url, "text": text}


def reading_rows(site, index):
    for section in index["sections"] + index["expansions"]:
        doc = read(site / section["file"])
        expansion = bool(section.get("section"))
        parent = section.get("section", section["id"])
        title = section["title"]
        base = "#/read/" + quote(parent, safe="")
        params = {"expansion": section["id"], "owner": section["id"]} if expansion else {}
        uri = base + ("?" + urlencode(params) if params else "")
        place = "Expansion" if expansion else "Short paper"
        yield row(place, title, section.get("pages") or "", uri, prose(doc["html"]))
        for rid, record in doc["records"].items():
            pos = index["rowLocations"][rid]
            url = base + "?" + urlencode({**params, "anchor": pos["anchor"], "record": rid})
            text = prose(record["html"])
            kind = {"notes": "Margin note", "ties": "Lean comparison", "literature_ties": "Literature"}[record["kind"]]
            if record["kind"] == "ties":
                heading = record["lean_name"]
            elif record["kind"] == "literature_ties":
                heading = short_title(prose(record.get("referenceHtml", "")) or record.get("reference", "") or text)
            else:
                heading = short_title(text)
            fields = [rid, text, record.get("verdict"), record.get("relation"), record.get("location"),
                      prose(record.get("statementHtml", "")), record.get("quote")]
            for n,qa in enumerate(record.get("questionsHtml", []),1):
                question,answer = prose(qa["question"]),prose(qa["answer"])
                yield row("Short question", question, title, "#questions/" + quote(f"short:{rid}/{n}",safe=""), answer)
                fields.extend((question,answer))
            yield row(kind, heading, f"{place} · {title}", url, " ".join(filter(None, fields)))


def historical_rows(root):
    records = root / "data/record"
    outline = read(records / "outline.json")
    titles = dict(outline["claim_titles"])
    titles.update((k, v["title"]) for k, v in outline["passages"].items())
    titles.update((f"step:{n}", step["heading"]) for n, step in enumerate(outline["steps"], 1))
    titles["goal:rh"] = "The Riemann hypothesis"
    titles.update(("appendix:" + k, v["title"]) for k, v in outline["appendix"]["examples"].items())
    titles["appendix"] = outline["appendix"]["title"]
    for item in read(records / "annotations.json")["annotations"]:
        key = item["anchor_id"]
        url = archive("notes", key)
        title = titles.get(key, key)
        yield row("Outline note", title, "Author’s outline", url, editorial(item["note"]))
        for q in item.get("questions", []):
            yield row("Question", editorial(q["question"]), title,
                      "#questions/" + quote("outline:" + key + "/" + q["id"], safe=""), editorial(q["answer"]))
    for result in read(records / "result-comparisons.json")["results"]:
        passage = titles.get(result["anchor_id"], result["title"])
        text = " ".join(c["lean"]["name"] + " " + editorial(c["note"]) for c in result["comparisons"])
        yield row("Result comparison", result["title"], f"Outline and full edition · {passage}",
                  archive("comparisons", result["result_id"]), text)
    for mode, name, kind in (("proof", "proof-map", "Proof map"), ("argument", "argument-graph", "Argument map"),
                             ("evidence", "evidence-graph", "Evidence map")):
        graph = read(records / (name + ".json"))
        node_titles = {r["id"]: r.get("title") for r in graph.get("nodes", [])}
        for edge in graph["edges"]:
            for node in (edge["from"], edge["to"]):
                node_titles.setdefault(node, None)
        for node, named in node_titles.items():
            key = node.removeprefix("anchor:")
            title = named or titles.get(key) or re.sub(r"^(lean|ref|mathlib):", "", key)
            yield row(kind, title, "Original outline" if mode == "proof" else "Editorial record",
                      "#map/" + mode + "/" + quote(node, safe=""), node)


def guide_rows(root, index):
    material = read(root / "data/record/guides.json")
    expansions = {item["id"]: item["section"] for item in index["expansions"]}

    def link(anchors, panel, term):
        for anchor in anchors:
            pos = index["labels"].get(anchor)
            if pos:
                section = pos["id"] if pos["kind"] == "section" else expansions[pos["id"]]
                break
        else:
            section = "front"
        return "#/read/" + quote(section, safe="") + "?" + urlencode({"panel": panel, "term": term})

    for entry in material["glossary"]:
        term = entry["term"]
        anchors = [entry.get("introduced_at"), *entry.get("used_at", [])]
        yield row("Glossary", term, "Reading guide", link(anchors, "glossary", term),
                  editorial(" ".join(filter(None, (entry.get("tex"), entry["definition"], entry.get("convention"))))))
    for entry in material["primer"]:
        yield row("Background", entry["title"], entry.get("for", "Reading guide"),
                  link(entry["needed_at"], "guide", "primer:" + entry["id"]), editorial(entry["text"]))


def render_editorial(rows):
    # Use the same TeX converter as the reader. A whole batch is one Pandoc invocation.
    # Keep formal statements and their identifier underscores out of Markdown parsing.
    targets = [(row, key) for row in rows for key in ("title", "text")
               if "$" in row[key] and row["kind"] != "Lean source"]
    if not targets:
        return
    divider = "RHV2SEARCHFIELDBOUNDARY"
    if any(divider in item[key] for item, key in targets):
        raise ValueError("Search field contains the edition separator")
    source = ("\n\n" + divider + "\n\n").join(item[key] for item, key in targets)
    output = subprocess.run(["pandoc", "--sandbox", "--from=markdown", "--to=plain", "--wrap=none"],
                            input=source, text=True, capture_output=True, check=True).stdout
    chunks = output.split(divider)
    if len(chunks) != len(targets):
        raise ValueError("Search projection failed to preserve the field boundaries")
    for (item, key), text in zip(targets, chunks):
        item[key] = " ".join(text.split())


def build_search(root, site):
    index = read(site / "data/reader.json")
    rows = list(reading_rows(site, index))
    rows.extend(historical_rows(root))
    rows.extend(guide_rows(root, index))
    render_editorial(rows)
    registry = read(root / "data/declarations.json")
    for name, decl in registry.items():
        if not decl["url"].startswith("https://github.com/lsernau/grh-lean/blob/"):
            raise ValueError("Unexpected Lean declaration source: " + name)
        rows.append(row("Lean source", name, decl.get("title") or decl["path"],
                        "#/read/front?" + urlencode({"lean": name, "leanLine": decl["lines"][0]}), decl["statement"]))
    lean = site / "data/lean"
    if not (lean / "index.json").exists():
        from build_lean_view import build_lean_view
        build_lean_view(root, site)
    for name, module in read(lean / "index.json")["declarations"].items():
        if name in registry:
            continue
        doc = read(lean / "modules" / (module + ".json"))
        decl = doc["declarations"][name]
        line = decl["lines"][0]
        rows.append(row("Lean source", name, decl.get("title") or module,
                        "#/read/front?" + urlencode({"lean": name, "leanLine": line}),
                        decl.get("summary") or doc["source"].splitlines()[line - 1]))
    destination = site / "data/search.json"
    destination.write_text(json.dumps(rows, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Indexed {len(rows)} search destinations ({destination.stat().st_size:,} bytes).")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", nargs="?", type=Path, default=root / "build/site")
    build_search(root, parser.parse_args().site)
