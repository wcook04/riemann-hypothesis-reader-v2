# Propose a change to the reading edition

From the repository root, create a review folder and edit its copies of the short TeX, expansions and annotation rows. The folder also contains the three SHA-256 digests that identify the edition you started from.

```sh
python3 tools/review/check.py --prepare build/my-review
# Edit the files in build/my-review/paper and build/my-review/data.
python3 tools/review/check.py --proposal build/my-review
```

A change to a marked passage may require a new `quote` on a row or a new `anchor_quote` on an expansion. Each phrase must occur once in its owning section or expansion. Keep the existing row ID when moving a note. To remove a row, record its ID, layer and reason in `data/rows.json` under `dropped`. The layer names there are `adapted_notes`, `adapted_ties` and `literature_ties`. A literature tie whose only anchor belongs to Rubinstein’s original outline stays at that anchor.

The command stages the three proposed files in a temporary directory. It refreshes section and line coordinates there, checks TeX environment balance across the paper, resolves labels and citations, and checks Lean links against the bundled source. Its JSON receipt identifies the original and proposed files. Running the checker without arguments checks the current edition. The checkout stays intact in both cases.

Submit the edited files with the receipt and describe the mathematical or editorial reason for the change. For an accepted revision, transfer those three source files into the checkout, refresh the anchors with `python3 paper/refresh.py`, then rebuild the paper and its reference numbers before running the backend and website checks. The main README lists the release commands. [Build and verify the reader](../../README.md)

Run the checker regression tests with `python3 -m unittest discover -s tools/review -p 'test_*.py'`.
