"""사진 위의 글자가 읽히는지(tools/photos/veil.py): 첫 화면의 큰 머리와 화면 머리 띠에서, 실제 사진의 가장 밝은 칸 위의 대비."""
import re
import unittest

from tools.art import glass
from tools.photos import veil

STYLES = {place: sheet.read_text(encoding="utf-8") for place, sheet in veil.SHEETS.items()}
VEIL = (16.0, 29.0, 49.0)


class VeilTest(unittest.TestCase):
    def test_text_over_every_photo_is_readable(self):
        for place, style in STYLES.items():
            for value, need, width, name, photo in veil.lowest(place, style):
                self.assertGreaterEqual(value, need, f"{place} {width}px {name}: {photo} 위 대비 {value:.2f}")

    def test_a_thinner_veil_is_noticed(self):
        """가장 옅은 자리의 값을 낮추면 셈이 그것을 알아챈다(좁은 화면과 넓은 화면의 규칙을 섞지 않는다)."""
        for place, narrow in (("hero", False), ("hero", True), ("band", False), ("band", True)):
            rule = veil.rule_of(place, narrow, STYLES[place])
            thin = STYLES[place].replace(rule, re.sub(r"/ 0\.\d+\)", "/ 0.1)", rule))
            self.assertNotEqual(thin, STYLES[place])
            sizes = {size[0] for size, _, is_narrow, _ in veil.PLACES[place] if is_narrow == narrow}
            self.assertTrue(any(value < need for value, need, width, _, _ in veil.lowest(place, thin) if width in sizes), (place, narrow))

    def test_the_layers_are_read_as_the_browser_paints_them(self):
        [layer] = veil.layers("background: linear-gradient(90deg, rgb(var(--photo-veil) / 0.8), rgb(var(--photo-veil) / 0.4) 50%, transparent);", VEIL)
        self.assertEqual([round(veil.alpha_at(layer, 1000, 400, x, 100), 3) for x in (0, 250, 500, 750, 1000)], [0.8, 0.6, 0.4, 0.2, 0.0])
        [down] = veil.layers("linear-gradient(180deg, transparent 50%, rgb(var(--photo-veil) / 0.6))", VEIL)
        self.assertEqual([round(veil.alpha_at(down, 1000, 400, 10, y), 3) for y in (0, 200, 300, 400)], [0.0, 0.0, 0.3, 0.6])
        with self.assertRaises(ValueError):
            veil.layers("linear-gradient(90deg, #101d31, transparent)", VEIL)

    def test_text_over_photos_is_light_in_every_theme(self):
        """화이트의 짙은 글씨가 남색 면 위에 놓이지 않도록, 사진이 있는 두 자리는 제 글자 색을 정해 둔다."""
        for place, name in (("hero", r"\.hero"), ("band", r"\.view-head\[data-photo\]")):
            rule = re.search(r"(?m)^" + name + r" \{([^}]*)\}", STYLES[place]).group(1)
            for token in ("--on-deep", "--on-deep-2", "--on-deep-3"):
                value = re.search(token + r": (#[0-9a-f]{6})", rule).group(1)
                self.assertGreaterEqual(glass.contrast(glass.color(value), VEIL), 7, f"{place} {token}")


if __name__ == "__main__":
    unittest.main()
