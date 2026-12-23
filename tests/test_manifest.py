import unittest

from plansight.manifest import validate


def record(name, split="train", **overrides):
    return {
        "project_id": name, "revision_group": name, "duplicate_group": name,
        "sheet_id": name, "page": 1, "width": 1200, "height": 800,
        "source": name + ".svg", "sha256": name[0] * 64, "permission_id": "pilot",
        "permitted_uses": ["train", "evaluate"], "label_version": "v1",
        "label_source": "generator-v1", "label_sha256": "f" * 64,
        "split": split, "scan_type": "synthetic", "legend": True,
        "style_family": name, "synthetic_parent": name, **overrides,
    }


class ManifestTests(unittest.TestCase):
    def test_revisions_with_different_filenames_cannot_leak(self):
        rows = [record("a", project_id="site-17"),
                record("b", "test", project_id="site-17")]
        with self.assertRaisesRegex(ValueError, "project_id.*site-17"):
            validate(rows)
