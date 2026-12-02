# Mathematical topics

[topics.json](topics.json) contains the six subjects from Rubinstein’s [annotated outline](record/outline.json). Its stable names, original step assignments and colours are available to the paper, maps, guide, archive and search through a single static request.

| Topic ID | Outline title | Original steps |
| --- | --- | --- |
| `analytic-reduction` | From zeros to an estimate over primes | 1–4 |
| `arithmetic` | Divisibility, size and the period | 5–7 |
| `main-inequality` | The determinant and the main inequality | 8–10 |
| `forms` | The seesaw and Theorems A–C | 11–14 |
| `dirichlet` | Dirichlet L-functions | 15 |
| `examples` | Worked examples | Appendix |

## Finding a topic

Each `by` table maps an existing source ID to an ordered array of topic IDs. A single accent uses the first membership. The full array retains other subjects encountered in an overview or formal declaration. An empty array identifies an entry with no specific subject established by the sources.

| Table | IDs and source of assignment |
| --- | --- |
| `section` | The short edition’s section ID, matched to the outline’s step or appendix. The opening overview and other front or back matter have neutral headings. |
| `expansion` | Each expansion’s parent or source section. For opening-page expansions, the numbered steps it revisits or the section labels it references. |
| `record` | Every annotation, Lean tie and literature note, following its expansion or section. Opening-page records with their own subject have individual mappings to the numbered step. |
| `anchor` | Original outline anchor in TeX reading order or the outline’s explicit passage assignment. Alternate placements use the full-edition section recorded in the result comparison. |
| `phrase` | Each of the 576 [original phrase-to-Lean ties](record/phrase-ties.json), via its own original anchor. |
| `lean` | The full declaration name. Its topics come from the original phrase ties, declaration targets, Lean notes and named links in manuscript records. Multiple topics are ordered by number of source associations, with ties resolved by outline order. |
| `argument`, `proof`, `evidence` | Original graph node IDs. Argument and proof nodes use their original anchor or section. Evidence nodes use the cited anchor, Lean declaration, or a passage directly supported by the source. A mathlib lemma with only a documented use in another mathlib lemma inherits that direct use’s subjects. |
| `comparison` | The edition comparison’s own result ID, through its original anchor. |

All 106 expansions, 1,041 manuscript records, 174 original anchors, 576 original phrase ties and 180 result comparisons have assignments. All 174 proof-map nodes and 465 evidence nodes are covered. The argument graph has 153 classified nodes and one neutral endpoint, `goal:rh`. Of the 489 Lean catalogue entries, 477 have topic-bearing evidence. The remaining declarations are available in search under their original names.

## Colour and passage marks

Each topic has a numeric `tone` and explicit `light` and `dark` OKLCH values. The [palette generator](../web/src/topics/palette.ts) is the previous RH reader’s implementation. It orders families using shared Lean targets and nearby passages, then calculates colours for each theme. The `colour_checks` entries give minimum full-strength contrast against the source reader’s paper backgrounds and minimum family separation for normal vision, deuteranopia and protanopia. Text labels accompany the topic swatches. [Original palette source](https://github.com/wcook04/lean-exposition/blob/9d1af384b394e046e4f9d60d076b8939b81fa929/site/src/reader/palette.ts)

The shared `phrase_style` percentages are taken from the original paper reader. A resting phrase uses a 4% wash and a 42% underline. A formula uses an 8% wash. Hover raises the wash to 21% and the line to 55%. The manuscript renderer pairs a verified source start with its existing evidence button. A partial formula receives a wash over its containing expression. A structural label with no safe start keeps its evidence button. Older fragments can receive an underline when a quoted prose phrase occurs exactly once. Clickable labelled swatches adapt the Frontier Essay Reader’s contents panel. [Original phrase styling](https://github.com/wcook04/lean-exposition/blob/9d1af384b394e046e4f9d60d076b8939b81fa929/site/src/reader/phrases.css) · [Frontier contents panel](https://github.com/wcook04/frontier-essay-reader/blob/11a894a92cbc1fca404c85b70df2d1000335ded9/web/src/read/Contents.tsx)

From the repository root, run `python3 tools/build_topics.py` to regenerate the index, or `python3 tools/build_topics.py --check` to compare against it. The computation uses Python’s standard library and Node 22.12 or newer. Run `python3 -m unittest discover -s tools/tests -p test_topics.py` to verify the source IDs, neutral entries, theme contrast and colour separation.
