# The editions

The [short paper](Rubinstein-short.pdf) follows the argument from the zero criterion to the nonvanishing statement for every Dirichlet character. The [supplement](Rubinstein-expansions.pdf) collects its 106 phrase-linked expansions. The [full reading edition](Rubinstein-full-edition.pdf) preserves the longer derivations and the earlier wording. Read its [correction concerning the limiting coefficient](ERRATA.md).

Michael O. Rubinstein’s [licensed original outline, v1.5.6](rh-outline-v1.5.6.pdf), runs to 48 pages. The editors compared the later 49-page v1.5.7 with the reading editions. The [source and licence record](../provenance/sources.json) identifies both versions and gives their file hashes.

## Rebuild the paper

Edit the [short TeX](Rubinstein-short.tex), the [expansions](../data/expansions.json) or the [reader rows](../data/rows.json). Each row names one section or expansion and quotes a phrase that occurs exactly once there. Readers use the same IDs in their saved links.

From the repository root, with Python 3.10 or later, Tectonic 0.15.0 and Poppler’s pdftotext on the path, run

    python3 paper/build.py --build-dir build/paper

The command compiles the short paper, reads its labels and numbers, generates the supplement, compiles it, then refreshes the short-edition digest, source spans and printed page numbers. It replays the frozen full source in the build directory to recover exact page locations, updates the reference map, and retains the distributed full-edition PDF. The edition date fixes the generated PDF timestamps and identifiers for reproducible builds with the same TeX bundle and fonts. The PDF build checks for unresolved citations, missing cross-references and overfull boxes.

To check phrase placements before typesetting, run `python3 paper/refresh.py`. The optional `--root DIR` runs this check on an edited copy of the release. Once the short paper’s TeX changes, its revised page numbers come from the next compilation.

The [review record](../data/review/round-8.json) identifies the changes to the previous short edition, including where overlapping proposals were combined. The extra print space covers the general-modulus hypothesis at the Dirichlet endpoint, the local gain and common-twist estimate, and the preimage argument that turns a second-moment bound into the rank gain in Theorem B.
