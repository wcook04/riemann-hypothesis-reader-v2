#!/usr/bin/env python3
"""Refresh the reader's source coordinates after editing the short paper and rows."""
from __future__ import annotations

import argparse
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
BOUNDARY = re.compile(r"^\\(?:section\*?\{|appendix\b|begin\{thebibliography\}|end\{document\})")
LABEL = re.compile(r"\\label\{([^}]+)\}")
LAYERS = ("notes", "ties", "literature_ties")


def read(path: Path):
    return json.loads(path.read_text())


def section_parts(text: str):
    lines = text.splitlines(keepends=True)
    starts = [i for i,line in enumerate(lines) if BOUNDARY.match(line)]
    result = [("front",None,0,starts[0] if starts else len(lines))]
    for start,end in zip(starts, [*starts[1:],len(lines)]):
        line = lines[start]
        heading = re.match(r"\\section(\*?)\{(.*)\}",line.split(r"\label",1)[0])
        if heading:
            title = heading[2]
            if heading[1]:
                key = "star-" + re.sub(r"[^a-z0-9]+","-",title.lower()).strip("-")
            else:
                label = LABEL.search("".join(lines[start:min(start+3,end)]))
                if not label:
                    raise ValueError(f"Unlabelled section at line {start+1}")
                key = label[1].replace(":","-")
        else:
            key = line.lstrip("\\").split("{")[0].strip()
            title = None
        result.append((key,title,start,end))
    return lines,result


def coordinates(source: str, quote: str, offset: int, owner: str) -> list[int]:
    if not quote or not quote.strip():
        raise ValueError(f"{owner}: empty anchor")
    pattern = r"\s+".join(re.escape(w) for w in quote.split())
    matches = list(re.finditer(pattern,source))
    if len(matches) != 1:
        raise ValueError(f"{owner}: found {len(matches)} occurrences of {quote[:100]!r}")
    m = matches[0]
    return [offset+1+source.count("\n",0,i) for i in (m.start(),m.end()-1)]


def page_ranges(aux: Path, lines, parts):
    """Use emitted heading destinations and source-to-page records for the last text page."""
    auxfile = aux / "Rubinstein-short.aux"
    heads = [int(n) for n in re.findall(r"\\contentsline \{section\}.*?\}\}\{([0-9]+)\}",auxfile.read_text())]
    pages = defaultdict(set)
    with gzip.open(aux/"Rubinstein-short.synctex.gz","rt") as stream:
        source_id = None
        page = 0
        for line in stream:
            if line.startswith("Input:") and line.rstrip().endswith("/Rubinstein-short.tex"):
                source_id = line.split(":")[1]
            if match := re.fullmatch(r"\{(\d+)\n",line):
                page = int(match[1])
            if match := re.match(r"[xghvk](\d+),(\d+)[:,]",line):
                if match[1] == source_id:
                    pages[int(match[2])].add(page)
    named = [s for s,title,a,b in parts if title or s=="begin"]
    starts = dict(zip(named,heads,strict=True))
    starts["front"] = 1
    starts["appendix"] = starts.get("sec-examples",starts["begin"])
    starts["end"] = max(p for ps in pages.values() for p in ps)
    ranges = {}
    for s,_,a,b in parts:
        lo = starts[s]
        seen = {p for i in range(a+1,b+1) for p in pages.get(i,()) if p>=lo}
        hi = max(seen,default=lo)
        ranges[s] = f"page {lo}" if hi == lo else f"pages {lo} to {hi}"
    return ranges


def refresh(root: Path, aux: Path | None):
    data = root/"data"
    tex = root/"paper/Rubinstein-short.tex"
    text = tex.read_text()
    lines,parts = section_parts(text)
    source = {s:("".join(lines[a:b]),a) for s,_,a,b in parts}
    layer = read(data/"short-layer.json")
    rows = read(data/"rows.json")
    exps = read(data/"expansions.json")
    expanded = {x["id"]:x["tex"] for x in exps}
    previous = {x["section"]:x.get("pages") for x in read(data/"sections.json")}
    digest = hashlib.sha256(tex.read_bytes()).hexdigest()
    if aux:
        if (aux/"Rubinstein-short.tex").read_bytes() != tex.read_bytes():
            raise ValueError("TeX and compilation artifacts are from different editions")
        pages = page_ranges(aux,lines,parts)
    else:
        pages = previous if layer["edition"]["sha256"] == digest else {}
    anchors = []
    for x in exps:
        body,offset = source[x["section"]]
        span = coordinates(body,x["anchor_quote"],offset,x["id"])
        anchors.append(dict(x,anchor_tex_lines=span,labels=LABEL.findall(x["tex"])))
    for key in LAYERS:
        for r in rows[key]:
            if bool(r.get("section")) == bool(r.get("expansion")):
                raise ValueError(f"{r['id']}: expected one section or expansion")
            if "section" in r:
                body,offset = source[r["section"]]
                r["tex_lines"] = coordinates(body,r["quote"],offset,r["id"])
            else:
                coordinates(expanded[r["expansion"]],r["quote"],0,r["id"])
                r.pop("tex_lines",None)
    layer["edition"] = {"sha256":digest,"lines":len(lines),
                       "sections":[{"name":s,"tex_lines":[a+1,b]} for s,_,a,b in parts]}
    layer.update(expansions=anchors,**rows)
    sections = [{
        "section":s,"title":title,"pages":pages.get(s),"tex_lines":[a+1,b],
        "words":len(source[s][0].split()),"labels":LABEL.findall(source[s][0]),
        "printed_rows":{k:sum(r.get("section")==s for r in rows[k]) for k in LAYERS},
        "expansions_anchored":sum(x["section"]==s for x in exps),
    } for s,title,a,b in parts]
    for file,value in (("rows.json",rows),("short-layer.json",layer),("sections.json",sections)):
        (data/file).write_text(json.dumps(value,ensure_ascii=False,indent=1)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=ROOT)
    parser.add_argument("--aux-dir",type=Path,help="Compiled short paper, AUX and SyncTeX directory")
    a = parser.parse_args()
    refresh(a.root,a.aux_dir)
