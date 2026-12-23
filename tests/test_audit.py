import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_manifest import record


class AuditTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.pages = [record("a"), record("b", "test")]
        self.permissions = {"pilot": {"uses": ["train", "evaluate", "demo"],
                                      "assets": {p["sha256"]: p["label_sha256"] for p in self.pages}}}

    def run_audit(self, *args, raw=None):
        manifest = self.folder / "manifest.jsonl"
        manifest.write_text(raw if raw is not None else "\n".join(map(json.dumps, self.pages)))
        grants = self.folder / "rights.json"
        grants.write_text(json.dumps(self.permissions))
        return subprocess.run([sys.executable, "-m", "plansight.audit", str(manifest),
                               str(grants), *args], capture_output=True, text=True)

    def test_repeatable_digest_covers_labels_and_assignment(self):
        first = self.run_audit()
        self.assertEqual(first.returncode, 0, first.stderr)
        result = json.loads(first.stdout)
        self.assertEqual(result["splits"], {"train": 1, "test": 1})
        self.assertEqual(len(result["digest"]), 64)
        self.pages.reverse()
        self.pages[0]["permitted_uses"].reverse()
        self.assertEqual(first.stdout, self.run_audit().stdout)
        for field, changed in [("label_version", "v2"), ("split", "validation")]:
            original = self.pages[0][field]
            self.pages[0][field] = changed
            self.assertNotEqual(result["digest"], json.loads(self.run_audit().stdout)["digest"])
            self.pages[0][field] = original

    def test_rejects_duplicate_json_keys_and_bad_lines(self):
        for raw in ['{"split":"test","split":"train"}', "{", "[]"]:
            run = self.run_audit(raw=raw)
            self.assertNotEqual(run.returncode, 0)
            self.assertNotIn("Traceback", run.stderr)
            self.assertIn("1", run.stderr)

    def test_missing_or_exceeded_permission_and_changed_labels_fail(self):
        for override in [dict(permission_id="unknown"), dict(label_sha256="c"*64),
                         dict(sha256="d"*64), dict(permitted_uses=["train", "weights"])]:
            self.pages[0] = record("a", **override)
            with self.subTest(override=override):
                self.assertIn("permission", self.run_audit().stderr)

    def test_optional_uses_require_both_grant_and_manifest(self):
        self.assertIn("demo", self.run_audit("--use", "demo").stderr)
        for page in self.pages:
            page["permitted_uses"].append("demo")
        self.assertEqual(self.run_audit("--use", "demo").returncode, 0)

    def test_bad_grant_and_leak_fail_without_dumping_private_rows(self):
        self.pages[1]["project_id"] = "a"
        run = self.run_audit()
        self.assertIn("project_id a", run.stderr)
        self.assertNotIn("a.svg", run.stderr)
        self.pages.pop()
        for bad in [None, [], {"pilot": {"uses": "train"}}, {"pilot": 42}]:
            self.permissions = bad
            failure = self.run_audit()
            self.assertNotEqual(failure.returncode, 0)
            self.assertIn("permission", failure.stderr)
            self.assertNotIn("Traceback", failure.stderr)

    def test_frozen_digest_rejects_silent_reassignment(self):
        digest = json.loads(self.run_audit().stdout)["digest"]
        self.assertEqual(self.run_audit("--expect-digest", digest).returncode, 0)
        self.pages[0]["split"] = "validation"
        failure = self.run_audit("--expect-digest", digest)
        self.assertNotEqual(failure.returncode, 0)
        self.assertIn("digest mismatch", failure.stderr)

    def test_duplicate_permission_keys_are_not_silently_overwritten(self):
        from plansight.audit import unique_keys
        with self.assertRaisesRegex(ValueError, "duplicate JSON"):
            json.loads('{"asset":1,"asset":2}', object_pairs_hook=unique_keys)
