import tempfile
import unittest
from pathlib import Path

from plansight.pilot import build, verify
from scripts.capture_pilot import evidence


class CaptureTests(unittest.TestCase):
    def test_clip_uses_a_real_training_pair_and_rejected_assignment(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "pilot"
            build(root)
            report = verify(root)
            proof = evidence(root, report["digest"])
            self.assertIn("project_id syn-101 crosses splits train and test", proof["failure"])
            self.assertEqual(proof["splits"], report["splits"])
            self.assertEqual(proof["clean"], (root / "syn-101-clean.svg").read_text(encoding="utf-8"))
            self.assertTrue(proof["boxes"])
            self.assertEqual(proof["split"], "train")
            with self.assertRaisesRegex(ValueError, "digest"):
                evidence(root, "wrong")
            (root / "syn-101-clean.svg").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "checksum"):
                evidence(root, report["digest"])
