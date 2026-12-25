"""실제 사진(sources/photos.json, tools/photos): 사진마다 출처와 이용 조건이 적혀 있는지, 파일이 그것과 맞는지,
화면에 놓는 자리(site/js/photo/where.js)가 있는 사진과 있는 화면의 그림만 가리키는지."""
import json
import pathlib
import re
import shutil
import struct
import subprocess
import unittest

from tools.photos import made, shapes

BOOK = json.loads(pathlib.Path("sources/photos.json").read_text(encoding="utf-8"))["photos"]
FILES = pathlib.Path("site/assets/photos")
ART = pathlib.Path("site/assets/art")
LAST = "2022-06-30"   # AI로 만든 그림이 사진 사이트에 흔해지기 전까지
SCRIPT = """
const { WHERE } = await import('./site/js/photo/where.js');
const { SIZE } = await import('./site/js/photo/size.js');
const { PHOTOS } = await import('./site/js/news/photo.js');
const { PICTURES } = await import('./site/js/toolkit/pictures.js');
console.log(JSON.stringify({ where: WHERE, size: SIZE, news: PHOTOS, tools: Object.values(PICTURES) }));
"""


def size(path):
    """WebP(손실 압축, VP8) 파일의 너비와 높이."""
    head = path.read_bytes()[:30]
    if head[:4] != b"RIFF" or head[8:16] != b"WEBPVP8 ":
        raise AssertionError(f"{path}: 손실 압축 WebP가 아님")
    width, height = struct.unpack("<HH", head[26:30])
    return width & 0x3FFF, height & 0x3FFF


def named_by_screens():
    """화면들이 머리 띠(band)에 넘기는 그림의 이름. 글로 적은 이름과, 이름을 고르는 곳(기업 활용 자료의 이름, 규제의 묶음, 규정 원문)의 것을 모은다."""
    read = lambda name: pathlib.Path(f"site/js/{name}").read_text(encoding="utf-8")
    calls = [line for path in pathlib.Path("site/js/views").rglob("*.js") for line in path.read_text(encoding="utf-8").splitlines() if "band(" in line]
    names = {name for line in calls for name in re.findall(r'(?:groupTabs\("[a-z]+"\)|null), "([a-z-]+)"\)', line)}
    names |= set(re.findall(r'export const TOOLKIT = "([a-z]+)"', read("toolkit/shelf.js")))
    names |= set(re.findall(r'"([a-z-]+)"', re.search(r"const picture = .*\? (.*)\);", read("views/rules.js")).group(1)))
    names |= set(re.findall(r': "([a-z]+)";', re.search(r"function lawArt\(.*?\n\}", read("ui/art.js"), re.S).group(0)))
    return names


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

    def test_the_files_were_made_from_what_the_book_says_now(self):
        """목록의 주소나 자르는 자리만 고치고 다시 만들지 않으면(python3 -m tools.photos.make <id>) 화면에는 예전 사진이 남는다."""
        table = made.read()
        self.assertEqual({name: row["from"] for name, row in table.items()}, {f"{one['id']}-{shape}.webp": made.recipe(one, shape) for one in BOOK for shape in one["cuts"]})
        for name, row in table.items():
            self.assertEqual(made.digest(FILES / name), row["sha256"], name)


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
        """쓰임새는 자리가 정한다: 첫 화면은 hero와 tall, 나머지는 머리 띠의 band, 칸으로도 나오거나 소식 줄, 기업 활용 자료(묶음, 업무 순서, 상담 창구)에 놓는 것은 card. 쓰지 않는 사진과 파일은 싣지 않는다."""
        needed = {}
        for name, photo in self.seen["where"].items():
            needed.setdefault(photo, set()).update({"hero", "tall"} if name == "home" else {"band", "card"} if name in self.cards else {"band"})
        path = [step["photo"] for step in json.loads(pathlib.Path("data/toolkit.json").read_text(encoding="utf-8"))["path"]]
        named = [name for file in pathlib.Path("site/js").rglob("*.js") for name in re.findall(r'cardPhoto\("([a-z-]+)"', file.read_text(encoding="utf-8"))]
        for photo in [*self.seen["news"], *self.seen["tools"], *path, *named]:
            needed.setdefault(photo, set()).add("card")
        self.assertEqual({one["id"]: set(one["cuts"]) for one in BOOK}, needed)

    def test_every_place_is_the_name_of_a_picture(self):
        """왼쪽의 이름은 화면이 부르는 삽화의 이름이다. 화면이 부르지 않는 이름이 있으면, 이름이 바뀌어 사진이 조용히 사라진 것이다."""
        self.assertEqual(sorted(set(self.seen["where"]) - self.cards - named_by_screens() - {"home"}), [])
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
