"""색의 톤: 형광처럼 보이는 순색을 쓰지 않는다(2026-12-25에 정한 것). 화면의 값(tokens.css, themes.css)과, 꾸밈·화면·그림의 파일에 직접 적은 색을 함께 본다."""
import colorsys
import pathlib
import re
import unittest

from tools.art import glass

SHEETS = sorted(pathlib.Path("site/css").glob("*.css"))
# 꾸밈 파일이 아닌데 색을 직접 적은 것: 화면의 뼈대, 주소창의 색, 색 고르기 화면, 아이콘, 공유 그림과 공유용 쪽
OTHERS = [pathlib.Path(name) for name in ("site/404.html", "site/index.html", "site/site.webmanifest", "site/js/theme.js", "site/js/views/design.js",
                                         "tools/art/mark.py", "tools/art/social.html", "tools/art/share.html", "tools/publish/share/page.py")]
ICONS = sorted(pathlib.Path("site/assets/icon").glob("*.svg"))
WRITTEN = re.compile(r"#(?:[0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3,4})\b|rgba?\([\d., /]+\)", re.I)
# 이 시험이 잴 수 없는 꼴. 색은 위의 두 꼴로 적는다
UNREAD = re.compile(r"\b(?:hsla?|hwb|lab|lch|oklab|oklch)\(|rgba?\([^)]*%[^)]*\)", re.I)
NAMED = re.compile(r":[^;{}]*?(?<![\w-])(?:yellow|gold|orange|red|blue|lime|green|cyan|aqua|magenta|fuchsia|violet|purple|pink|hotpink|indigo)(?![\w-])", re.I)
VIVID = 0.6     # 이 값을 넘는 선명함은 화면에서 형광처럼 튄다. 예전의 노랑(#ffcc00)은 1.0, 파랑(#2b59e0)은 0.71이었다
CHROMA = 0.155  # 눈에 보이는 진하기(OKLCH의 채도). 선명함의 셈이 놓치는 보라, 짙은 남색, 밝은 초록을 잡는다
FORM = re.compile(r"--cell-(?:must|optional|auto):[^;]*;")   # 배출량 보고서 안내의 칸 색: 공식 엑셀 양식의 색을 따른다


def vividness(rgb):
    """선명함(0에서 1): 가장 밝은 빛깔과 가장 어두운 빛깔의 차."""
    return (max(rgb[:3]) - min(rgb[:3])) / 255


def chroma(rgb):
    """눈에 보이는 진하기: OKLab으로 옮겨 무채색에서 얼마나 떨어져 있는지 잰다."""
    red, green, blue = ((value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4) for value in (part / 255 for part in rgb[:3]))
    long = (0.4122214708 * red + 0.5363325363 * green + 0.0514459929 * blue) ** (1 / 3)
    middle = (0.2119034982 * red + 0.6806995451 * green + 0.1073969566 * blue) ** (1 / 3)
    short = (0.0883024619 * red + 0.2817188376 * green + 0.6299787005 * blue) ** (1 / 3)
    return ((1.9779984951 * long - 2.4285922050 * middle + 0.4505937099 * short) ** 2 + (0.0259040371 * long + 0.7827717662 * middle - 0.8086757660 * short) ** 2) ** 0.5


def loud(rgb):
    return vividness(rgb) > VIVID or chroma(rgb) > CHROMA


def lines(file):
    """파일의 줄: [(줄 번호, 글)]. 꾸밈의 주석과 공식 양식의 칸 색은 뺀다."""
    text = file.read_text(encoding="utf-8")
    if file.suffix == ".css":
        text = FORM.sub("", re.sub(r"/\*.*?\*/", lambda found: "\n" * found.group().count("\n"), text, flags=re.S))
    return list(enumerate(text.splitlines(), 1))


def color(text):
    if text.startswith("#"):
        digits = text[1:]
        digits = "".join(letter * 2 for letter in digits) if len(digits) < 6 else digits
        text = "#" + digits[:6]   # 비치는 정도는 재지 않는다
    return glass.color(text)


class CalmTest(unittest.TestCase):
    def test_the_measure_tells_the_old_colours_from_the_new(self):
        for old in ("#ffcc00", "#2b59e0", "#003399", "#5a4bd6", "#7a48d6", "#4ade80"):
            self.assertTrue(loud(color(old)), old)
        for name in ("--accent", "--brand-bright", "--bad", "--chart-line-3"):
            self.assertFalse(loud(color(glass.tokens("navy")[name])), name)

    def test_the_written_forms_are_all_read(self):
        self.assertEqual(WRITTEN.findall("a #FFCC00 b #fc0 c #ffcc0080 d rgb(255 204 0 / 0.5) e rgba(1, 2, 3, .4)"), ["#FFCC00", "#fc0", "#ffcc0080", "rgb(255 204 0 / 0.5)", "rgba(1, 2, 3, .4)"])
        for text in ("color: hsl(50 100% 50%)", "fill: oklch(0.9 0.2 90)", "color: rgb(100% 80% 0%)"):
            self.assertRegex(text, UNREAD)
        self.assertRegex("border: 1px solid gold;", NAMED)
        self.assertNotRegex(".art .gold { fill: var(--a-gold); }", NAMED)

    def test_no_file_writes_a_vivid_colour(self):
        found = [f"{file}:{at} {one}" for file in SHEETS + OTHERS + ICONS for at, line in lines(file) for one in WRITTEN.findall(line) if loud(color(one))]
        self.assertEqual(found, [])

    def test_no_sheet_writes_a_colour_the_measure_cannot_read(self):
        found = [f"{sheet}:{at} {line.strip()[:80]}" for sheet in SHEETS for at, line in lines(sheet) if UNREAD.search(line) or NAMED.search(line)]
        self.assertEqual(found, [])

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
                     ("--accent", "--feat-bg", 4.5), ("--accent-strong", "--surface", 3.0), ("--focus", "--surface", 3.0), ("--focus", "--surface-2", 3.0), ("--on-accent", "--accent-soft", 4.5) if variant != "midnight" else ("--accent", "--accent-soft", 4.5), ("--photo-deep", "--on-deep", 4.5), ("--on-deep-3", "--foot-bg", 4.5)]
            for ink, ground, floor in pairs:
                value = glass.contrast(glass.color(values[ink]), glass.color(values[ground]))
                self.assertGreaterEqual(value, floor, f"{variant} {ink} / {ground}: {value:.2f}")


if __name__ == "__main__":
    unittest.main()
