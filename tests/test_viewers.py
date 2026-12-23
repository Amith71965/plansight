"""Regression checks for the generated offline viewer export paths."""
from pathlib import Path
import unittest


class ViewerTests(unittest.TestCase):
    def setUp(self):
        self.pages = [(Path(__file__).resolve().parents[1] / f"docs/interactive/{name}.html").read_text(encoding="utf-8")
                      for name in ("system", "training", "pilot")]

    def test_print_resets_camera_and_overrides_preset(self):
        for page in self.pages:
            styles = page.split("@media print {", 1)[1].split("/* ======", 1)[0]
            self.assertTrue("html[data-preset][data-theme]" in styles)
            self.assertTrue("clip-path: none !important" in styles)
            self.assertTrue("transform: none !important" in styles)

    def test_webm_animates_child_shapes(self):
        for page in self.pages:
            self.assertFalse('[data-node-id][data-animate="node"]' in page)
            self.assertTrue("var wrapper = element.closest('[data-node-id]')" in page)

    def test_lens_keeps_focus_after_rebuilding_buttons(self):
        for page in self.pages:
            click = page.split("kindsRoot.addEventListener('click'", 1)[1].split("});", 1)[0]
            self.assertTrue(".focus()" in click)

    def test_webm_maps_moved_nodes_to_root_coordinates(self):
        for page in self.pages:
            nodes = page.split("var nodeSelector =", 1)[1].split("var painted", 1)[0]
            self.assertTrue("pointInRoot(element, new DOMPoint(" in nodes)
