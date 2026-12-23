import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]


class MediaTests(unittest.TestCase):
    def test_theme_marks_share_one_silhouette_without_the_old_reticle(self):
        marks = []
        for theme in ("dark", "light"):
            svg = ElementTree.parse(ROOT / f"docs/images/logo-{theme}.svg")
            self.assertIsNone(svg.find(".//{*}circle"))
            paths = svg.findall(".//{*}path")
            self.assertTrue(paths)
            marks.append([p.get("d") for p in paths])
        self.assertEqual(*marks)

    def test_entire_geometry_composition_is_unbranded(self):
        scene = ROOT / "media/geometry"
        for source in [scene / "index.html", *scene.glob("*.js")]:
            if source.name != "gsap.min.js":
                self.assertNotRegex(source.read_text(encoding="utf-8"), r"(?i)plansight|logo-(dark|light)|M2 18V2H18")

    def test_render_preserves_explicit_browser_with_cached_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for folder in ["scripts", "media/geometry", ".cache/tmp", ".venv/bin",
                           ".cache/tools/node_modules/.bin", ".cache/tools/node_modules/gsap/dist"]:
                (root / folder).mkdir(parents=True)
            shutil.copy(ROOT / "scripts/clip.sh", root / "scripts")
            (root / ".cache/tools/node_modules/gsap/dist/gsap.min.js").touch()
            for file, line in [(".cache/tmp/chromium", "exit 1"), (".venv/bin/python", "echo '{}'"),
                               (".cache/tools/node_modules/.bin/hyperframes", 'echo "$HYPERFRAMES_BROWSER_PATH"')]:
                path = root / file
                path.write_text("#!/bin/sh\n" + line + "\n")
                path.chmod(0o755)
            for choice in ["/explicit/chrome", ""]:
                result = subprocess.check_output(
                    ["bash", "scripts/clip.sh"], cwd=root, text=True,
                    env={**os.environ, "HYPERFRAMES_BROWSER_PATH": choice})
                self.assertEqual(result.strip().splitlines()[-1], choice or str(root / ".cache/tmp/chromium"))

    def test_shot_log_connects_each_phase_to_a_reviewed_film(self):
        import csv

        with (ROOT / "media/shots.csv").open(encoding="utf-8") as file:
            shots = {row["phase"]: row for row in csv.DictReader(file)}
        for phase, scene in [("00", "geometry"), ("01", "pilot")]:
            self.assertIn(phase, shots)
            shot = shots[phase]
            self.assertRegex(shot["source_commit"], r"^[0-9a-f]{7,40}$")
            self.assertEqual(shot["status"], "reviewed")
            self.assertTrue(shot["rights"])
            video = (ROOT / "media" / shot["asset"]).resolve()
            self.assertEqual(video, ROOT / "docs/images" / (scene + ".mp4"))
            with video.open("rb") as stream:
                self.assertEqual(stream.read(8)[4:], b"ftyp")
            html = (ROOT / "media" / scene / "index.html").read_text(encoding="utf-8")
            self.assertIn(f'data-duration="{shot["duration_seconds"]}"', html)
            self.assertNotIn("plansight", html.lower())
