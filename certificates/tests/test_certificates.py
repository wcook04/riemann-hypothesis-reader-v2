"""Check failure boundaries in the published sample, using the actual replay."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from flint import ctx

HERE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('theta_replay', HERE / 'numerical/replay_theta_family.py')
theta = importlib.util.module_from_spec(spec)
spec.loader.exec_module(theta)


class CertificateBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / 'conductor_00001.json'
        self.input = json.loads((HERE / 'numerical/theta_family' / self.path.name).read_text())
        ctx.prec = 256

    def replay(self):
        self.path.write_text(json.dumps(self.input))
        return theta.replay(self.path)

    def test_smallest_conductor(self):
        receipt = self.replay()
        self.assertEqual(receipt['characters'], 1)
        self.assertEqual(receipt['orbit_receipts'][0]['zero_count'], 0)

    def test_invented_winding_is_rejected(self):
        self.input['results'][0]['zero_count'] = 1
        with self.assertRaises(AssertionError):
            self.replay()

    def test_missing_character_is_rejected(self):
        self.input['results'].pop()
        with self.assertRaises(AssertionError):
            self.replay()

    def test_changed_segment_bytes_are_rejected(self):
        self.input['results'][0]['segments_uncompressed_sha256'] = '0' * 64
        with self.assertRaises(AssertionError):
            self.replay()


if __name__ == '__main__':
    unittest.main()
