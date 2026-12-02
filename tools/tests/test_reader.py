"""Regression tests for exact source addressing, printed counters and evidence links."""

import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_reader import Renderer, anchor_map, printed_numbers
from check_backend import (
    PIN,
    LeanSources,
    check_literature_sources,
    unique_span,
    verify_direct_links,
)


class SourceAnchors(unittest.TestCase):
    def test_match_retains_wrapped_source_coordinates(self):
        text = "Read the measured\n  remainder only."
        start, end = unique_span(text, "measured remainder", "margin note")
        self.assertEqual(text[start:end], "measured\n  remainder")
        for quote in ("missing", " ", ""):
            with self.subTest(quote=quote), self.assertRaises(ValueError):
                unique_span(text, quote, "margin note")
        with self.assertRaisesRegex(ValueError, "exactly one"):
            unique_span("the sum of the sum", "the sum", "margin note")

    def test_partial_formula_and_shared_anchors(self):
        tex = "Set $a+b=1$ and continue."
        note = {"id": "note", "quote": "a+b"}
        expansion = {"id": "proof", "anchor_quote": "b=1"}
        anchors, insertions = anchor_map("section", tex, [note], [expansion], 20)
        self.assertEqual(set(insertions), {tex.index("$"), tex.index(" and")})
        self.assertIn('data-topic-start="at-note"', insertions[tex.index("$")])
        self.assertIn('data-anchor="at-note"', insertions[tex.index(" and")])
        (group,) = anchors.values()
        self.assertEqual(group["records"], ["note"])
        self.assertEqual(group["expansions"], ["proof"])
        for record in (note, expansion):
            span = group["sources"][record["id"]]
            self.assertEqual(tex[span["start"] : span["end"]], span["quote"])
            self.assertEqual(span["tex_lines"], [20, 20])

    def test_half_open_interval_cannot_consume_a_later_phrase(self):
        tex = (
            r"Let $f\colon[0,\infty)$ be given. If $x>1$, it converges for all $s$. "
            r"See \cite[p.~3]{source}."
        )
        note = {"id": "n", "quote": "$x>1$, it converges"}
        _, positions = anchor_map("test", tex, [note], [], 1)
        begin = tex.index(note["quote"])
        self.assertEqual(set(positions), {begin, begin + len(note["quote"])})
        self.assertIn('data-topic-start="at-n"', positions[begin])

    def test_printed_counters_and_starred_theorems(self):
        tex = r"""
\begin{maintheorem} Main \end{maintheorem}
\setcounter{theorem}{2}
\begin{lemma} An input \end{lemma}
\setcounter{equation}{7}
\begin{align}
A &= \sum_{\substack{x\\y}} B \label{eq:A} \\
C &=D \label{eq:C}
\end{align}
"""
        labels = {"eq:A": {"number": "4.8"}, "eq:C": {"number": "4.9"}}
        equations, statements = printed_numbers(tex, "4", labels)
        self.assertEqual(list(equations), [["4.8", "4.9"]])
        self.assertEqual(list(statements), [None, "4.3"])
        labels["eq:C"]["number"] = "4.8"
        with self.assertRaisesRegex(ValueError, "eq:C"):
            printed_numbers(tex, "4", labels)

    def test_lean_overlay_preserves_the_exact_pinned_address(self):
        url = f"https://github.com/lsernau/grh-lean/blob/{PIN}/grh/src/Example.lean#L4-L7"
        declaration = {"url": url, "lines": [4, 7]}
        renderer = Renderer({}, {"Example.main": declaration}, {}, {}, "", {})
        self.assertEqual(
            renderer.route("lean", "Example.main"),
            {"href": url, "data-lean-name": "Example.main", "data-lean-line": 4},
        )

    def test_pandoc_routes_hyperrefs_and_local_footnotes(self):
        preamble = r"\documentclass{amsart}\newtheorem*{maintheorem}{Theorem}"
        numbers = {"short": {"citations": {}}}
        labels = {"step:1": {"kind": "expansion", "id": "steps", "number": "1"}}
        renderer = Renderer(numbers, {}, {}, labels, preamble, {})
        source = (
            r"\begin{maintheorem}Read \hyperref[step:1]{the first step}."
            r"\footnote{This note belongs to the paper.}\end{maintheorem}"
        )
        html = renderer.document(source, {}, "short", "sec-test")
        self.assertIn("<strong>Theorem</strong>", html)
        self.assertIn('data-target-id="steps" data-label="step:1"', html)
        self.assertIn('id="sec-test-fn1"', html)
        self.assertIn('data-target-id="sec-test" data-label="sec-test-fnref1"', html)


class LiteratureVerification(unittest.TestCase):
    def test_every_row_has_a_scoped_verification_and_source(self):
        pages = [{"label": "Publisher’s edition", "url": "https://example.org/paper"}]
        primary = {
            "url": pages[0]["url"],
            "sources": pages,
            "status": "partial",
            "basis": "The text states the special case.",
            "locator": "Theorem 3, p. 12",
        }
        registry = {"schema": 1, "rows": {"l001": primary}}
        rows = [{"id": "l001"}]
        self.assertEqual(check_literature_sources(rows, registry), {"partial": 1})
        for changes in (
            {"sources": []},
            {"status": "verified proof"},
            {"url": "javascript:alert(1)"},
            {"basis": ""},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                check_literature_sources(rows, {"schema": 1, "rows": {"l001": primary | changes}})
        with self.assertRaisesRegex(ValueError, "IDs differ"):
            check_literature_sources(rows + [{"id": "l002"}], registry)


class PinnedDeclarations(unittest.TestCase):
    def test_preceding_comment_and_wrong_line_and_pin(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            (root / "src/Example.lean").write_text(
                "/-- The main bound. -/\ntheorem Example.main : True := by\n  trivial\n"
            )
            sources = LeanSources(root)
            sources.check_range("Example.main", "grh/src/Example.lean", [1, 3])
            with self.assertRaisesRegex(ValueError, "missing from"):
                sources.check_range("Example.main", "grh/src/Example.lean", [1, 1])
            decls = {"Example.main": {"path": "grh/src/Example.lean", "lines": [1, 2]}}
            base = f"https://github.com/lsernau/grh-lean/blob/{PIN}/grh/src/Example.lean"
            link = r"\href{" + base + r"\#L1-L3}{\texttt{Example.main}}"
            self.assertEqual(verify_direct_links("paper", link, decls, sources), 1)
            with self.assertRaisesRegex(ValueError, "invalid pinned"):
                verify_direct_links("paper", link.replace(PIN, "main"), decls, sources)
            with self.assertRaisesRegex(ValueError, "incorrect declaration"):
                verify_direct_links("paper", link.replace("Example.main", "Example.other"), decls, sources)
            with self.assertRaisesRegex(ValueError, "malformed"):
                verify_direct_links("paper", link.replace("-L3", "-3"), decls, sources)

    def test_namespaces_distinguish_identical_headers_and_ignore_documentation(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src").mkdir()
            statement = "lemma span_eq_top : True := by"
            lines = [
                "namespace New", statement, "  trivial", "namespace Data", "section Estimates",
                "/-- The following is an example, /- not code -/:", statement, "-/",
                statement, "  trivial", "end Estimates", "end Data", "end New",
            ]
            (root / "src/Spans.lean").write_text("\n".join(lines))
            source = LeanSources(root)
            source.check_range("New.span_eq_top", "grh/src/Spans.lean", [2, 3], statement)
            source.check_range("New.Data.span_eq_top", "grh/src/Spans.lean", [6, 10], statement)
            with self.assertRaisesRegex(ValueError, "statement differs"):
                source.check_range("New.Data.span_eq_top", "grh/src/Spans.lean", [6, 10], "lemma span_eq_top")
            for bounds in ([2, 3], [6, 8]):
                with self.subTest(bounds=bounds), self.assertRaisesRegex(ValueError, "missing from"):
                    source.check_range("New.Data.span_eq_top", "grh/src/Spans.lean", bounds, statement)


if __name__ == "__main__":
    unittest.main()
