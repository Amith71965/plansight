import json
import subprocess
import sys
import unittest


class DemoTests(unittest.TestCase):
    def test_cli_reports_source_coordinates(self):
        run = subprocess.run([sys.executable, "-m", "plansight"], text=True,
                             capture_output=True, check=True)
        result = json.loads(run.stdout)
        self.assertEqual(result["sheet_px"], [2500, 1600])
        self.assertEqual(result["tile_count"], 6)
        self.assertEqual(result["windows"][-1], [1476, 576, 2500, 1600])
        self.assertEqual(result["stage"], "geometry")
