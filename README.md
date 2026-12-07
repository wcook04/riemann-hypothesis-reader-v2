# RH v2 · Reading Rubinstein’s outline

[Open the reader](https://wcook04.github.io/riemann-hypothesis-reader-v2/) · [Explore the maps](https://wcook04.github.io/riemann-hypothesis-reader-v2/#map) · [Read the short paper (PDF)](paper/Rubinstein-short.pdf) · [Check the mathematical evidence](docs/mathematical-status.md)

Michael O. Rubinstein’s outline traces a shortened Lean proof of the Riemann hypothesis and its extension to Dirichlet L-functions. RH v2 is an independent reading edition by Will Cook, with AI-assisted editing and source checks. It follows the argument from a one-sided bound on a prime sum to a nonvanishing statement for every Dirichlet character. The formal statement includes the exception at the pole of a principal character. [Rubinstein’s publication](https://hexagonmath.org/2611.01258v2) · [Formal statement](lean/src/Statements.lean)

The short paper is 18 pages. Its 109 expansions open beside their source passage on desktop and within the paper on narrow screens. With room for three columns, an open expansion gets its own full-height column beside the paper, with annotation, Lean and graph in a separate companion. The expansions are also available together in the supplement. Select a marked phrase to read its explanation or see how much a Lean declaration or a cited paper establishes. Open an expansion to follow a calculation that was shortened in print. For instance, in the one-sided criterion the order of choices matters. The paper fixes a box, chooses a prime that works for every twist, and only then uses its eventual bound. The Lean comparison explains where the formal proof makes that choice. [Short paper](paper/Rubinstein-short.pdf) · [Expansions](paper/Rubinstein-expansions.pdf) · [Full editorial edition](paper/Rubinstein-full-edition.pdf)

Scroll from the introduction through all 21 sections in one manuscript. Select an underlined phrase to hold its place. The focused words receive a topic-coloured highlight. Context follows the passage you are reading and shows its linked expansions. An open expansion stays readable while you browse the paper, and opening it leaves the manuscript width in place. Open another detail to replace it. The right pane explains the passage and shows its closest Lean declaration with the cited lines highlighted. Other linked declarations appear as source links, with their explanations in the source viewer. The graph connects the passage to the surrounding argument. The paper and right pane scroll independently. On a phone, selecting a passage opens its notes in the reading flow. [Try the passage on analytic continuation](https://wcook04.github.io/riemann-hypothesis-reader-v2/#/read/sec-landau?anchor=at-02-n002&record=02-n002)

The Context pane places the annotation and Lean source next to the graph and questions when there is room, and stacks them in narrower panes. Open **Extra details** for sources and comparisons, or use **Maps** in the header to explore the full graphs. The primary Lean preview uses the available height, with a scrollable excerpt for long proofs. Graph explanations expand in the reading flow. The arrows step between marks. The **?** tour takes you through scrolling, passage selection, an annotated source line, a graph connection and an answered question, then returns you to your place. There are 427 answered questions across the original outline and short edition. [Browse questions](https://wcook04.github.io/riemann-hypothesis-reader-v2/#questions)

The mathematical readers’ topic-coloured margin marks follow the linked lines as the text wraps. A reference to a numbered equation or theorem opens the typeset target under the paragraph when it can be identified. Close it to keep reading, or follow it to the source. Long equations fit the available column and can also be opened as written, with their original TeX.

## What can be checked

- The readable Lean project in [lean/](lean/) reproduces the upstream source tree at revision `72fead10`. The five exported statements, upstream kernel and axiom checks, and their reported outcomes are linked in the [mathematical status](docs/mathematical-status.md).
- The [certificates](certificates/README.md) include the input tables and programs for the explicit prime 9239, the finite remainder bound, and the worked examples. They can be replayed independently of the web interface.
- The [full record](https://wcook04.github.io/riemann-hypothesis-reader-v2/#archive) lets you search the 174 original notes and their 390 questions, 180 theorem comparisons, and the dependencies between steps. The [backend lineage](docs/backend-lineage.md) maps the earlier outline, annotation sets, theorem comparisons, argument and evidence graphs, reading guides, and computations to their files and source editions. The [editorial decisions](data/review/round-8.json) record how the current short edition used its reviews.

The [reading guide](https://wcook04.github.io/riemann-hypothesis-reader-v2/#/read/sec-landau?panel=guide) includes 31 primers keyed to individual results. Its 131 glossary entries retain where a term is introduced, where it is used and which Lean declaration gives its formal meaning.

The [topic index](data/topics.json) stores the reader’s mathematical subjects, their light and dark colours, and their assignments to paper passages and graph nodes. The paper, maps, and search results read their colour and topic name from that index.

## The maps

The proof overview follows the paper and highlights the current section’s step or the nearest connected step. It also appears at passages without a local graph. Select any overview card to jump to its passage. **Contents and topics** opens by default in a separate rail on wide screens. The **Whole map** link opens the graph workspace. Use the argument graph to trace which estimates and choices lead to the endpoint. The proof map follows connections between passages in the original outline, including examples and background. The evidence graph follows a passage to a formal declaration or a source in the literature. Each edge retains its recorded direction, relation and explanation. [Explore the maps](https://wcook04.github.io/riemann-hypothesis-reader-v2/#map) · [Graph data and edition dates](data/record/README.md)

Search the reader by paper phrase, theorem, question or Lean name to jump to a passage or map node. Each result identifies its edition. The same graphs are queryable offline with the Python standard library:

```sh
python3 tools/graph.py argument --node thm:criterion
python3 tools/graph.py proof --node lem:landau
python3 tools/graph.py evidence --node lean:CM.kroneckerSum
```

## Build and read locally

Install Python 3.11 or later, Node.js 22.13 or later with npm, and Pandoc 3.x on your path. The website builds from the TeX, checked reference numbers, JSON records and published PDFs in this repository.

```sh
git clone https://github.com/wcook04/riemann-hypothesis-reader-v2.git
cd riemann-hypothesis-reader-v2
npm --prefix web ci
python3 tools/site.py
python3 -m http.server 8770 --bind 127.0.0.1 --directory build/site
```

Open [the reader on your computer](http://127.0.0.1:8770/). To consume the data directly, start with `/data/reader.json`. Its `sections` and `expansions` entries give each document’s URL. Its `rowLocations` index takes a stable annotation ID back to its document. Each document contains its rendered mathematics, anchor groups and evidence records. The index also carries the small opening graph and its paper destinations. The full maps and question catalogue load separately. Its companion at `/data/context/<document-id>.json` identifies the annotation, Lean source, maps, original outline and expansions connected to each selection. Every connection records whether it belongs to the exact phrase, the enclosing result or the wider section.

## Verify the release

```sh
python3 tools/check_layout.py
python3 tools/check_proof_source.py
python3 tools/build_topics.py --check
python3 tools/check_record.py
python3 tools/check_original.py
python3 tools/check_backend.py
python3 -m unittest discover -s tools/tests
python3 -m unittest discover -s tools/review
npm --prefix web test
```

With the local site running, install the Chromium browser once, then exercise the paper, equations, maps, questions and source views at their desktop and phone sizes.

```sh
(cd web && npx playwright install chromium)
npm --prefix web run test:browser:all -- http://127.0.0.1:8770/
```

To propose changes to the paper, its expansions or its phrase annotations, follow the [reviewer guide](tools/review/README.md). It prepares an editable copy and checks the result against the release. To typeset the edited short paper and supplement, run `python3 paper/build.py` with Tectonic installed.

The source-tree check compares the vendored Lean project to the upstream Git tree. To compile the formal proof, use the toolchain, Mathlib revision and Lake commands in the [Lean project guide](lean/README.md). To rerun the interval calculations, use the [certificate environment and replay commands](certificates/README.md).

## Repository map

| Directory | Contents |
| --- | --- |
| [paper](paper/) | Editorial TeX and PDFs, the licensed author edition, and calculation companions |
| [data](data/) | Sections, expansions, annotation anchors, Lean declarations and printed cross-references |
| [data/record](data/record/) | The original outline and full-edition annotation records, routes, comparisons and graphs |
| [data/review](data/review/) | Editorial decisions and checks of printed sources |
| [lean](lean/) | The complete upstream readable Lean project |
| [certificates](certificates/) | Numerical witnesses, verification programs and exact examples |
| [tools](tools/) | Data generation, backend checks and the static-site build |
| [web](web/) | Reading interface, local fonts and browser navigation |
| [provenance](provenance/) | Edition digests, source licences, and a verified fetch of the 49-page author edition |
| [docs](docs/) | Mathematical status and the correspondence between the earlier and current backend |

The editorial editions adapt Rubinstein’s CC BY 4.0 publication. The original 49-page version used for the outline annotations opens at its author’s pinned revision. Software is distributed under Apache 2.0 with the included third-party terms. [Attribution and licences](THIRD_PARTY.md) · [Source versions](provenance/sources.json)
