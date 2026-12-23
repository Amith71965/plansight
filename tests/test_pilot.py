from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree

from plansight.audit import audit, read_manifest
from plansight.pilot import build, verify


class PilotTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "pilot"
        build(self.root)
        self.rows = read_manifest(self.root / "manifest.jsonl")
        self.grants = json.loads((self.root / "rights.json").read_bytes())

    def test_one_clean_and_one_noisy_page_per_project(self):
        report = audit(self.rows, self.grants, "screenshot")
        self.assertEqual(report["projects"], 12)
        self.assertEqual(report["splits"], {"train": 14, "validation": 4, "test": 6})
        self.assertEqual(report["scan_types"], {"synthetic": 12, "simulated": 12})
        for project in {r["project_id"] for r in self.rows}:
            pair = [r for r in self.rows if r["project_id"] == project]
            self.assertEqual({p["scan_type"] for p in pair}, {"synthetic", "simulated"})
            self.assertEqual(len({p["label_sha256"] for p in pair}), 1)
            self.assertEqual(len({p["synthetic_parent"] for p in pair}), 1)
            self.assertEqual(len({p["split"] for p in pair}), 1)
        with self.assertRaisesRegex(ValueError, "weights"):
            audit(self.rows, self.grants, "weights")

    def test_validation_styles_and_novel_test_glyphs_are_held_out(self):
        styles = {s: {r["style_family"] for r in self.rows if r["split"] == s}
                  for s in ["train", "validation", "test"]}
        self.assertTrue(styles["validation"].isdisjoint(styles["train"]))
        self.assertTrue(styles["test"] - styles["train"] - styles["validation"])
        self.assertTrue(styles["test"] & styles["train"])

    def test_annotations_match_drawn_symbols_and_exclude_reference_regions(self):
        counts = Counter()
        negatives = 0
        for row in self.rows:
            svg = (self.root / row["source"]).read_bytes()
            labels = (self.root / (row["sheet_id"] + ".json")).read_bytes()
            self.assertEqual(sha256(svg).hexdigest(), row["sha256"])
            self.assertEqual(sha256(labels).hexdigest(), row["label_sha256"])
            data = json.loads(labels)
            page = ElementTree.fromstring(svg)
            marks = page.findall(".//*[@data-fixture]")
            self.assertEqual(len(marks), len(data["instances"]))
            self.assertEqual(len(page.findall(".//*[@data-reference]")), 3)
            self.assertEqual({a["kind"] for a in data["exclude"]}, {"legend", "title_block"})
            negatives += not marks
            for mark, instance in zip(marks, data["instances"]):
                x, y, r, b = instance["box"]
                self.assertEqual(mark.get("data-fixture"), instance["class"])
                self.assertEqual(mark.get("transform"), f"translate({(x+r)//2} {(y+b)//2})")
                self.assertTrue(0 <= x < r <= row["width"] and 0 <= y < b <= row["height"])
                for area in data["exclude"]:
                    u, v, w, h = area["box"]
                    self.assertTrue(r <= u or w <= x or b <= v or h <= y)
                counts[instance["class"]] += 1
        self.assertEqual(set(counts), {"light", "receptacle", "switch"})
        self.assertGreater(negatives, 0)

    def test_rebuild_is_identical_without_overwriting_an_existing_snapshot(self):
        other = self.root.parent / "other"
        build(other)
        self.assertEqual(verify(self.root), verify(other))
        self.assertEqual({p.name: p.read_bytes() for p in self.root.iterdir()},
                         {p.name: p.read_bytes() for p in other.iterdir()})
        with self.assertRaises(FileExistsError):
            build(other)

    def test_replaced_assets_fail_verification(self):
        row = self.rows[0]
        for filename in [row["source"], row["sheet_id"] + ".json"]:
            path = self.root / filename
            original = path.read_bytes()
            path.write_bytes(original + b" ")
            with self.assertRaisesRegex(ValueError, "checksum"):
                verify(self.root)
            path.write_bytes(original)

    def test_contact_sheet_contains_only_training_samples(self):
        contact = ElementTree.parse(self.root / "contact.svg")
        shown = {item.get("data-sheet") for item in contact.findall(".//*[@data-sheet]")}
        self.assertGreaterEqual(len(shown), 2)
        self.assertTrue(shown <= {r["sheet_id"] for r in self.rows if r["split"] == "train"})

    def test_public_snapshot_matches_fresh_build(self):
        from plansight.pilot import FROZEN

        for name in ("manifest.jsonl", "summary.json", "rights.json", "contact.svg"):
            self.assertEqual((self.root / name).read_bytes(), (FROZEN / name).read_bytes(), name)

    def test_in_process_audit_and_pilot_report_same_digest(self):
        import contextlib
        import io
        import sys
        from unittest.mock import patch
        from plansight import audit as audit_cli, pilot

        def capture(main, *args):
            stream = io.StringIO()
            with patch.object(sys, "argv", ["pilot", *args]), contextlib.redirect_stdout(stream):
                main()
            return json.loads(stream.getvalue())

        summary = capture(pilot.main)
        report = capture(audit_cli.main, str(self.root / "manifest.jsonl"),
                         str(self.root / "rights.json"), "--expect-digest", summary["digest"])
        self.assertEqual(report["digest"], summary["digest"])
