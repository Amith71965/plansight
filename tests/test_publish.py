"""Exercise the publication gate without credentials, network or a real push."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
URL = "https://github.com/Amith71965/plansight.git"


class PublishTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "scripts").mkdir()
        shutil.copy(ROOT / "scripts/publish.sh", self.root / "scripts")
        (self.root / "scripts/identity.sh").write_text("exit 0\n")
        self.stub("gh", 'if [ "$1" = api ]; then echo Amith71965; else echo PUBLIC; fi')
        self.stub("make", 'if [ "$MOVE" = true ]; then touch advanced; fi')
        self.stub("git", """
echo "$*" >> commands
case "$1" in
    branch) echo phase/test ;;
    remote)
        echo "$DEST"
        if [ "$3" = "--push" ] && [ "$4" = "--all" ] && [ -n "$EXTRA" ]; then echo "$EXTRA"; fi ;;
    rev-parse) if test -f advanced; then echo new; else echo original; fi ;;
    ls-remote) printf 'original\\trefs/heads/phase/test\\n' ;;
    status|diff|fetch|push|config) ;;
    *) exit 2 ;;
esac
""")

    def stub(self, name, body):
        path = self.root / name
        path.write_text("#!/bin/sh\n" + body + "\n")
        path.chmod(0o755)

    def publish(self, extra="", move=False):
        run = subprocess.run(
            ["bash", "scripts/publish.sh"], cwd=self.root, capture_output=True,
            env={**os.environ, "PATH": f"{self.root}:/usr/bin:/bin", "DEST": URL,
                 "EXTRA": extra, "MOVE": str(move).lower()})
        return run.returncode, (self.root / "commands").read_text().splitlines()

    def test_rejects_extra_destination_before_push(self):
        code, calls = self.publish(extra="https://example.invalid/other")
        self.assertNotEqual(code, 0)
        self.assertFalse(any(c.startswith("push ") for c in calls))

    def test_head_change_during_checks_cannot_publish(self):
        code, calls = self.publish(move=True)
        self.assertNotEqual(code, 0)
        self.assertFalse(any(c.startswith("push ") for c in calls))

    def test_push_and_readback_use_checked_sha_and_destination(self):
        code, calls = self.publish()
        self.assertEqual(code, 0)
        self.assertIn(f"push {URL} original:refs/heads/phase/test", calls)
        self.assertIn(f"ls-remote {URL} refs/heads/phase/test", calls)
