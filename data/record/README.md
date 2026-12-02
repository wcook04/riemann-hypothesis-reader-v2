# Reading the earlier editions

For a route through the argument in Rubinstein’s outline, start with the 30 stops in [the reading guide](../guide.json). Each stop gives its page in version 1.5.7 of the original outline. The glossary explains 131 terms and their conventions. The [short edition](../../paper/Rubinstein-short.tex) has its own section numbers, phrase anchors and editorial judgments.

| File | Edition and contents |
| --- | --- |
| [outline.json](outline.json) | The outline’s 15 steps, original passages and page locations, displayed results, declared Lean targets and reference links. `tex.lines` and `pdf.page` refer to Rubinstein v1.5.7. |
| [annotations.json](annotations.json) | Commentary, questions and answers, cited evidence and connections at 174 original outline anchors. |
| [adapted-layer.json](adapted-layer.json) | Margin notes and Lean comparisons on the [full editorial edition](../../paper/Rubinstein-full-edition.tex). |
| [literature-ties.json](literature-ties.json) | 184 literature comparisons. 130 quote the full editorial edition. The other 54 attach only to the original outline. |
| [result-comparisons.json](result-comparisons.json) | 180 numbered results and displays, with the words and lines in both editions. An outline anchor can cover more than one numbered result. |
| [argument-graph.json](argument-graph.json) | 154 nodes and 222 directed connections. Of these, 177 express use of a prerequisite, a proof, a bound or a choice. Each edge runs from the premise to its consumer. The `checks` and `illustrates` relations are reading aids. |
| [proof-map.json](proof-map.json) | A broader map of 395 connections across the original outline. Some connect examples or give background. The pairs e019/e138 and e140/e150 describe reciprocal reading directions. All four have `main: false`. |
| [evidence-graph.json](evidence-graph.json) | 887 editorial reports on 857 distinct directed relations. Multiple reports may cite the same relation with different evidence. Read the type and fidelity on the edge. |
| [phrase-ties.json](phrase-ties.json) | 576 mappings between the original outline and Lean. Ten locators give line coordinates, offsets and a hash. To recover that phrase, join the original lines, collapse whitespace to single spaces, then take the zero-based character interval `[start,end)`. |
| [guides.json](guides.json) | The complete glossary, 19 full-edition section aids, 31 short primers and 10 original-outline passages selected for closer reading. |
| [sources.json](sources.json) | Editions, source revisions and content digests for the records and for the 123 Lean modules used by [the declaration catalogue](../declarations.json). |

For the original PDF’s coordinates and Lean source navigation, see [the original anchors](../original/anchors.json) and [declaration navigation](../original/lean-navigation.json). The [witness receipt](../original/witnesses.json) records the successful check of the appendix examples and the outstanding full-outline witness check.

The [historical calculation index](calculation-index.json) maps file citations and primary-source URLs in earlier notes to their sources. Each locator’s `files` field lists the matching files in this repository. For earlier review material, the [archived file inventory](calculations/archive.json) gives the originating archive, member name and SHA-256. These are deposited source materials. Only calculations with an explicit replay report have been rerun here. One early review cites an embedded program called `recompute_divisibility.py`. Its original bytes were unavailable. The index identifies it under `archive_only` and links the later exact cofactor calculation under `related_files`. See [the URL checks](url-checks.json) for pinned Lean source bounds and the availability of cited primary sources on the review date. The [theta valuation checker](calculations/theta_valuation_checks.py) reproduces [104 model coefficient valuations and 7,000 integer identities](calculations/theta_valuation_checks.output.json) with rational arithmetic. Those coefficients belong to the model series specified by the program. The finite CM-theta census is a separate calculation.

## Which edition a hash identifies

See the [full-edition erratum](../../paper/ERRATA.md) for the corrected limiting coefficient and order of limits. The full edition’s TeX digest begins `c44b8ee5`. In the evidence graph and the phrase ties, `adapted_edition_sha256` begins `6265c23f`. Those two records were assembled against the earlier, late round-6 edition. Their outline anchors and phrase locations refer to the original v1.5.7. The historical hash is retained so an earlier full-edition locator cannot be mistaken for a current short-edition location.

The node list and topological order in the argument graph were regenerated from its existing edges. This restores eight original-outline anchors present in twelve of those edges. The seventh stop now identifies the least good prime in the certified box and points to the calculation in [the certificate package](../../certificates/README.md). The source manifest includes both the imported and distributed file digests. An editorial comparison records how a reader judged two statements. Its source location identifies the declaration that was compared.

## Check the records

Run `python3 tools/check_record.py` from the repository root. The check replays the full edition’s quoted spans, verifies the historical graph endpoints, checks the reading guide against its source records and matches 489 Lean statement excerpts to their lines in the bundled source modules. To check all original-outline passages as well, download the exact original and rerun the check.

```sh
python3 provenance/fetch_original.py
python3 tools/check_record.py
```

An existing local copy can be supplied with `--original-tex PATH`. The verifier requires the recorded v1.5.7 hash. To regenerate the reader’s compact glossary and 30-stop route after a change to the record, run `python3 tools/check_record.py --write-guide`.

The proof source is pinned to [lsernau/grh-lean at revision 72fead1](https://github.com/lsernau/grh-lean/tree/72fead102f663d5c7a407964a13dc0cf9d977207/grh). The project’s statement and axiom checks are described in its [verification record](https://math.mit.edu/~drew/shortgrh/).
