import unittest

from plansight.tiles import tiles


class TileTests(unittest.TestCase):
    def test_small_sheet_stays_inside_source(self):
        self.assertEqual(tiles(81, 39, 128, 16), [(0, 0, 81, 39)])

    def test_exact_fit_has_no_duplicate_last_tile(self):
        self.assertEqual(tiles(7, 4, 4, 1), [(0, 0, 4, 4), (3, 0, 7, 4)])

    def test_final_window_flushes_to_edge(self):
        self.assertEqual(tiles(9, 4, 4, 1)[-1], (5, 0, 9, 4))

    def test_row_major_order(self):
        self.assertEqual(tiles(4, 4, 2, 0), [
            (0, 0, 2, 2), (2, 0, 4, 2), (0, 2, 2, 4), (2, 2, 4, 4)
        ])

    def test_every_pixel_covered_once_or_more_without_duplicate_windows(self):
        for width in range(1, 17):
            for height in range(1, 12):
                for overlap in range(4):
                    boxes = tiles(width, height, 4, overlap)
                    self.assertEqual(len(boxes), len(set(boxes)))
                    pixels = set()
                    for left, top, right, bottom in boxes:
                        self.assertTrue(0 <= left < right <= width)
                        self.assertTrue(0 <= top < bottom <= height)
                        pixels.update((x, y) for x in range(left, right)
                                      for y in range(top, bottom))
                    self.assertEqual(len(pixels), width * height)

    def test_invalid_geometry_is_rejected(self):
        for args in [(0, 4, 3, 1), (4, -1, 3, 1), (4, 4, 0, 0),
                     (4, 4, 3, -1), (4, 4, 3, 3), (4, 4, 3, 4)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                tiles(*args)

    def test_only_integer_pixels(self):
        for value in (True, 1.5, "4"):
            with self.assertRaises(TypeError):
                tiles(value, 4, 4, 0)
