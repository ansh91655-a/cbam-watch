"""주소로 바로 연 화면이 쓸 자료와 머리 사진을 먼저 받는 것(site/js/early.js). 실제 화면이 그것을 다 쓰는지는 화면 점검(tools/sitecheck/checks/early.mjs)이 본다."""
import json
import pathlib
import re
import shutil
import subprocess
import unittest

SITE = pathlib.Path("site")
RUN = """
import { readFileSync } from "node:fs";
import vm from "node:vm";
const code = readFileSync("site/js/early.js", "utf8");
const seen = {};
for (const [hash, phone] of JSON.parse(process.argv[1])) {
  const asked = [], photos = [], marks = {};
  const window = { matchMedia: () => ({ matches: phone }) };
  const document = { documentElement: { setAttribute: (name, value) => { marks[name] = value; } }, createElement: () => ({ setAttribute() {} }), head: { appendChild: (link) => photos.push(link.href) } };
  vm.runInNewContext(code, { window, document, location: { hash }, fetch: (url) => { asked.push(url); return Promise.reject(new Error("없음")); } });
  seen[hash + (phone ? " 휴대폰" : "")] = { asked, photo: photos[0] || "", kept: Object.keys(window.CBAM_EARLY), opening: marks["data-opening"] };
}
console.log(JSON.stringify(seen));
"""


def run(*places):
    done = subprocess.run(["node", "--input-type=module", "-e", RUN, json.dumps(places)], capture_output=True, text=True)
    if done.returncode:
        raise AssertionError(done.stderr[-1500:])
    return json.loads(done.stdout)


@unittest.skipUnless(shutil.which("node"), "node가 없으면 시험하지 않는다")
class EarlyTest(unittest.TestCase):
    def test_the_first_screen_asks_for_its_data_and_the_first_photo(self):
        seen = run(["", False], ["", True], ["#main", False])
        self.assertEqual(seen[""]["photo"], "assets/photos/busan-hero.webp")
        self.assertEqual(seen[" 휴대폰"]["photo"], "assets/photos/busan-tall.webp")
        self.assertEqual(seen["#main"], seen[""])
        self.assertEqual(seen[""]["opening"], "home")
        self.assertEqual(seen[""]["asked"], [f"data/{name}.json" for name in ("site", "topics", "items", "events", "digests", "prices", "regulations", "toolkit")])
        self.assertEqual(seen[""]["kept"], [url[5:-5] for url in seen[""]["asked"]])

    def test_the_first_photo_is_the_one_the_first_screen_shows(self):
        first = re.search(r'key: "news", photo: "([a-z]+)"', (SITE / "js/home/scenes.js").read_text(encoding="utf-8")).group(1)
        self.assertIn(f"/{first}-hero.webp", run(["", False])[""]["photo"])

    def test_an_address_with_a_value_does_not_guess_the_photo(self):
        seen = run(["#handbook-uk", False], ["#law-32023R0956.art-7", False], ["#law-../../secret", False], ["#rules", True], ["#nowhere", False])
        self.assertEqual((seen["#handbook-uk"]["photo"], seen["#handbook-uk"]["opening"]), ("", "view"))
        self.assertIn("data/laws/32023R0956.json", seen["#law-32023R0956.art-7"]["asked"])
        self.assertFalse(any("secret" in url or ".." in url for url in seen["#law-../../secret"]["asked"]))
        self.assertEqual(seen["#rules 휴대폰"]["photo"], "assets/photos/chamber-narrow.webp")
        self.assertEqual(seen["#nowhere"]["kept"], ["site", "topics"])
        self.assertEqual(seen["#law-32023R0956.art-7"]["opening"], "wide")   # 넓게 쓰는 화면은 여는 동안에도 넓다

    def test_some_data_is_only_for_the_address_without_a_value(self):
        seen = run(["#handbook", False], ["#handbook-uk", False])
        self.assertEqual(seen["#handbook"]["kept"], ["site", "topics", "handbook", "figures"])
        self.assertEqual(seen["#handbook-uk"]["kept"], ["site", "topics", "handbook"])

    def test_every_name_is_a_view_a_data_file_and_a_photo_of_the_site(self):
        code = (SITE / "js/early.js").read_text(encoding="utf-8")
        rows = re.findall(r'^    ([a-z]+): \["([a-zA-Z/ -]+)"(?:, "([a-z]+)")?(?:, "([a-zA-Z/ -]+)")?\],$', code, re.M)
        self.assertGreater(len(rows), 18)
        self.assertEqual(len(rows), len(re.findall(r"^    [a-z]+: \[", code, re.M)))
        views = re.search(r"const VIEWS = \[(.*?)\]", (SITE / "js/router.js").read_text(encoding="utf-8")).group(1)
        reads = set(re.findall(r'load\("([a-zA-Z/-]+)"', (SITE / "js/data.js").read_text(encoding="utf-8")))
        for view, names, photo, plain in rows:
            with self.subTest(view):
                self.assertIn(f'"{view}"', views)
                self.assertEqual([name for name in f"{names} {plain}".split() if name not in reads], [])
                for shape in ("hero", "herobig", "tall") if view == "home" else ("band", "bandbig", "narrow"):
                    self.assertTrue(not photo or (SITE / f"assets/photos/{photo}-{shape}.webp").is_file(), f"{photo}-{shape}")

    def test_the_screens_split_photos_at_the_same_width(self):
        """조건이 화면이 사진을 고르는 조건(photo/size.js)과 다르면, 쓰지 않을 사진을 받고 쓸 사진을 다시 받는다."""
        sizes = (SITE / "js/photo/size.js").read_text(encoding="utf-8")
        early = (SITE / "js/early.js").read_text(encoding="utf-8")
        phone = re.search(r'const PHONE = "(.*?)"', sizes).group(1)
        hero, band = re.search(r'const BIG = \{ hero: "(.*?)", band: "(.*?)" \}', sizes).groups()
        self.assertIn(f'matchMedia("{phone}")', early)
        self.assertIn(f'matchMedia(home ? "{hero}" : "{band}")', early)


if __name__ == "__main__":
    unittest.main()
