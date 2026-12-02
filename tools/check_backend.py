#!/usr/bin/env python3
"""Check the source edition, annotation ownership, cross-references and pinned evidence."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
KINDS = ("notes", "ties", "literature_ties")
PIN = "72fead102f663d5c7a407964a13dc0cf9d977207"
LEAN_URL = f"https://github.com/lsernau/grh-lean/blob/{PIN}/"
LABEL = re.compile(r"\\label\{([^}]+)\}")
CITE = re.compile(r"\\cite(?:\[([^\]]*)\])?\{([^}]+)\}")
REF = re.compile(r"\\(eqref|ref)\{([^}]+)\}")
BIB = re.compile(r"\\bibitem\{([^}]+)\}")
NESTED = re.compile(r"\]\(#(mark|ref|lean):([^)]*)\)")
HREF = re.compile(
    r"\\href\{https://github\.com/lsernau/grh-lean/blob/([^/}]+)/grh/src/([^}#\\]+)\\?#L(\d+)(?:-L(\d+))?\}\{"
)
DOCS = {
    "short": "Rubinstein-short",
    "expansions": "Rubinstein-expansions",
    "full": "Rubinstein-full-edition",
    "outline": "rh-outline-v1.5.6",
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def unique_span(text, quote, owner):
    """Indices into the original source allowing TeX to wrap prose over lines."""
    check(isinstance(quote, str) and quote.strip(), f"{owner}: empty source phrase")
    pattern = r"\s+".join(re.escape(word) for word in quote.split())
    it = re.finditer(pattern, text)
    first = next(it, None)
    check(
        first is not None and next(it, None) is None,
        f"{owner}: expected exactly one occurrence of {quote[:120]!r}",
    )
    return first.span()


def tex_lines(text, start, end, first_line=1):
    return [first_line + text.count("\n", 0, start), first_line + text.count("\n", 0, end - 1)]


def uncomment(text):
    return re.sub(r"(?<!\\)%[^\n]*", "", text)


def original_pages(root):
    original = read(root / "data/record/outline.json")
    pages = {
        k: v["pdf"]["page"]
        for group in ("passages", "claims")
        for k, v in original[group].items()
        if v.get("pdf", {}).get("page")
    }
    for key, item in original["appendix"]["examples"].items():
        pages["appendix:" + key] = item["page"]
    return pages


def same_unique_ids(first, second, owner):
    first_ids = [r["id"] for r in first]
    second_ids = [r["id"] for r in second]
    check(
        len(set(first_ids)) == len(first_ids)
        and len(set(second_ids)) == len(second_ids)
        and set(first_ids) == set(second_ids),
        f"{owner}: duplicate or missing IDs in mirrored records",
    )
    return {r["id"]: r for r in second}


def require_fields_equal(entry, full, fields):
    for key in fields:
        check(entry.get(key) == full.get(key), f"{entry['id']}: inconsistent {key} in mirror")


def verify_rows(data, sections, offsets, source, decls, numbers, pages):
    rows, layer, exps = data
    expansion_tex = {e["id"]: e["tex"] for e in exps}
    labels = {k for doc in ("short", "expansions") for k in numbers[doc]["labels"]}
    if source.count(r"\tag{M}") == 1:
        labels.add("eq:M")
    bib = numbers["expansions"]["citations"] | numbers["short"]["citations"]
    seen = set()
    nested = Counter()
    for kind in KINDS:
        mirror = same_unique_ids(rows[kind], layer[kind], kind)
        for row in rows[kind]:
            rid = row["id"]
            check(rid not in seen, f"duplicate record ID {rid}")
            seen.add(rid)
            require_fields_equal(mirror[rid], row, mirror[rid].keys())
            printed, supplement = row.get("section"), row.get("expansion")
            check(bool(printed) != bool(supplement), f"{rid}: must have exactly one owner")
            owners = sections if printed else expansion_tex
            owner = printed or supplement
            check(owner in owners, f"{rid}: unknown owner {owner}")
            start, end = unique_span(owners[owner], row["quote"], rid)
            if printed:
                check(
                    row["tex_lines"] == tex_lines(owners[owner], start, end, offsets[owner]),
                    f"{rid}: short-paper line range disagrees with phrase",
                )
            if kind == "ties":
                name = row["lean_name"]
                check(name in decls, f"{rid}: missing declaration {name}")
                dec = decls[name]
                a, b = row["lines"]
                check(
                    row["url"] == f"{LEAN_URL}{dec['path']}#L{a}-L{b}"
                    and a <= dec["lines"][1]
                    and b >= dec["lines"][0]
                    and dec["path"].endswith("/" + row["module"]),
                    f"{rid}: inconsistent Lean target",
                )
                check(
                    row["verdict"]
                    in {"same", "stronger", "weaker", "part", "input", "different", "background"},
                    f"{rid}: unknown Lean relation",
                )
            if kind == "literature_ties":
                check(
                    row.get("ref") and row.get("reference") and row.get("location") and row.get("statement"),
                    f"{rid}: missing citation, location or source statement",
                )
            for family, target in NESTED.findall(json.dumps(row, ensure_ascii=False)):
                pool = decls if family == "lean" else bib if family == "ref" else labels | pages.keys()
                check(target in pool, f"{rid}: unresolved {family}:{target}")
                nested[family] += 1
    check(rows["dropped"] == layer["dropped"], "dropped row mirrors differ")
    return nested


LEAN_IDENT = r"(?:«[^»]+»|[\w']+)(?:\.(?:«[^»]+»|[\w']+))*"
LEAN_SCOPE = re.compile(
    rf"(?:(?:noncomputable|public|meta|private)\s+)*(namespace|section|end|mutual)(?:\s+({LEAN_IDENT}))?"
)
LEAN_DECL = re.compile(
    r"(?:@\[[^\n]*?\]\s*)*(?:(?:noncomputable|protected|private|partial|unsafe|public)\s+)*"
    rf"(?:theorem|lemma|def|abbrev|axiom|instance|structure|class|opaque|inductive)\s+({LEAN_IDENT})"
)


def declaration_lines(lines):
    """Read command names and their enclosing namespaces in the pinned Lean sources."""
    scopes = []
    locations = {}
    depth = 0
    string = False
    for number, line in enumerate(lines, 1):
        # Comments may be nested and documentation may contain verbatim Lean commands.
        code = []
        i = 0
        while i < len(line):
            pair = line[i:i + 2]
            if depth:
                if pair in {"/-", "-/"}:
                    depth += 1 if pair == "/-" else -1
                    i += 1
            elif string:
                if line[i] == '"':
                    string = False
                elif line[i] == "\\":
                    i += 1
            elif pair == "--":
                break
            elif pair == "/-":
                depth = 1
                code.append(" ")
                i += 1
            elif line[i] == '"':
                string = True
                code.append(" ")
            else:
                code.append(line[i])
            i += 1
        command = "".join(code).strip()
        scope = LEAN_SCOPE.fullmatch(command)
        if scope:
            kind, name = scope.groups()
            parts = (name or "").replace("«", "").replace("»", "").split(".")
            if kind == "end":
                del scopes[-len(parts):]
            else:
                scopes.extend(parts if kind == "namespace" else [""] * len(parts))
        declaration = LEAN_DECL.match(command)
        if declaration:
            written = declaration[1].replace("«", "").replace("»", "")
            qualified = written.removeprefix("_root_.") if written.startswith("_root_.") else ".".join(
                part for part in (*scopes, written) if part
            )
            locations[qualified] = number
    return locations


class LeanSources:
    """Resolve statement and proof ranges from the redistributable pinned Lean project."""

    def __init__(self, root):
        self.root = root
        self.modules = {}
        self.declarations = {}

    def lines(self, module):
        check(
            module.startswith("grh/src/") and ".." not in Path(module).parts,
            f"unexpected Lean module {module}",
        )
        if module not in self.modules:
            self.modules[module] = (self.root / module.removeprefix("grh/")).read_text().splitlines()
        return self.modules[module]

    def check_range(self, name, module, lines, statement=None):
        text = self.lines(module)
        a, b = lines
        check(1 <= a <= b <= len(text), f"{name}: out-of-file Lean lines {a}–{b}")
        if module not in self.declarations:
            self.declarations[module] = declaration_lines(text)
        start = self.declarations[module].get(name)
        check(start is not None and a <= start <= b, f"{name}: missing from Lean source lines {a}–{b}")
        if statement is not None:
            count = len(statement.strip().splitlines())
            excerpt = "\n".join(text[start - 1 : min(b, start - 1 + count)]).strip()
            check(count and excerpt == statement.strip(), f"{name}: statement differs from bundled Lean source")


def verify_direct_links(owner, text, decls, source):
    hits = list(HREF.finditer(text))
    check(
        len(hits) == text.count(r"\href{https://github.com/lsernau/grh-lean/blob/"),
        f"{owner}: malformed pinned Lean address",
    )
    for m in hits:
        revision, module, first, last = m.groups()
        path = "grh/src/" + module
        a, b = int(first), int(last or first)
        check(
            revision == PIN and 1 <= a <= b <= len(source.lines(path)), f"{owner}: invalid pinned Lean range"
        )
        candidates = [
            name for name, dec in decls.items() if dec["path"] == path and a <= dec["lines"][0] <= b
        ]
        name_match = re.match(r"\\(?:nolinkurl|texttt)\{([^}]+)\}", text[m.end() :])
        if name_match:
            name = name_match[1].replace(r"\_", "_")
            candidates = [name] if name in candidates else [c for c in candidates if c.endswith("." + name)]
            check(len(candidates) == 1, f"{owner}: incorrect declaration for {name} at {path}:{a}–{b}")
        check(candidates, f"{owner}: unregistered Lean address {path}:{a}–{b}")
        for name in candidates:
            source.check_range(decls[name].get("qualified_name", name), path, [a, b])
    return len(hits)


def check_literature_sources(records, registry):
    check(
        registry.get("schema") == 1 and isinstance(registry.get("rows"), dict),
        "unknown literature-source registry",
    )
    evidence = registry["rows"]
    check({r["id"] for r in records} == set(evidence), "literature source IDs differ from annotated rows")

    def source_url(value):
        if not isinstance(value, str) or any(c.isspace() for c in value):
            return False
        link = urlsplit(value)
        return link.scheme == "https" and bool(link.hostname) and not link.username and not link.password

    counts = Counter()
    for rid, item in evidence.items():
        check(
            item.get("status") in {"confirmed", "partial", "pending"},
            f"{rid}: invalid literature verification status",
        )
        for key in ("locator", "basis"):
            check(isinstance(item.get(key), str) and item[key].strip(), f"{rid}: missing literature {key}")
        check(source_url(item.get("url")), f"{rid}: missing or invalid primary source URL")
        links = item.get("sources")
        check(isinstance(links, list) and links, f"{rid}: no literature source links")
        for link in links:
            check(
                isinstance(link.get("label"), str) and link["label"].strip() and source_url(link.get("url")),
                f"{rid}: missing label or invalid literature link",
            )
        counts[item["status"]] += 1
    return dict(counts)


def verify_sources(root, numbers):
    paper = root / "paper"
    layer = read(root / "data/short-layer.json")
    rows = read(root / "data/rows.json")
    exps = read(root / "data/expansions.json")
    parts = read(root / "data/sections.json")
    decls = read(root / "data/declarations.json")
    literature = check_literature_sources(
        rows["literature_ties"], read(root / "data/literature-sources.json")
    )
    tex = (paper / "Rubinstein-short.tex").read_text()
    fulltex = (paper / "Rubinstein-full-edition.tex").read_text()
    lines = tex.splitlines(keepends=True)
    check(
        layer["edition"]["sha256"] == digest(paper / "Rubinstein-short.tex")
        and layer["adapted_edition_sha256"] == digest(paper / "Rubinstein-full-edition.tex"),
        "short or full edition digest does not match the evidence layer",
    )
    for doc in ("short", "expansions", "full"):
        for ext, key in ((".tex", "sha256"), (".pdf", "pdf_sha256")):
            check(
                numbers[doc][key] == digest(paper / (DOCS[doc] + ext)),
                f"{doc}: stale reference numbers or PDF",
            )
    for doc in DOCS.values():
        check((paper / (doc + ".pdf")).read_bytes()[:5] == b"%PDF-", f"missing PDF for {doc}")
    sections, offsets = {}, {}
    last = 0
    check(
        [{"name": p["section"], "tex_lines": p["tex_lines"]} for p in parts] == layer["edition"]["sections"],
        "section spans disagree",
    )
    for p in parts:
        sid = p["section"]
        check(re.fullmatch(r"[A-Za-z0-9_-]+", sid), f"unsafe section identifier {sid}")
        a, b = p["tex_lines"]
        check(sid not in sections and a == last + 1 and a <= b <= len(lines), f"{sid}: invalid section range")
        last = b
        offsets[sid] = a
        sections[sid] = "".join(lines[a - 1 : b])
    check(last == len(lines) == layer["edition"]["lines"], "section ranges do not cover the paper")
    mirror = same_unique_ids(exps, layer["expansions"], "expansions")
    for e in exps:
        x = mirror[e["id"]]
        require_fields_equal(e, x, e.keys())
        check(re.fullmatch(r"[A-Za-z0-9_-]+", e["id"]), f"unsafe expansion identifier {e['id']}")
        owner = e["section"]
        check(owner in sections, f"{e['id']}: nonexistent expansion anchor section")
        a, b = unique_span(sections[owner], e["anchor_quote"], e["id"])
        check(
            tex_lines(sections[owner], a, b, offsets[owner]) == x["anchor_tex_lines"],
            f"{e['id']}: expansion opens on incorrect lines",
        )
        src = x.get("source")
        if src and src.get("tex_lines"):
            a, b = src["tex_lines"]
            check(1 <= a <= b <= len(fulltex.splitlines()), f"{e['id']}: full edition lines out of range")
            unique_span("\n".join(fulltex.splitlines()[a - 1 : b]), src["quote"], e["id"] + " full edition")
    for name, dec in decls.items():
        first, last = dec["lines"]
        check(
            0 < first <= last
            and dec["path"].startswith("grh/src/")
            and ".." not in dec["path"].split("/")
            and dec["url"]
            in {f"{LEAN_URL}{dec['path']}#L{first}-L{last}", f"{LEAN_URL}{dec['path']}#L{first}"}
            and (f"-L{last}" in dec["url"] or first == last),
            f"{name}: unpinned or inconsistent declaration URL",
        )
    source = LeanSources(root / "lean")
    for name, dec in decls.items():
        qualified = dec.get("qualified_name", name)
        check(qualified == name or qualified.endswith("." + name), f"{name}: incorrect qualified alias")
        source.check_range(qualified, dec["path"], dec["lines"], dec["statement"])
    for row in rows["ties"]:
        name = row["lean_name"]
        dec = decls[name]
        source.check_range(dec.get("qualified_name", name), dec["path"], row["lines"])
    labels = numbers["short"]["labels"] | numbers["expansions"]["labels"]
    bib = numbers["short"]["citations"] | numbers["expansions"]["citations"]
    direct = 0
    for ident, text in [("short", tex), *((e["id"], e["tex"]) for e in exps)]:
        text = uncomment(text)
        direct += verify_direct_links(ident, text, decls, source)
        for lab in LABEL.findall(text):
            check(lab in labels, f"{ident}: unnumbered source label {lab}")
        for _, lab in REF.findall(text):
            check(lab in labels, f"{ident}: no target for {lab}")
        for _, group in CITE.findall(text):
            for k in group.split(","):
                check(k.strip() in bib, f"{ident}: missing bibliography key {k}")
    nested = verify_rows((rows, layer, exps), sections, offsets, tex, decls, numbers, original_pages(root))
    return {
        "sections": len(sections),
        "expansions": len(exps),
        **{k: len(rows[k]) for k in KINDS},
        "declarations": len(decls),
        "nested_links": dict(nested),
        "direct_Lean_links": direct,
        "literature_source_status": literature,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    counts = verify_sources(args.root, read(args.root / "data/reference-numbers.json"))
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    main()
