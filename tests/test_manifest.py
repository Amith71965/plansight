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

    def test_independent_projects_and_same_split_revisions_are_valid(self):
        validate([record("a"), record("b", project_id="a", revision_group="a"),
                  record("c", "validation"), record("d", "test")])

    def test_related_pages_cannot_cross_splits_even_when_projects_differ(self):
        for key in ["revision_group", "duplicate_group", "synthetic_parent"]:
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key + ".*a"):
                validate([record("a"), record("b", "validation", **{key: "a"})])

    def test_duplicate_bytes_and_conflicting_checksums_are_rejected(self):
        for row in (record("b", sha256="a"*64), record("b", source="a.svg"),
                    record("b", sheet_id="a"), record("a")):
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, "duplicate|conflict"):
                validate([record("a"), row])

    def test_required_provenance_and_typed_geometry(self):
        for key, bad in {
            "project_id": " ", "page": True, "width": -1, "height": 1.1, "split": "val",
            "legend": 1, "sha256": "x"*64, "label_sha256": None, "scan_type": "fake",
            "synthetic_parent": None, "label_version": "", "permission_id": "",
            "label_source": [], "source": " site", "style_family": "",
        }.items():
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key):
                validate([record("a", **{key: bad})])
        for key in record("a"):
            row = record("a")
            del row[key]
            with self.subTest(missing=key), self.assertRaisesRegex(ValueError, key):
                validate([row])

    def test_real_drawings_need_no_synthetic_parent(self):
        validate([record("a", scan_type="scan", synthetic_parent=None),
                  record("b", "test", scan_type="digital", synthetic_parent=None)])

    def test_split_permissions_are_mandatory_and_explicit(self):
        for split, uses in [("train", ["evaluate"]), ("validation", ["train"]),
                            ("test", ["train"]), ("train", []), ("train", ["train", "all"]),
                            ("train", "train"), ("train", ["train", "train"])]:
            with self.subTest(uses=uses), self.assertRaisesRegex(ValueError, "permitted_uses"):
                validate([record("a", split, permitted_uses=uses)])

    def test_rejects_empty_input(self):
        with self.assertRaisesRegex(ValueError, "empty"):
            validate([])
