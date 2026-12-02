"""Regression checks for edition proposals, source custody and inherited literature ties."""
from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import check as review


class ReviewTests(unittest.TestCase):
    def test_document_can_span_sections_and_must_close(self):
        text = r"\begin{document}\section{First}\begin{theorem}A\end{theorem}\section{Second}\end{document}"
        review.environments(text, "paper", document=True)
        for broken in (text.removesuffix(r"\end{document}"), text.replace(r"\end{theorem}", r"\end{lemma}")):
            with self.assertRaises(ValueError):
                review.environments(broken, "paper", document=True)

    def test_original_only_literature_does_not_need_relocation(self):
        rows = {"notes": [], "ties": [], "literature_ties": [], "dropped": []}
        original = {"id": "one", "anchor_id": "step:1", "quote": None, "tex_lines": None}
        self.assertEqual(review.coverage(rows, rows, [original], {"step:1"}), 1)
        with self.assertRaisesRegex(ValueError, "missing original anchor"):
            review.coverage(rows, rows, [original], set())
        with self.assertRaisesRegex(ValueError, "omitted"):
            review.coverage(rows, rows, [{**original, "quote": "full-edition phrase"}], {"step:1"})

    def test_proposed_text_and_row_keep_checkout_unchanged(self):
        before = review.pins(review.ROOT)
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "review"
            command = [sys.executable, str(Path(review.__file__))]
            subprocess.run([*command, "--prepare", str(folder)], check=True)
            short = folder / review.SHORT
            short.write_text("% Editorial review example\n" + short.read_text())
            rows = folder / "data/rows.json"
            records = json.loads(rows.read_text())
            records["notes"][0]["note"] += " The proof uses this estimate in the next step."
            rows.write_text(json.dumps(records))
            receipt = review.check(folder)
            self.assertNotEqual(receipt["base"], receipt["proposed"])
            self.assertGreater(receipt["checked"]["original_only_literature_ties"], 0)

            records["notes"][0]["quote"] = "deliberately absent source phrase"
            rows.write_text(json.dumps(records))
            fail = subprocess.run([*command, "--proposal", str(folder)], capture_output=True, text=True)
            self.assertNotEqual(fail.returncode, 0)
            self.assertIn(records["notes"][0]["id"], fail.stderr)
            (folder / "base.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "another edition"):
                review.check(folder)
        self.assertEqual(review.pins(review.ROOT), before)


if __name__ == "__main__":
    unittest.main()
