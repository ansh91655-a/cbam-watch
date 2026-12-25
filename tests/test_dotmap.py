"""점 지도(tools/art/dotmap.py)와 그 그림을 쓰는 꾸밈: 점을 선으로 묶기, 만들어 둔 그림과 꾸밈의 값이 맞는지."""
import pathlib
import re
import unittest

from tools.art import dotmap

MODULE = pathlib.Path("site/js/ui/heromap.js")


class DotsTest(unittest.TestCase):
    def test_dots_in_a_row_are_written_as_one_line(self):
        step = dotmap.STEP
        rows = [(10.0, [(5.0, "land"), (5.0 + step, "land"), (5.0 + 2 * step, "eu"), (5.0 + 3 * step, "land"), (5.0 + 5 * step, "land")]),
                (20.0, [(9.0, "eu")])]
        self.assertEqual(dotmap.runs(rows, "land"), f"M5 10h{step + 0.1:.1f}M{5 + 3 * step:g} 10h0.1M{5 + 5 * step:g} 10h0.1")   # 이어진 둘, 떨어진 하나씩
        self.assertEqual(dotmap.runs(rows, "eu"), f"M{5 + 2 * step:g} 10h0.1M9 20h0.1")
        self.assertEqual(dotmap.runs(rows, "kr"), "")

    def test_the_projection_goes_there_and_back(self):
        for lon, lat in ((129.05, 35.1), (4.14, 51.95), (104.1, 1.25)):
            back = dotmap.unproject(*dotmap.project(lon, lat))
            self.assertAlmostEqual(back[0], lon, places=6)
            self.assertAlmostEqual(back[1], lat, places=6)
        x, y = dotmap.project(dotmap.WEST, dotmap.NORTH)
        self.assertAlmostEqual(x, 0.0)
        self.assertAlmostEqual(y, 0.0)
        self.assertAlmostEqual(dotmap.project(dotmap.EAST, dotmap.SOUTH)[0], dotmap.WIDTH)


class PictureTest(unittest.TestCase):
    """만들어 둔 그림(site/js/ui/heromap.js)과 꾸밈의 값이 만드는 프로그램과 맞는다."""

    @classmethod
    def setUpClass(cls):
        cls.module = MODULE.read_text(encoding="utf-8")
        cls.map = pathlib.Path("site/css/map.css").read_text(encoding="utf-8")
        cls.layout = pathlib.Path("site/css/layout.css").read_text(encoding="utf-8")

    def test_the_picture_was_made_by_this_program(self):
        size = f'viewBox=\\"0 0 {dotmap.WIDTH:.0f} {dotmap.HEIGHT:.0f}\\"'
        self.assertEqual(self.module.count(size), 1)
        for kind in ("map-land", "map-eu", "map-kr"):
            self.assertIn(f'class=\\"map-dots {kind}\\" d=\\"M', self.module)
        self.assertNotIn("<text", self.module)                                          # 지도에는 글을 얹지 않는다
        self.assertLess(len(self.module), 12000)

    def test_the_dot_spacing_and_the_frame_match_the_style_sheets(self):
        dash, gap = re.search(r"\.map-dots \{[^}]*stroke-dasharray: ([\d.]+) ([\d.]+)", self.map).groups()
        self.assertAlmostEqual(float(dash) + float(gap), dotmap.STEP)                   # 점선의 토막과 틈을 더하면 점 사이의 거리다
        frames = re.findall(r"aspect-ratio: (\d+) / (\d+)", self.layout)
        self.assertEqual(set(frames), {(f"{dotmap.WIDTH:.0f}", f"{dotmap.HEIGHT:.0f}")})  # 머리 띠의 틀이 그림의 크기와 같다

    def test_the_map_leaves_the_header_band_on_narrow_screens(self):
        """글이 화면 너비를 다 쓰는 폭에서는 점 지도를 뺀다. 남겨 두면 화면 설명과 탭이 점 위에 놓인다."""
        gone = re.search(r"@media \(max-width: (\d+)px\) \{ \.band-map \{ display: none; \}", self.layout).group(1)
        photo = pathlib.Path("site/css/photo.css").read_text(encoding="utf-8")
        self.assertIn(f"@media (min-width: {int(gone) + 1}px)", photo)                 # 사진이 있는 머리 띠도 같은 폭부터 글의 오른쪽을 비운다


if __name__ == "__main__":
    unittest.main()
