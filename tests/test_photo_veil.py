"""사진 위의 글자가 읽히는지(tools/photos/veil.py): 좁은 화면에서 사진을 덮는 면이 가장 옅은 자리, 사진의 가장 밝은 곳과 어두운 곳에서의 대비."""
import pathlib
import re
import unittest

from tools.art import glass
from tools.photos import veil

FLOOR = 4.5   # 본문 글자의 대비 기준(WCAG AA)
STYLE = pathlib.Path("site/css/photo.css").read_text(encoding="utf-8")


class VeilTest(unittest.TestCase):
    def test_text_over_photos_is_readable_in_every_theme(self):
        for place in veil.PLACES:
            for variant in glass.VARIANTS:
                for name, (value, photo) in veil.lowest(place, variant, STYLE).items():
                    self.assertGreaterEqual(value, FLOOR, f"{place} {variant} {name}: {photo} 위 대비 {value:.2f}")

    def test_the_thinnest_veil_is_read_from_the_narrow_rules(self):
        """넓은 화면의 옅은 면(글씨가 그 위에 놓이지 않는다)과 섞이지 않는다."""
        thin = STYLE.replace("/ 0.74), rgb(var(--photo-veil) / 0.74) 50%", "/ 0.3), rgb(var(--photo-veil) / 0.74) 50%")
        self.assertNotEqual(thin, STYLE)
        self.assertEqual(veil.thinnest("hero", thin), 0.3)
        self.assertLess(veil.lowest("hero", "navy", thin)["--on-deep-2"][0], FLOOR)

    def test_small_text_over_photos_uses_the_clearer_colour(self):
        rule = re.search(r"([^}]*)\{ color: var\(--on-deep-2\); \}", STYLE).group(1)
        for name in (".view-head[data-photo] .fresh", ".hero .hero-fresh"):
            self.assertIn(name, rule)

    def test_the_veil_is_the_same_colour_as_the_ground(self):
        for variant in glass.VARIANTS:
            values = glass.tokens(variant)
            self.assertEqual(tuple(float(part) for part in values["--photo-veil"].split()), glass.color(values["--photo-deep"])[:3], variant)


if __name__ == "__main__":
    unittest.main()
