"""실제 사진(sources/photos.json, tools/photos): 사진마다 출처와 이용 조건이 적혀 있는지, 파일과 화면의 목록이 그것과 맞는지,
화면에 놓는 자리(site/js/photo/where.js)가 있는 사진과 있는 화면의 그림만 가리키는지."""
import json
import pathlib
import re
import shutil
import struct
import subprocess
import unittest

from tools.photos import book as book_tool
from tools.photos import shapes

BOOK = json.loads(pathlib.Path("sources/photos.json").read_text(encoding="utf-8"))["photos"]
FILES = pathlib.Path("site/assets/photos")
ART = pathlib.Path("site/assets/art")
LAST = "2022-06-30"   # AI로 만든 그림이 사진 사이트에 흔해지기 전까지
SCRIPT = """
const { PHOTOS } = await import('./site/js/photo/book.js');
const { WHERE } = await import('./site/js/photo/where.js');
const { SIZE } = await import('./site/js/photo/size.js');
console.log(JSON.stringify({ photos: PHOTOS, where: WHERE, size: SIZE }));
"""


def size(path):
    """WebP(손실 압축, VP8) 파일의 너비와 높이."""
    head = path.read_bytes()[:30]
    if head[:4] != b"RIFF" or head[8:16] != b"WEBPVP8 ":
        raise AssertionError(f"{path}: 손실 압축 WebP가 아님")
    width, height = struct.unpack("<HH", head[26:30])
    return width & 0x3FFF, height & 0x3FFF


class PhotoBookTest(unittest.TestCase):
    def test_every_photo_says_where_it_came_from(self):
        self.assertEqual(len({one["id"] for one in BOOK}), len(BOOK))
        for one in BOOK:
            with self.subTest(one["id"]):
                self.assertRegex(one["page"], r"^https://unsplash\.com/photos/[A-Za-z0-9_-]+$")
                self.assertRegex(one["file"], r"^https://images\.unsplash\.com/photo-\d{10,13}-[0-9a-f]+$")   # 유료(Unsplash+)는 premium_photo로 시작한다
                self.assertEqual(one["licence"], "Unsplash License")
                self.assertTrue(one["author"].strip() and one["shows"].strip())
                self.assertRegex(one["checked"], r"^\d{4}-\d{2}-\d{2}$")
                self.assertRegex(one["published"], r"^\d{4}-\d{2}-\d{2}$")
                self.assertLessEqual(one["published"], LAST)
                self.assertGreaterEqual(one["checked"], one["published"])

    def test_the_files_match_the_book(self):
        wanted = {f"{one['id']}-{shape}.webp": shapes.SHAPES[shape] for one in BOOK for shape in one["cuts"]}
        self.assertEqual({path.name for path in FILES.iterdir()}, set(wanted))
        for name, shape in wanted.items():
            self.assertEqual(size(FILES / name), shape, name)
            self.assertLess((FILES / name).stat().st_size, 200_000, name)

    def test_the_screen_list_is_made_from_the_book(self):
        # 목록만 고치고 다시 만들지 않으면 여기에서 잡힌다: python3 -m tools.photos.book
        self.assertEqual(book_tool.OUT.read_text(encoding="utf-8"), book_tool.text(BOOK))

    def test_the_notice_names_every_photo(self):
        notice = pathlib.Path("site/assets/third-party.txt").read_text(encoding="utf-8")
        for one in BOOK:
            self.assertIn(f"{one['id']}: {one['author']}, {one['page']}\n", notice)


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면의 자리는 시험하지 않는다")
class PlaceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr[-1500:])
        cls.seen = json.loads(done.stdout)
        # 칸(카드)으로도 나오는 그림: 첫 화면의 길잡이와 부문별 정보, 해설서의 장
        read = lambda name: pathlib.Path(f"site/js/views/home/{name}.js").read_text(encoding="utf-8")
        cls.ways = re.findall(r'art: "([a-z-]+)"', read("start"))
        cls.sectors = re.findall(r'\["([a-z]+)", "[가-힣]+", "5[a-f]"\]', read("sectors"))
        cls.chapters = [one["id"] for one in json.loads(pathlib.Path("data/handbook.json").read_text(encoding="utf-8"))["chapters"]]
        cls.cards = {*cls.ways, *(f"sector-{one}" for one in cls.sectors), *(f"hb-{one}" for one in cls.chapters)}

    def test_every_place_has_a_photo_cut_for_it(self):
        """쓰임새는 자리가 정한다: 첫 화면은 hero와 tall, 나머지는 머리 띠의 band, 칸으로도 나오는 것은 card. 쓰지 않는 사진과 파일은 싣지 않는다."""
        needed = {}
        for name, photo in self.seen["where"].items():
            needed.setdefault(photo, set()).update({"hero", "tall"} if name == "home" else {"band", "card"} if name in self.cards else {"band"})
        self.assertEqual({one["id"]: set(one["cuts"]) for one in BOOK}, needed)

    def test_every_place_is_the_name_of_a_picture(self):
        """왼쪽의 이름은 화면이 부르는 삽화의 이름이다. 이름이 바뀌면 사진이 조용히 사라지고 삽화가 나온다."""
        for name in self.seen["where"]:
            if name != "home":
                self.assertTrue((ART / f"{name}.svg").is_file(), name)

    def test_every_card_has_a_photo(self):
        """한 줄에 사진과 삽화가 섞이지 않는다."""
        self.assertEqual((len(self.ways), len(self.sectors)), (4, 6))
        self.assertEqual(sorted(self.cards - set(self.seen["where"])), [])

    def test_the_sizes_match_the_program(self):
        self.assertEqual({name: tuple(one) for name, one in self.seen["size"].items()}, shapes.SHAPES)


if __name__ == "__main__":
    unittest.main()
