# From Rubinstein’s outline to the short edition

The **original outline**, the **full editorial edition**, and the **short
editorial edition** have different coordinates. A note attached to a line on
page 7 of Rubinstein’s manuscript can have a different location, wording and
mathematical scope in the short paper. The original records and the editorial
records each retain their own source identity. The
[source manifest](../provenance/sources.json) identifies the author’s
versions and the corresponding terms of use.

## From a passage to its evidence

| To follow | Start here | What the records supply |
| --- | --- | --- |
| A phrase in the short paper | [Paper](../paper/Rubinstein-short.pdf), [section boundaries](../data/sections.json) and [short layer](../data/short-layer.json) | The source hash, exact anchor, placement and stable IDs of the note, Lean tie, literature tie or expansion at that phrase. The coverage entries account for labels carried over from the full edition. |
| A detail omitted from the short paper | [Expansion records](../data/expansions.json) and [print supplement](../paper/Rubinstein-expansions.pdf) | The title and text of each expansion, its anchor in the short paper and, when identified, its source passage in the full edition. An expansion can contain notes and ties of its own. |
| What a formal statement or citation supports | [Short-edition rows](../data/rows.json), [declaration registry](../data/declarations.json) and [Lean project](../lean/) | For a Lean tie, the declaration, source lines, comparison verdict and explanation. A literature tie identifies a source, location and relation. The review records include individually checked primary pages. |
| A result in the full editorial edition | [Full paper](../paper/Rubinstein-full-edition.pdf), [full-edition notes and Lean ties](../data/record/adapted-layer.json), [literature ties](../data/record/literature-ties.json) and [result comparisons](../data/record/result-comparisons.json) | 392 full-edition notes, 492 full-edition Lean ties, 184 literature ties and 180 result comparisons. These counts belong to the full/original comparison layers. |
| A passage in the author’s 49-page outline | [Original records](../data/record/outline.json), [annotations](../data/record/annotations.json) and [original coordinates](../data/original/anchors.json) | 15 outline steps, five worked-example headings, 100 labelled statements and displays, 53 selected passages and 174 PDF marks. The 174 notes contain 390 answered questions and 432 explanatory links between anchors. The coordinates include the page and named destination of each of the 41 bibliography entries. |
| Read notes at the corresponding Lean lines | [Annotated Lean viewer](https://wcook04.github.io/riemann-hypothesis-reader-v2/#/read/sec-list?lean=riemannHypothesis&leanLine=5) and [data builder](../tools/build_lean_view.py) | The 23 original notes and four new Landau proof notes have exact source-line spans. The viewer places those notes above the lines, then offers the linked short-edition and original-outline phrases. Its 123 lazily loaded modules cover 489 declarations from the short-edition registry and three additional declarations from the original outline. |
| From Lean back to the outline | [Original source navigation](../data/original/lean-navigation.json) and [witnesses](../data/original/witnesses.json) | Reverse paper links for 392 declarations across 116 modules. The 53 original source-reference edges include each identifier’s UTF-8 byte range and line. Seven guided trails refer to these edges. The independent replay receipt has its own source and scope. |
| Why one step needs another | [Argument graph](../data/record/argument-graph.json), [proof map](../data/record/proof-map.json) and [evidence graph](../data/record/evidence-graph.json) | The argument graph gives a 30-stop route with named prerequisites. The proof map has 174 nodes and 395 edges. The evidence graph records 531 formalization and 356 support edges. The [record manifest](../data/record/sources.json) identifies the manuscript revision used by each graph. |
| How an original phrase was tied to a declaration | [Historical phrase ties](../data/record/phrase-ties.json) | 576 original phrase ties, including the earlier full-edition coordinates. The short-edition placements are indexed separately. |
| A definition or prerequisite | [Guides](../data/record/guides.json) | 131 glossary entries, 19 section aids, 31 primer entries and 10 selected examples. |
| An explicit or finite numerical result | [Box and remainder certificates](../certificates/README.md) and [full-paper calculations](../paper/calculations/README.md) | The files for the prime 9239 and the finite remainder include the independent implementations. The full paper’s supplement includes the density program, derivative and valuation calculations, local Gram examples, cofactor search receipts and the family comparisons. |
| An editorial decision | [Round-eight disposition](../data/review/round-8.json) and [source boundaries](../docs/mathematical-status.md) | The review inventory identifies 15 supplied archives, 14 distinct returns, the repeated 06, the absent 07 and the decisions applied to the short text. |

## Reading the records together

The [passage context builder](../tools/build_passage_context.py) produces one JSON file for each section and expansion. A record's `basis` distinguishes an explicit passage connection (`exact`), a result that contains it (`surrounding`) and the wider reading route (`section`). Its `via` identifies the evidence for that connection. An empty list means the available records supplied no supported link. Mathematical comparison verdicts stay with the cited source. [Landau context data](https://wcook04.github.io/riemann-hypothesis-reader-v2/data/context/sec-landau.json)

The short citation and the declaration can cover different numbers of lines. The registry identifies all 61 namespace-relative names explicitly. The source viewer preserves the cited span, connects equivalent names to their annotations and proof trails, and shows the complete declaration immediately, with the selected citation highlighted. The original source navigation provides the established declaration ranges. The remaining 39 come from the shared Lean Exposition indexer and are checked against the exact bundled files. [Additional declaration ranges](../data/lean-declaration-ranges.json) · [Pinned indexer](https://github.com/wcook04/lean-exposition/blob/9d1af384b394e046e4f9d60d076b8939b81fa929/src/lean_exposition/lean_index.py)

In the short edition, select a marked phrase or use the passage arrows. A Lean comparison opens the pinned source at its recorded lines. Every indexed declaration has an authored summary in the source viewer. Context shows one explanation before the inline excerpt. The original and new proof notes appear at their respective ranges. Links on a referenced identifier follow the original source spans. Seven guided trails trace specific calls through these files, including the path from the exported Riemann hypothesis to the main inequality. A link back to a passage names the edition it belongs to.

The question browser brings together 390 questions from the original notes and 37 from the short margin. Each question retains its answer and a return link to its source. At Landau’s lemma, “How an upper bound removes zeros” opens the background written for that result. The glossary records where each term first occurs and where it is used. [Questions](https://wcook04.github.io/riemann-hypothesis-reader-v2/#questions) · [Landau primer](https://wcook04.github.io/riemann-hypothesis-reader-v2/#/read/sec-landau?panel=guide&term=primer%3Aanalytic-landau)

## Witnesses and independent replay

The nine appendix witnesses in [OutlineExamples.lean](../data/original/OutlineExamples.lean)
have per-declaration local compile outcomes and axiom lists. The source hash
matches the file which was checked. The main comparison file,
[OutlineChecks.lean](../data/original/OutlineChecks.lean), contains additional
typed statements. Its retained local receipt records `not_run`. Both are
editorial companions to the upstream Lean project.

The release carries all 803 readable proof modules under [lean/src](../lean/src/).
Andrew Sutherland’s independent replay log covers the entire upstream proof.
The original reader indexes the log by line for its 116 selected modules. Its
independent replay status concerns each Lean module. A handwritten passage’s
equivalence to a declaration is a separate comparison with its own verdict.
[Upstream independent verification](https://math.mit.edu/~drew/shortgrh/)

## Check these records

Run `python3 tools/check_original.py` from the repository root to verify the
original paper identifiers, page and source ranges, reverse references,
Lean identifier bytes and witness hashes. Run `python3 tools/check_record.py`
for the original and full-edition layers and `python3 tools/check_backend.py`
for the short edition. The [appendix calculations](../paper/calculations/README.md)
and the [interval certificates](../certificates/README.md) document their
separate executable checks.

The source history grew through the original anchored reviews, the adapted
edition, the two graphs and phrase ties, the literature and certificate reviews,
and the shortening pass. The [record manifest](../data/record/sources.json)
identifies the exact preceding reader revision. Private referee correspondence,
staging directories and superseded drafts stay in the editorial archive.
