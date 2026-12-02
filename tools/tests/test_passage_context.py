"""Exercise joins against real edition data without requiring a bundled website or Pandoc."""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from build_passage_context import KINDS, Sources, build_passage_context, enclosing, scopes
from build_reader import anchor_map, write_json
from check_backend import LABEL, read


class PassageContext(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.site = Path(cls.tmp.name)
        layer = read(ROOT / "data/short-layer.json")
        short = (ROOT / "paper/Rubinstein-short.tex").read_text().splitlines(keepends=True)
        literature = read(ROOT / "data/literature-sources.json")["rows"]
        exps = {e["id"]: e for e in layer["expansions"]}
        index = {"edition": layer["edition"]["sha256"], "sections": [], "expansions": [], "labels": {}}
        parts = [(s["section"], s["tex_lines"]) for s in read(ROOT / "data/sections.json")
                 if s["section"] not in {"appendix", "end"}]
        owners = [(owner, "".join(short[a-1:b]), a, None) for owner, (a,b) in parts]
        owners.extend((e["id"], e["tex"], 1, e["section"]) for e in exps.values())
        cls.docs = {}
        for owner, text, first, parent in owners:
            kind = "expansion" if parent else "section"
            entry = {"id": owner, "file": f"data/{kind}/{owner}.json"}
            if parent:
                entry["section"] = parent
            index[kind+"s"].append(entry)
            for label in LABEL.findall(text):
                index["labels"][label] = {"kind": kind, "id": owner}
            rows = []
            for record_kind in ("notes", "ties", "literature_ties"):
                for row in layer[record_kind]:
                    if (row.get("expansion") or row.get("section")) != owner:
                        continue
                    fields = {}
                    if record_kind == "literature_ties":
                        evidence = literature[row["id"]]
                        fields = {"source_status": evidence["status"], "source_url": evidence["url"]}
                    rows.append({**row, "kind": record_kind, **fields})
            attached = [e for e in exps.values() if e["section"] == owner]
            anchors, _ = anchor_map(owner, text, rows, attached, first)
            cls.docs[owner] = {**entry, "anchors": anchors, "records": {r["id"]: r for r in rows}}
            write_json(cls.site / entry["file"], cls.docs[owner])
        write_json(cls.site / "data/reader.json", index)
        cls.stats = build_passage_context(ROOT, cls.site)
        cls.database = Sources(ROOT)
        cls.contexts = {p.stem: read(p)["anchors"] for p in (cls.site / "data/context").glob("*.json")}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_scope_boundaries(self):
        src = (r"\begin{theorem}\label{thm:t} A \begin{equation}\label{eq:e} B\end{equation}\end{theorem}"
               "\n% hidden \\label{wrong}\n" + r"\begin{proof}C\end{proof} prose \begin{proof}D\end{proof}")
        result = scopes(src)
        def containing(ch):
            return [b.labels for b in enclosing(result, src.index(ch), src.index(ch)+1)]
        self.assertEqual(containing("A"), [["thm:t"]])
        self.assertEqual(containing("B"), [["eq:e"], ["thm:t"]])
        self.assertEqual(containing("C"), [["thm:t"]])
        self.assertEqual(containing("D"), [])

    def test_all_owners_anchors_nodes_and_source_selections(self):
        self.assertEqual(self.contexts.keys(), self.docs.keys())
        self.assertEqual(self.stats["documents"], len(self.docs))
        for owner, doc in self.docs.items():
            self.assertEqual(doc["anchors"].keys(), self.contexts[owner].keys())
            for anchor, items in self.contexts[owner].items():
                self.assertEqual(set(items), set(KINDS))
                ids = set(doc["anchors"][anchor]["sources"])
                for values in items.values():
                    for item in values:
                        self.assertTrue(set(item["records"]) <= ids and item["records"])
                        self.assertIn(item["basis"], ("exact", "surrounding", "section"))
                for item in items["maps"]:
                    self.assertIn(item["id"], self.database.graphs[item["kind"]])
                for item in items["original"]:
                    self.assertEqual(item["page"], self.database.marks[item["id"]]["boxes"][0][0])
                for item in items["notes"]:
                    self.assertIn(item["id"], self.docs[item["owner"]]["records"])
                for item in items["lean"]:
                    self.assertIn(item["name"], self.database.symbols)
                    if item.get("verdict"):
                        self.assertEqual(item["verdict"], doc["records"][item["record"]]["verdict"])

    def test_intro_endpoint_and_shared_source(self):
        ctx = self.contexts["sec-list"]["at-01-t001"]
        direct = next(l for l in ctx["lean"] if l["role"] == "primary")
        self.assertEqual((direct["name"], direct["catalogue_key"], direct["record"], direct["verdict"]),
                         ("LFunction_ne_zero_of_half_lt_re", "Main.dirichlet", "01-t001", "same"))
        secondary = next(l for l in ctx["lean"] if l["name"] == "New.grh")
        self.assertEqual(secondary["catalogue_key"], "Reduction.grh")
        self.assertNotIn("verdict", secondary)
        self.assertIn(("evidence", "lean:Reduction.grh"), [(m["kind"], m["id"]) for m in ctx["maps"]])
        self.assertTrue(all(m["via"] == "evidence-edge" and m["edge"] for m in ctx["original"]))

    def test_criterion_landau_and_sparse_expansions(self):
        criterion = self.contexts["sec-box"]["at-02-t040"]
        self.assertIn(("thm:criterion", "surrounding", "enclosing-proof"),
                      [(m["id"], m["basis"], m["via"]) for m in criterion["original"]])
        mark = next(m for m in criterion["original"] if m["id"] == "thm:criterion")
        span = self.docs["sec-box"]["anchors"]["at-02-t040"]["tex_lines"]
        self.assertTrue(mark["scope_lines"][0] <= span[0] <= span[1] <= mark["scope_lines"][1])
        landau = self.contexts["landau-measurable-proof"]["at-02-n003"]
        self.assertTrue(any(m["id"] == "lem:landau" and m["via"] == "expansion-full-source" for m in landau["original"]))
        current, catalogue, _ = self.database.symbols["IsPolar.landau"]
        self.assertEqual((current, catalogue), ("New.IsPolar.landau", "IsPolar.landau"))
        empty = self.contexts["star-what-is-classical-and-what-is-new"]["at-exp-r7-05-classical-inputs"]
        self.assertFalse(empty["lean"] or empty["maps"] or empty["original"])
        self.assertEqual(empty["expansions"][0]["id"], "exp-r7-05-classical-inputs")
        relocated = self.contexts["exp-r7-05-c-level13"]["at-l123"]
        self.assertTrue(all(m["basis"] == "section" for m in relocated["maps"]))
        self.assertIn("step:14", [m["id"] for m in relocated["original"]])

    def test_edition_specific_appendix_titles_and_grouped_records(self):
        appendix = self.contexts["sec-examples"]
        self.assertIn("appendix:A.3", [m["id"] for m in appendix["at-r7-06-a3"]["original"]])
        self.assertNotIn("appendix:A.5", [m["id"] for m in appendix["at-r7-06-a5"]["original"]])
        group = self.contexts["det-conjugation"]["at-04-n031"]
        joins = {(l["via"], l["record"], tuple(l["records"])) for l in group["lean"]}
        self.assertIn(("selected-tie", "04-t047", ("04-t047",)), joins)
        self.assertIn(("overlapping-tie", "04-t047", ("04-n031",)), joins)


if __name__ == "__main__":
    unittest.main()
