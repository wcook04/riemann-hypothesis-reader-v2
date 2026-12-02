import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def read(name):
    return json.loads((ROOT / "data" / (name + ".json")).read_text())


class TopicIndex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = read("topics")
        cls.by = cls.data["by"]

    def test_authored_topics_and_palette(self):
        outline = read("record/outline")["topics"]
        self.assertEqual({t["id"]: (t["name"], t["steps"]) for t in self.data["topics"]},
                         {k: (v["title"], v["steps"]) for k, v in outline.items()})
        palette = (ROOT / self.data["palette_source"]).read_bytes()
        self.assertEqual(hashlib.sha256(palette).hexdigest(),
                         "922bd7bfe749aa7d6f5f6772540784314fba86103095943dfcc5bced435e0254")
        self.assertEqual(len(self.data["colour_checks"]), 6)
        for check in self.data["colour_checks"]:
            self.assertGreaterEqual(check["contrast"], 3)
            self.assertGreaterEqual(check["family"], 15 if check["vision"] == "normal" else 3.5)
        for group in self.by.values():
            for assignment in group.values():
                self.assertLessEqual(set(assignment), set(outline))
                self.assertEqual(len(assignment), len(set(assignment)))

    def test_manuscript_and_original_anchors(self):
        self.assertEqual(set(self.by["section"]), {s["section"] for s in read("sections")})
        self.assertEqual(set(self.by["expansion"]), {e["id"] for e in read("expansions")})
        rows = read("rows")
        expected = {row["id"] for group in ("notes", "ties", "literature_ties") for row in rows[group]}
        self.assertEqual(set(self.by["record"]), expected)
        self.assertTrue(all(self.by["record"].values()))
        self.assertTrue(all(self.by["expansion"].values()))
        self.assertEqual(self.by["section"]["sec-list"], [])
        self.assertEqual(self.by["record"]["01-t001"], ["dirichlet"])
        self.assertEqual(self.by["record"]["01-t004"], ["analytic-reduction"])
        self.assertEqual(self.by["expansion"]["intro-certificates"], ["analytic-reduction", "examples"])
        self.assertEqual(set(self.by["anchor"]), set(read("original/anchors")["pdf_marks"]["marks"]))
        self.assertTrue(all(self.by["anchor"].values()))
        declarations = read("record/outline")["declarations"]
        for tie in read("record/phrase-ties")["ties"]:
            topic = self.by["anchor"][tie["anchor_id"]]
            self.assertEqual(self.by["phrase"][tie["id"]], topic)
            name = tie["lean"]["name"]
            if name not in self.by["lean"]:
                name = declarations[tie["lean"]["key"]][1]
            self.assertLessEqual(set(topic), set(self.by["lean"][name]))
        self.assertEqual(set(self.by["lean"]), set(read("declarations")))
        for row in read("record/result-comparisons")["results"]:
            self.assertEqual(self.by["comparison"][row["result_id"]], self.by["anchor"][row["anchor_id"]])

    def test_all_three_graphs(self):
        for group, path in (("argument", "argument-graph"), ("proof", "proof-map"), ("evidence", "evidence-graph")):
            graph = read("record/" + path)
            ids = {node["id"] for node in graph.get("nodes", [])}
            ids.update(edge[end] for edge in graph["edges"] for end in ("from", "to"))
            self.assertEqual(set(self.by[group]), ids)
        self.assertEqual({k for k, v in self.by["argument"].items() if not v}, {"goal:rh"})
        self.assertTrue(all(self.by["proof"].values()))
        self.assertTrue(all(self.by["evidence"].values()))
        self.assertEqual(self.by["evidence"]["anchor:thm:criterion"], self.by["anchor"]["thm:criterion"])
