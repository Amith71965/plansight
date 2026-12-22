import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "identity.sh"


class IdentityTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Amith71965")
        self.git("config", "user.email", "42263825+Amith71965@users.noreply.github.com")
        self.git("config", "commit.gpgsign", "false")
        self.git("commit", "--allow-empty", "-qm", "Start fixture")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def check(self, *args):
        return subprocess.run(["bash", str(SCRIPT), *args], cwd=self.root, capture_output=True).returncode

    def test_owner_only_passes(self):
        self.assertEqual(self.check(), 0)

    def test_wrong_email_fails(self):
        self.git("config", "user.email", "unverified@example.invalid")
        self.assertNotEqual(self.check(), 0)

    def test_trailer_in_older_commit_fails(self):
        self.git("commit", "--allow-empty", "-qm", "Bad trailer\n\nCo-authored-by: Test <test@example.invalid>")
        self.git("commit", "--allow-empty", "-qm", "Latest")
        self.assertNotEqual(self.check(), 0)

    def test_foreign_author_fails(self):
        self.git("commit", "--allow-empty", "-qm", "Other", "--author", "Test <test@example.invalid>")
        self.assertNotEqual(self.check(), 0)

    def test_history_only_checks_the_requested_revision_without_runner_identity(self):
        self.git("config", "user.email", "runner@example.invalid")
        self.git("commit", "--allow-empty", "-qm", "Synthetic merge")
        self.assertEqual(self.check("--history", "HEAD~1"), 0)
        self.assertNotEqual(self.check("--history", "HEAD"), 0)
        self.assertNotEqual(self.check("--history", "missing"), 0)
