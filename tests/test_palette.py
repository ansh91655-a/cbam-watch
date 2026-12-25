"""색의 톤: 형광처럼 보이는 순색을 쓰지 않는다(2026-12-25에 정한 것). 색 변형의 값(tokens.css, themes.css)과 꾸밈 파일에 직접 적은 색을 함께 본다."""
import colorsys
import pathlib
import re
import unittest

from tools.art import glass

SHEETS = sorted(pathlib.Path("site/css").glob("*.css"))
WRITTEN = re.compile(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b|rgba?\([\d., /%]+\)")
VIVID = 0.6    # 이 값을 넘는 선명함은 화면에서 형광처럼 튄다. 예전의 노랑(#ffcc00)은 1.0, 파랑(#2b59e0)은 0.71이었다
FORM = {"--cell-must", "--cell-optional", "--cell-auto"}   # 배출량 보고서 안내의 칸 색: 공식 엑셀 양식의 색을 따른다


def vividness(rgb):
    """선명함(0에서 1): 가장 밝은 빛깔과 가장 어두운 빛깔의 차."""
    return (max(rgb[:3]) - min(rgb[:3])) / 255


def written(sheet):
    """꾸밈 파일에 적힌 색: [(줄 번호, 색)]. 공식 양식의 색을 적은 줄은 뺀다."""
    found = []
    for at, line in enumerate(sheet.read_text(encoding="utf-8").splitlines(), 1):
        if any(name + ":" in line for name in FORM):
            continue
        line = re.sub(r"/\*.*?(\*/|$)", "", line)
        found += [(at, one) for one in WRITTEN.findall(line)]
    return found


def color(text):
    if re.fullmatch(r"#[0-9a-fA-F]{3}", text):
        text = "#" + "".join(letter * 2 for letter in text[1:])
    return glass.color(text)


class CalmTest(unittest.TestCase):
    def test_the_measure_tells_the_old_colours_from_the_new(self):
        self.assertGreater(vividness(glass.color("#ffcc00")), VIVID)
        self.assertGreater(vividness(glass.color("#2b59e0")), VIVID)
        self.assertLess(vividness(glass.color(glass.tokens("navy")["--accent"])), VIVID)

    def test_no_sheet_writes_a_vivid_colour(self):
        loud = [f"{sheet.name}:{at} {one}" for sheet in SHEETS for at, one in written(sheet) if vividness(color(one)) > VIVID]
        self.assertEqual(loud, [])

    def test_the_backdrop_has_no_coloured_lights(self):
        for variant in glass.VARIANTS:
            values = glass.tokens(variant)
            self.assertEqual(values["--field"], "none", variant)
            self.assertLess(vividness(glass.color(values["--bg"])), 0.08, variant)

    def test_the_brand_stays_navy(self):
        for name in ("--deep-1", "--deep-2", "--table-head", "--photo-deep", "--brand"):
            red, green, blue, _ = glass.color(glass.tokens("navy")[name])
            hue = colorsys.rgb_to_hsv(red / 255, green / 255, blue / 255)[0] * 360
            self.assertTrue(205 <= hue <= 225, f"{name}: {hue:.0f}")

    def test_the_veil_over_a_photo_is_the_colour_it_sinks_into(self):
        for variant in ("navy", "white"):
            values = glass.tokens(variant)
            veil = tuple(float(number) for number in values["--photo-veil"].split())
            self.assertEqual(veil, glass.color(values["--photo-deep"])[:3], variant)


class ContrastTest(unittest.TestCase):
    """눈에 띄어야 하는 표시가 낮은 색이 되어도 보인다."""

    def test_marks_and_buttons(self):
        for variant in glass.VARIANTS:
            values = glass.tokens(variant)
            pairs = [("--on-accent", "--accent", 4.5), ("--on-brand", "--brand", 4.5), ("--table-head-ink", "--table-head", 4.5), ("--on-feat", "--feat-bg", 4.5), ("--on-feat-2", "--feat-bg", 4.5),
                     ("--on-feat-link", "--feat-bg", 4.5), ("--accent", "--feat-bg", 4.5), ("--accent-strong", "--surface", 3.0), ("--photo-deep", "--on-deep", 4.5), ("--on-deep-3", "--foot-bg", 4.5)]
            for ink, ground, floor in pairs:
                value = glass.contrast(glass.color(values[ink]), glass.color(values[ground]))
                self.assertGreaterEqual(value, floor, f"{variant} {ink} / {ground}: {value:.2f}")


if __name__ == "__main__":
    unittest.main()
