#!/usr/bin/env python3
"""Build section-sized, searchable reading data from the annotated TeX sources."""

from __future__ import annotations

import argparse
import gzip
import json
import re
import subprocess
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from html import escape, unescape
from pathlib import Path
from urllib.parse import quote

from graph import reader_overview

from check_backend import (
    BIB,
    CITE,
    DOCS,
    KINDS,
    LABEL,
    REF,
    ROOT,
    check,
    digest,
    original_pages,
    read,
    tex_lines,
    uncomment,
    unique_span,
    verify_sources,
)

ORIGINAL_PDF = (
    "https://raw.githubusercontent.com/mrubinst/alpoge-claude-rh-explained/"
    "524b1d1d9d95a0e4b74055a0fff79d0b4d817edd/rh-outline.pdf"
)
THEOREMS = "theorem|lemma|corollary|proposition|remark|definition|example|maintheorem|gramcorollary"
DISPLAY = re.compile(r"\\begin\{(equation\*?|align\*?|gather\*?)\}(.*?)\\end\{\1\}", re.DOTALL)
TABLE = re.compile(r"\\begin\{(tabular|longtable)\}.*?\\end\{\1\}", re.DOTALL)
MATH = re.compile(r"\\\[.*?\\\]|\\\(.*?\\\)|(?<!\\)\$\$(.*?)\$\$|(?<!\\)\$(?:\\.|[^$])*?(?<!\\)\$", re.DOTALL)
PANDOC_MATH_SOURCE = re.compile(r'<span class="math (inline|display)">(.*?)</span>', re.DOTALL)
SLOT = re.compile(r"RHVOUT(\d{6})VHR")
CLEAN_TITLE = {"front": "Abstract", "begin": "References"}
MACROS = {
    "Q": r"\mathbb{Q}",
    "R": r"\mathbb{R}",
    "C": r"\mathbb{C}",
    "Z": r"\mathbb{Z}",
    "cO": r"\mathcal{O}",
    "re": r"\operatorname{Re}",
    "im": r"\operatorname{Im}",
    "sl": r"\mathrm{sl}",
}


def write_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


def pdf_destination_pages(pdf):
    listing = subprocess.check_output(["pdfinfo", "-dests", str(pdf)], text=True)
    return {
        name: int(page)
        for page, name in re.findall(r'^\s*(\d+)\s+\[[^\n]*?\]\s+"([^"\n]+)"', listing, re.MULTILINE)
    }


def collect_numbers(root, aux_dir):
    result = {}
    for key in ("short", "expansions", "full"):
        name = DOCS[key]
        compiled_tex = aux_dir / (name + ".tex")
        if compiled_tex.is_file():
            check(
                digest(compiled_tex) == digest(root / "paper" / (name + ".tex")),
                f"{name}: the typeset TeX differs from the published source",
            )
        archived = root / "paper" / (name + ".pdf")
        replay = aux_dir / (name + ".pdf")
        if digest(replay) != digest(archived):
            # TeX can write a different timestamp when the printed PDF is identical.
            def printed(path):
                return subprocess.check_output(["pdftotext", "-layout", str(path), "-"])

            check(
                printed(replay) == printed(archived),
                f"{name}: typeset PDF differs from the published edition",
            )
        aux = (aux_dir / f"{name}.aux").read_text()
        aux = re.sub(r"\{\{\\textbf\s*\{([0-9]+)\.\}\}\}", r"\1", aux)
        aux = re.sub(r"\{\{([A-Z])\}\}", r"{\1}", aux)
        result[key] = {
            "sha256": digest(root / "paper" / f"{name}.tex"),
            "pdf_sha256": digest(archived),
            "labels": {
                k: {"number": n, "page": int(p)}
                for k, n, p in re.findall(r"^\\newlabel\{([^}]+)\}\{\{([^{}]*)\}\{(\d+)\}", aux, re.MULTILINE)
            },
            "citations": dict(re.findall(r"^\\bibcite\{([^}]+)\}\{([^}]+)\}", aux, re.MULTILINE)),
        }
        check(result[key]["labels"] and result[key]["citations"], f"no reference metadata in {name}.aux")
        if key in ("short", "expansions"):
            # A postponed theorem block can land one page after its AUX label.
            destinations = pdf_destination_pages(archived)
            labels = result[key]["labels"]
            for label, dest in re.findall(r"^\\newlabel\{([^}]+)\}.*\{([^{}]+)\}\{\}\}$", aux, re.MULTILINE):
                if label in labels and dest in destinations and destinations[dest] != labels[label]["page"]:
                    labels[label]["pdfPage"] = destinations[dest]
    # Exact source-line-to-PDF-page mapping comes from glyph records in the full
    # edition's SyncTeX output. An unmapped phrase retains its section-level fallback.
    synctex = aux_dir / (DOCS["full"] + ".synctex.gz")
    with gzip.open(synctex, "rt") as sync:
        main_input, page = None, None
        pages = defaultdict(set)
        for line in sync:
            if line.startswith("Input:"):
                _, idx, path = line.rstrip().split(":", 2)
                if Path(path).name == DOCS["full"] + ".tex":
                    main_input = idx
            elif line.startswith("{") and line[1:].strip().isdigit():
                page = int(line[1:].strip())
            elif (m := re.match(r"[xg](\d+),(\d+):", line)) and m[1] == main_input and page is not None:
                pages[int(m[2])].add(page)
    check(pages, "full edition SyncTeX contains no glyph positions")
    result["full"]["source_pages"] = {}
    for exp in read(root / "data/expansions.json"):
        source = exp.get("source") or {}
        lines = source.get("tex_lines")
        if not lines:
            continue
        start, end = lines
        exact = sorted({page for n in range(start, end + 1) for page in pages.get(n, ())})
        if exact:
            result["full"]["source_pages"][exp["id"]] = {"lines": lines, "pages": exact}
    return result


def pandoc(source, format_name, math="--mathml"):
    # TeXMath accepts the modern equivalents of these legacy typesetting commands.
    source = re.sub(r"\{\\rm\s+([^{}]+)\}", r"\\mathrm{\1}", source)
    source = source.replace(r"\hbox{", r"\text{").replace(r"\dbinom", r"\binom")
    source = source.replace(r"\Big\downarrow\rlap{$\scriptstyle", r"\downarrow_{")
    source = re.sub(r"(\\downarrow_\{.*?)\$\}", r"\1}", source)
    source = source.replace(r"\qquad\status{computed}", r"\qquad\text{[computed]}")
    call = subprocess.run(
        ["pandoc", "--sandbox", "--from", format_name, "--to", "html5", math, "--wrap=none"],
        input=source,
        capture_output=True,
        text=True,
        check=True,
    )
    check(not call.stderr.strip(), f"Pandoc {format_name}: {call.stderr[:2000]}")
    return call.stdout.strip()


def typeset_annotations(fields):
    # Pandoc's --katex mode preserves TeX in spans while converting the surrounding prose.
    formulas = [
        {"locator": locator, "displayMode": math[1] == "display", "tex": unescape(math[2])}
        for locator, html in fields
        for math in PANDOC_MATH_SOURCE.finditer(html)
    ]
    if not formulas:
        return [html for _, html in fields]
    call = subprocess.run(
        ["node", str(ROOT / "web/scripts/render-annotation-math.mjs")],
        input=json.dumps(formulas),
        capture_output=True,
        text=True,
    )
    check(call.returncode == 0, f"KaTeX annotation rendering failed:\n{call.stderr.strip()}")
    markup = json.loads(call.stdout)
    check(len(markup) == len(formulas), "KaTeX rendering lost an annotation formula")
    rendered = iter(markup)
    return [PANDOC_MATH_SOURCE.sub(lambda _: next(rendered), html) for _, html in fields]


def boundary(idx, spans, *, start=False):
    """Move to a safe edge without splitting a TeX command, group, or math token."""
    while True:
        containing = [(a, b) for a, b in spans if a < idx < b]
        next_idx = (
            min((a for a, _ in containing), default=idx)
            if start
            else max((b for _, b in containing), default=idx)
        )
        if next_idx == idx:
            return idx
        idx = next_idx


def protected(text):
    spans = [m.span() for pat in (DISPLAY, TABLE, MATH) for m in pat.finditer(text)]
    groups = {}
    stack = []
    for token in re.finditer(r"\\.|[{}]", text):
        if token.group() == "{":
            stack.append(token.start())
        elif token.group() == "}" and stack:
            groups[stack.pop()] = token.end()
    spans.extend(groups.items())
    for command in re.finditer(r"\\[a-zA-Z@]+\*?", text):
        end = command.end()
        optional = command.group().rstrip("*") in {
            r"\begin",
            r"\section",
            r"\subsection",
            r"\paragraph",
            r"\cite",
            r"\item",
            r"\sqrt",
            r"\hyperref",
            r"\footnote",
            r"\bibitem",
            r"\includegraphics",
            r"\newcommand",
            r"\renewcommand",
            r"\newtheorem",
        }
        # Treat each control sequence and its brace and bracket arguments as a single token.
        while end < len(text):
            arg = re.match(r"[ \t]*(?=[{\[])", text[end:])
            if not arg:
                break
            pos = end + len(arg.group())
            if text[pos] == "{":
                if pos not in groups:
                    break
                end = groups[pos]
            else:
                if not optional:
                    break
                # Skip balanced braces while finding an optional argument's terminator.
                scan = pos + 1
                while scan < len(text) and text[scan] != "]":
                    scan = groups.get(scan, scan + 1)
                if scan == len(text):
                    break
                end = scan + 1
        spans.append((command.start(), end))
    return spans


def anchor_map(owner, text, rows, expansions, first_line):
    groups = defaultdict(list)
    spans = protected(text)
    for kind, values, field in [("records", rows, "quote"), ("expansions", expansions, "anchor_quote")]:
        for row in values:
            a, b = unique_span(text, row[field], row["id"])
            safe = boundary(b, spans)
            groups[safe].append((kind, row["id"], row[field], a, b))
    anchors, insert = {}, defaultdict(str)
    maths = {m.span() for pattern in (DISPLAY, MATH) for m in pattern.finditer(text)}
    structural = re.compile(r"\\(?:begin|end|label|section|subsection|paragraph|item|bibitem|setcounter)\b")

    for point, group in sorted(groups.items()):
        key = "at-" + min(i[1] for i in group)
        line_pair = tex_lines(text, min(i[3] for i in group), max(i[4] for i in group), first_line)
        obj = {
            "records": [],
            "expansions": [],
            "quote": min((i[2] for i in group), key=len),
            "tex_lines": line_pair,
            "sources": {},
        }
        for role, rid, phrase, a, b in group:
            obj[role].append(rid)
            obj["sources"][rid] = {
                "quote": phrase,
                "start": a,
                "end": b,
                "tex_lines": tex_lines(text, a, b, first_line),
            }
        anchors[key] = obj
        count = len(group)
        label = f"Open {count} {'item' if count == 1 else 'items'} at this passage"
        # The group label uses one exact source quote. Preserve the complete containing
        # math token when that quote begins or ends inside a formula. For a structural
        # marker or table-wide fallback the button alone describes the anchored position.
        _, _, phrase, a, b = min(group, key=lambda entry: len(entry[2]))
        start = boundary(a, spans, start=True)
        safe_start = start == a or any(lo == start and lo < a < hi for lo, hi in maths)
        safe_end = point == b or any(hi == point and lo < b < hi for lo, hi in maths)
        marker_command = re.search(r"\\phantomsection\s*$", text[:start])
        if marker_command:
            start = marker_command.start()
        complete_heading = re.fullmatch(
            r"\\(?:section|subsection|paragraph)\*?\{([^{}]+)\}", text[start:point]
        )
        if complete_heading and (phrase == complete_heading[1] or phrase == complete_heading[0]):
            safe_start = safe_end = True
        if (
            safe_start
            and safe_end
            and start < point
            and (complete_heading or not structural.match(phrase.lstrip()))
        ):
            insert[start] += f'<span data-topic-start="{escape(key, quote=True)}" aria-hidden="true"></span>'
        insert[point] = (
            f'<button class="reader-anchor" type="button" data-anchor="{escape(key, quote=True)}"'
            f' aria-label="{label}">{count}</button>' + insert[point]
        )
    return anchors, insert


def display_rows(body):
    # Only an outer alignment row increments the counter; substack and nested arrays do not.
    rows = []
    level = start = 0
    for m in re.finditer(r"\\\\|\\[{}]|[{}]|\\(begin|end)\{[^}]+\}", body):
        if m.group() == "{" or m[1] == "begin":
            level += 1
        elif m.group() == "}" or m[1] == "end":
            level -= 1
        elif m.group() == r"\\" and level == 0:
            rows.append(body[start : m.start()])
            start = m.end()
    return [*rows, body[start:]]


def printed_numbers(text, section_num, labels):
    """Use the amsart counters in source order, checking labeled values against actual TeX."""
    event = re.compile(
        r"\\setcounter\{(equation|theorem)\}\{(\d+)\}"
        r"|\\begin\{(" + THEOREMS + r")\}"
        r"|\\begin\{(equation\*?|align\*?|gather\*?)\}(.*?)\\end\{\4\}",
        re.DOTALL,
    )
    eq = thm = 0
    displays, statements = [], []
    for m in event.finditer(uncomment(text)):
        counter, value, theorem, environment, body = m.groups()
        if counter == "equation":
            eq = int(value)
        elif counter == "theorem":
            thm = int(value)
        elif theorem:
            if theorem in {"maintheorem", "gramcorollary"}:
                statements.append(None)
            else:
                thm += 1
                statements.append(f"{section_num}.{thm}")
        else:
            values = []
            for line in display_rows(body) if environment.rstrip("*") in {"align", "gather"} else [body]:
                tag = re.search(r"\\tag\{([^}]+)\}", line)
                if tag:
                    values.append(tag[1])
                elif not environment.endswith("*") and not re.search(r"\\(?:nonumber|notag)\b", line):
                    eq += 1
                    values.append(f"{section_num}.{eq}")
                for k in LABEL.findall(line):
                    check(
                        values and labels[k]["number"] == values[-1],
                        f"{k}: expected {labels[k]['number']} from TeX, inferred {values}",
                    )
            displays.append(values)
    return iter(displays), iter(statements)


AUTHOR_DISPLAY = re.compile(
    r"\\begin\{(equation\*?|align\*?|gather\*?)\}(.*?)\\end\{\1\}|\\\[(.*?)\\\]|(?<!\\)\$\$(.*?)\$\$",
    re.DOTALL,
)


def bind_formula_sources(html, tex, first_line):
    """Bind each native display to its own authored TeX before any HTML marker substitution."""
    # Preserve source offsets while ignoring delimiters in TeX comments.
    source_text = re.sub(r"(?<!\\)%[^\n]*", lambda m: " " * len(m[0]), tex)
    matches = iter(AUTHOR_DISPLAY.finditer(source_text))

    def bind(element):
        m = next(matches, None)
        check(m is not None, "rendered display has no authored formula")
        env = m[1] or ("brackets" if m[3] is not None else "dollars")
        body = next(x for x in m.groups()[1:] if x is not None)
        labels = LABEL.findall(body)
        source = LABEL.sub("", body).strip()
        if env.rstrip("*") in ("align", "gather"):
            source = r"\begin{" + env + "}\n" + source + "\n" + r"\end{" + env + "}"
        start, end = tex_lines(tex, m.start(), m.end(), first_line)
        attrs = (
            f' data-source-tex="{attr(source)}" data-source-environment="{attr(env)}"'
            f' data-source-lines="{start}-{end}"'
        )
        if labels:
            attrs += f' data-source-labels="{attr(" ".join(labels))}"'
        return element[0] + attrs

    html = re.sub(r'<math display="block"', bind, html)
    check(next(matches, None) is None, "authored formula has no rendered display")
    return html


def nav_title(text):
    # These titles are plain text except for a handful of paper symbols.
    return re.sub(r"\$([^$]+)\$", lambda m: m.group(1), text).replace(r"\chi", "χ").replace(r"\Delta", "Δ")


def attr(s):
    return escape(str(s), quote=True)


def loc(label):
    return f'<span id="loc-{attr(label)}" class="reference-target" aria-hidden="true"></span>'


class Renderer:
    def __init__(self, numbers, decls, pages, labels, preamble, docs):
        self.numbers, self.decls, self.pages, self.labels = numbers, decls, pages, labels
        self.preamble, self.docs = preamble, docs

    def route(self, family, key):
        if family == "lean":
            declaration = self.decls[key]
            return {
                "href": declaration["url"],
                "data-lean-name": key,
                "data-lean-line": declaration["lines"][0],
            }
        lookup = "ref:" + key if family == "ref" else key
        if lookup in self.labels:
            t = self.labels[lookup]
            return {
                "href": "#" + quote(lookup, safe=":-"),
                "data-target-kind": t["kind"],
                "data-target-id": t["id"],
                "data-label": lookup,
            }
        if family == "mark" and key in self.pages:
            return {"href": self.docs["outline"] + "#page=" + str(self.pages[key])}
        if family == "ref" and key in self.numbers["expansions"]["citations"]:
            return {"href": self.docs["expansions"] + "#nameddest=cite." + quote(key, safe="")}
        raise ValueError(f"missing {family} route {key}")

    def link(self, family, key, content):
        attrs = self.route(family, key)
        return "<a " + " ".join(f'{k}="{attr(v)}"' for k, v in attrs.items()) + ">" + content + "</a>"

    def record_html(self, rows):
        fields = []
        saves = []

        def add(row, key, string, locator):
            if not string:
                return
            saves.append((row, key, locator))
            fields.append(re.sub(r"\\(Q|R|C|Z|cO|re|im|sl)\b", lambda m: MACROS[m[1]], string))

        for row in rows:
            rid = row["id"]
            add(row, "html", row.get("note"), f"{rid} note")
            add(row, "explanationHtml", row.get("explanation"), f"{rid} explanation")
            add(row, "statementHtml", row.get("statement"), f"{rid} statement")
            if row.get("questions"):
                row["questionsHtml"] = []
                for number, question in enumerate(row["questions"], 1):
                    q = {}
                    row["questionsHtml"].append(q)
                    for k in ("question", "answer"):
                        add(q, k, question[k], f"{rid} Q&A {number} {k}")
        if not fields:
            return
        delim = "\n\nRHVFIELDSEPARATORVHR\n\n"
        check(all("RHVFIELDSEPARATORVHR" not in f for f in fields), "reserved separator in a note")
        out = pandoc(delim.join(fields), "markdown-raw_html-raw_tex-smart", math="--katex")
        pieces = re.split(r"\s*<p>RHVFIELDSEPARATORVHR</p>\s*", out)
        check(len(pieces) == len(saves), "lost a Markdown field")
        rendered = typeset_annotations([
            (locator, html) for (_, _, locator), html in zip(saves, pieces, strict=True)
        ])

        def route_match(m):
            return self.link(m[1], unescape(m[2]), m[3])

        for (row, key, _), value in zip(saves, rendered, strict=True):
            row[key] = re.sub(
                r'<a href="#(mark|lean|ref):([^"]*)">(.*?)</a>', route_match, value, flags=re.DOTALL
            )

    def references_html(self, rows):
        # Bibliography strings are LaTeX, whereas the accompanying comparison notes are Markdown.
        locators = {
            row["reference"]: f"{row['id']} bibliography" for row in rows if row.get("reference")
        }
        unique = sorted(locators)
        sep = "\n\nRHVREFSEPARATORVHR\n\n"
        doc = self.preamble + "\n\\begin{document}\n" + sep.join(unique) + "\n\\end{document}"
        parts = re.split(r"\s*<p>RHVREFSEPARATORVHR</p>\s*", pandoc(doc, "latex", math="--katex"))
        check(len(unique) == len(parts), "lost a bibliography entry")
        rendered = typeset_annotations([
            (locators[reference], html) for reference, html in zip(unique, parts, strict=True)
        ])
        cache = dict(zip(unique, rendered, strict=True))
        for row in rows:
            row["referenceHtml"] = cache[row["reference"]]

    def document(self, text, inserts, mode, own_id):
        if mode == "expansions":
            number = self.labels["exp:" + own_id]["number"]
        else:
            number = next(
                (
                    self.labels[k]["number"]
                    for k in LABEL.findall(uncomment(text))
                    if k.startswith("sec:") and k in self.labels
                ),
                None,
            )
        equation_nums, statement_nums = printed_numbers(text, number, self.labels)
        slots = []

        def slot(html):
            slots.append(html)
            return "{RHVOUT" + f"{len(slots) - 1:06d}" + "VHR}"

        for pt, markup in sorted(inserts.items(), reverse=True):
            text = text[:pt] + slot(markup) + text[pt:]
        src = self.numbers[mode]
        cites = src["citations"]

        def cite(m):
            keys = [k.strip() for k in m[2].split(",")]
            nums = [self.link("ref", k, attr(cites[k])) for k in keys]
            # Keep TeX page locators in the converter, including en dashes and nonbreaking spaces.
            return slot("[" + ", ".join(nums)) + (", " + m[1] if m[1] else "") + slot("]")

        text = CITE.sub(cite, text)

        def ref(m):
            label = m[2]
            number = self.labels[label]["number"]
            printable = f"({number})" if m[1] == "eqref" else number
            return slot(self.link("mark", label, attr(printable)))

        text = REF.sub(ref, text)

        # Pandoc starts theorem numbering at 1 on each fragment. Replace those numbers below
        # with the typesetter's values. Formula anchors belong outside MathML.
        def math_block(m):
            env, body = m[1], m[2]
            labs = LABEL.findall(body)
            body = LABEL.sub("", body)
            if r"\tag{M}" in body and "eq:M" not in labs:
                labs.append("eq:M")
                body = body.replace(r"\tag{M}", "")
            html = "".join(loc(k) for k in labs)
            html += "".join(f'<span class="equation-number">({attr(n)})</span>' for n in next(equation_nums))
            return f"\\begin{{{env}}}{body}\\end{{{env}}}" + (slot(html) if html else "")

        text = DISPLAY.sub(math_block, text)
        labels = LABEL.findall(text)
        # Bibliography items are kept as paragraphs, including links, titles and diacritics.
        text = re.sub(r"\\begin\{thebibliography\}\{[^}]+\}", r"\\section*{References}", text)
        text = text.replace(r"\end{thebibliography}", "")
        text = BIB.sub(
            lambda m: "\n\n" + slot(loc("ref:" + m[1]) + f"<strong>[{attr(cites[m[1]])}]</strong>") + " ",
            text,
        )
        if own_id == "front":
            head = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", text, re.DOTALL)
            check(head is not None, "no abstract found")
            text = head[1]
        text = text.replace(r"\begin{samepage}", "").replace(r"\end{samepage}", "")
        text = re.sub(r"\\nopagebreak(?:\[\d+\])?", "", text)
        text = text.replace(r"\nolinkurl", r"\texttt")
        doc = self.preamble + "\n\\begin{document}\n" + text + "\n\\end{document}\n"
        html = pandoc(doc, "latex", math="--katex" if mode == "expansions" else "--mathml")
        for label in labels:
            if label not in self.labels:
                continue
            pattern = r'(<[^>]+ id="' + re.escape(attr(label)) + r'"[^>]*>)'
            if re.search(pattern, html):
                html = re.sub(pattern, lambda m, label=label: loc(label) + m[1], html, count=1)
            else:
                # No visible box (an explicit tag, paragraph bookmark, or unnumbered theorem).
                # A fresh source marker outside TeX math preserves its exact destination.
                raise ValueError(f"{own_id}: converter lost source label {label}")

        def statement(m):
            actual = next(statement_nums)
            # Starred theorem environments deliberately have no printed number.
            return m[1] + (" " + actual if actual is not None else "") + m[2]

        html = re.sub(
            r'(<div\b[^>]*class="(?:' + THEOREMS + r')"[^>]*>\s*<p><(?:strong|em)>'
            r"(?:Theorem|Lemma|Corollary|Proposition|Remark|Definition|Example))(?: [\d.]+)?(</(?:strong|em)>)",
            statement,
            html,
        )
        check(next(statement_nums, False) is False, f"{own_id}: missing theorem heading")
        used = SLOT.findall(html)
        check(
            len(used) == len(set(used)) == len(slots),
            f"{own_id}: converter lost or duplicated a reference/anchor: {len(used)}/{len(slots)}",
        )
        html = SLOT.sub(lambda m: slots[int(m[1])], html)
        kind = "expansion" if mode == "expansions" else "section"
        if kind == "expansion":
            html = loc("exp:" + own_id) + html
        # Pandoc emits bare fragments for hyperref and footnotes. These must
        # navigate the same router as references inserted from edited notes.
        foot = re.compile(r'((?:id|href)=")(#?)(fn(?:ref)?[0-9]+|footnotes-end-of-document)"')
        html = foot.sub(lambda m: m[1] + m[2] + own_id + "-" + m[3] + '"', html)

        def local_link(m):
            tag, target = m[0], unescape(m[1])
            if "data-target-kind=" in tag:
                return tag
            if target in self.labels:
                attrs = self.route("mark", target)
            else:
                check(f'id="{attr(target)}"' in html, f"{own_id}: unbound local HTML link {target}")
                attrs = {"data-target-kind": kind, "data-target-id": own_id, "data-label": target}
            suffix = " ".join(f'{k}="{attr(v)}"' for k, v in attrs.items() if k != "href")
            return tag[:-1] + " " + suffix + ">"

        return re.sub(r'<a\b[^>]*\bhref="#([^"]+)"[^>]*>', local_link, html)


def build(root, out):
    data, paper = root / "data", root / "paper"
    numbers = read(data / "reference-numbers.json")
    verify_sources(root, numbers)
    layer, rows, decls, parts = [
        read(data / file) for file in ("short-layer.json", "rows.json", "declarations.json", "sections.json")
    ]
    exps = {e["id"]: e for e in layer["expansions"]}
    short = (paper / "Rubinstein-short.tex").read_text()
    lines = short.splitlines(keepends=True)
    # Keep the theorem and macro declarations. Bibliographic metadata belongs to the site masthead.
    preamble = short[: short.index(r"\title")]
    docs = {k: "paper/" + v + ".pdf" for k, v in DOCS.items()}
    docs["outline"] = ORIGINAL_PDF
    docs["outlinePrevious"] = "paper/rh-outline-v1.5.6.pdf"
    sections, expansions, labels = [], [], {}
    texts, offsets = {}, {}
    for p in parts:
        sid = p["section"]
        if sid in ("end", "appendix"):
            continue
        a, b = p["tex_lines"]
        text = "".join(lines[a - 1 : b])
        texts[sid], offsets[sid] = text, a
        labs = LABEL.findall(uncomment(text))
        number = next((numbers["short"]["labels"][k]["number"] for k in labs if k.startswith("sec:")), None)
        for k in labs:
            labels[k] = {"kind": "section", "id": sid, **numbers["short"]["labels"][k]}
        if r"\tag{M}" in text:
            labels["eq:M"] = {"kind": "section", "id": sid, "number": "M"}
        for k in BIB.findall(uncomment(text)):
            labels["ref:" + k] = {"kind": "section", "id": sid, "number": numbers["short"]["citations"][k]}
        sections.append(
            {
                "id": sid,
                "title": nav_title(p["title"] or CLEAN_TITLE[sid]),
                "number": number,
                "file": f"data/section/{sid}.json",
                "pages": p.get("pages"),
            }
        )
    full_by_section = {
        k.replace(":", "-"): v["page"] for k, v in numbers["full"]["labels"].items() if k.startswith("sec:")
    }
    for eid, e in exps.items():
        texts[eid], offsets[eid] = e["tex"], 1
        dest = {"kind": "expansion", "id": eid}
        for lab in ["exp:" + eid, *LABEL.findall(uncomment(e["tex"]))]:
            check(lab not in labels, f"duplicate cross-edition target {lab}")
            labels[lab] = {**dest, **numbers["expansions"]["labels"][lab]}
        src = e.get("source") or {}
        item = {
            "id": eid,
            "title": nav_title(e["title"]),
            "kind": e["kind"],
            "section": e["section"],
            "file": f"data/expansion/{eid}.json",
            "page": labels["exp:" + eid].get("pdfPage", labels["exp:" + eid]["page"]),
            "source": src if src.get("tex_lines") else None,
        }
        if e.get("explanation"):
            item["explanation"] = e["explanation"]
        if src.get("tex_lines") and src.get("section") in full_by_section:
            item["fullSectionPage"] = full_by_section[src["section"]]
        mapped = numbers["full"].get("source_pages", {}).get(eid)
        if mapped:
            check(src.get("tex_lines") == mapped["lines"], f"{eid}: stale full-edition page mapping")
            item["fullEditionPage"] = mapped["pages"][0]
        expansions.append(item)
    pages = original_pages(root)
    render = Renderer(numbers, decls, pages, labels, preamble, docs)
    by_owner = defaultdict(list)
    by_section = defaultdict(list)
    row_locations = {}
    literature = read(data / "literature-sources.json")["rows"]
    for e in exps.values():
        by_section[e["section"]].append(e)
    for kind in KINDS:
        for row in rows[kind]:
            owner = row.get("expansion") or row["section"]
            row["kind"] = kind
            if kind == "ties":
                row["declaration"] = {"name": row["lean_name"], **decls[row["lean_name"]]}
            if kind == "literature_ties":
                source = literature[row["id"]]
                row.update(
                    source_url=source["url"],
                    sources=source["sources"],
                    source_status=source["status"],
                    source_basis=source["basis"],
                    source_locator=source["locator"],
                )
            by_owner[owner].append(row)
            row_locations[row["id"]] = {
                "kind": "expansion" if row.get("expansion") else "section",
                "id": owner,
            }
    render.record_html([*expansions, *(r for values in by_owner.values() for r in values)])
    render.references_html(rows["literature_ties"])

    def build_one(item):
        ident = item["id"]
        located = by_owner[ident]
        nested = by_section[ident]
        anchors, inserts = anchor_map(ident, texts[ident], located, nested, offsets[ident])
        html = render.document(texts[ident], inserts, "expansions" if ident in exps else "short", ident)
        for aid, anchor in anchors.items():
            for rid in anchor["records"]:
                row_locations[rid]["anchor"] = aid
        payload = {
            **item,
            "html": html,
            "anchors": anchors,
            "records": {r["id"]: r for r in located},
            "expansions": [e["id"] for e in nested],
        }
        counts = {kind: sum(r["kind"] == kind for r in located) for kind in KINDS}
        item["count"] = {**counts, "expansions": len(nested)}
        return payload

    with ThreadPoolExecutor(max_workers=4) as pool:
        documents = list(pool.map(build_one, [*sections, *expansions]))
    rendered_expansions = iter(typeset_annotations([
        (doc["id"], doc["html"]) for doc in documents if doc["id"] in exps
    ]))
    for doc in documents:
        ident = doc["id"]
        html = next(rendered_expansions) if ident in exps else doc["html"]
        doc["html"] = bind_formula_sources(html, texts[ident], offsets[ident])
        write_json(out / doc["file"].removeprefix("data/"), doc)
    manifest = {
        "schema": 1,
        "title": "An outline of the shortened proof of the Riemann Hypothesis",
        "sections": sections,
        "expansions": expansions,
        "labels": labels,
        "documents": docs,
        "rowLocations": row_locations,
        "edition": layer["edition"]["sha256"],
    }
    records = data / "record"
    manifest["overview"] = reader_overview(records, manifest)
    manifest["primerLinks"] = [
        {key: row[key] for key in ("id", "title", "needed_at")}
        for row in read(records / "guides.json")["primer"]
    ]
    write_json(out / "reader.json", manifest)
    print(f"{len(sections)} sections, {len(expansions)} expansions, {len(row_locations)} annotated records")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--out", type=Path)
    ap.add_argument(
        "--numbers-from",
        type=Path,
        metavar="AUX_DIR",
        help="refresh reference numbers from final typesetter outputs",
    )
    args = ap.parse_args()
    if args.numbers_from:
        write_json(args.root / "data/reference-numbers.json", collect_numbers(args.root, args.numbers_from))
    else:
        build(args.root, args.out or (args.root / "build/data"))


if __name__ == "__main__":
    main()
