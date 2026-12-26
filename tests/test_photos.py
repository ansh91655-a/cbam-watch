"""실제 사진(sources/photos.json, tools/photos): 사진마다 출처와 이용 조건이 적혀 있는지, 파일이 그것과 맞는지,
화면에 놓는 자리(site/js/photo/where.js)가 있는 사진만 가리키고 있는 화면이 부르는지."""
import json
import pathlib
import re
import shutil
import struct
import subprocess
import unittest

from PIL import Image

from tools.photos import made, make, shapes

BOOK = json.loads(pathlib.Path("sources/photos.json").read_text(encoding="utf-8"))["photos"]
FILES = pathlib.Path("site/assets/photos")
LIMIT, LIMIT_BIG = 200_000, 500_000   # 파일 하나의 크기. 큰 화면에만 주는 것은 더 커도 된다
LAST = "2022-06-30"   # AI로 만든 그림이 사진 사이트에 흔해지기 전까지
SCRIPT = """
const { WHERE } = await import('./site/js/photo/where.js');
const { SIZE } = await import('./site/js/photo/size.js');
const { PHOTOS } = await import('./site/js/news/photo.js');
const { PICTURES } = await import('./site/js/toolkit/pictures.js');
const scenes = (await import('node:fs')).readFileSync('./site/js/home/scenes.js', 'utf8').match(/photo: "[a-z]+"/g).map((one) => one.slice(8, -1));
console.log(JSON.stringify({ where: WHERE, size: SIZE, news: PHOTOS, tools: Object.values(PICTURES), scenes }));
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
    names |= set(re.findall(r': "([a-z]+)";', re.search(r"export function pictureOf\(.*?\n\}", read("photo/laws.js"), re.S).group(0)))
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
        wanted = {f"{one['id']}-{shape}.webp": shapes.SHAPES[shape] for one in BOOK for shape, _ in shapes.wanted(one)}
        self.assertEqual({path.name for path in FILES.iterdir()}, set(wanted))
        for name, shape in wanted.items():
            self.assertEqual(size(FILES / name), shape, name)
            self.assertLess((FILES / name).stat().st_size, LIMIT_BIG if name.endswith("big.webp") else LIMIT, name)

    def test_the_files_were_made_from_what_the_book_says_now(self):
        """목록의 주소나 자르는 자리만 고치고 다시 만들지 않으면(python3 -m tools.photos.make <id>) 화면에는 예전 사진이 남는다."""
        table = made.read()
        self.assertEqual({name: row["from"] for name, row in table.items()}, {f"{one['id']}-{shape}.webp": made.recipe(one, shape) for one in BOOK for shape, _ in shapes.wanted(one)})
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
        # 머리 띠 말고 칸으로도 나오는 그림: 첫 화면의 바로가기와 부문별 정보(세로로 긴 칸), 해설서의 장(카드)
        read = lambda name: pathlib.Path(f"site/js/views/home/{name}.js").read_text(encoding="utf-8")
        cls.ways = re.findall(r'photo: "([a-z-]+)"', read("ways"))
        cls.sectors = re.findall(r'\["([a-z]+)", "[가-힣]+", "5[a-f]"\]', read("sectors"))
        cls.chapters = [one["id"] for one in json.loads(pathlib.Path("data/handbook.json").read_text(encoding="utf-8"))["chapters"]]
        cls.columns = {*cls.ways, *(f"sector-{one}" for one in cls.sectors)}
        cls.cards = {f"hb-{one}" for one in cls.chapters}

    def test_every_place_has_a_photo_cut_for_it(self):
        """쓰임새는 자리가 정한다: 첫 화면의 장면은 hero와 tall, 화면 머리 띠는 band, 첫 화면의 세로로 긴 칸은 tall, 해설서의 장과 소식 줄, 기업 활용 자료(묶음, 업무 순서, 상담 창구)에 놓는 것은 card, 소식에 놓는 것은 첫 화면의 주요 소식에 크게도 놓이므로 cardbig도. 쓰지 않는 사진과 파일은 싣지 않는다."""
        needed = {}
        for name, photo in self.seen["where"].items():
            needed.setdefault(photo, set()).update({"band"} | ({"card"} if name in self.cards else set()) | ({"tall"} if name in self.columns else set()))
        for photo in self.seen["scenes"]:
            needed.setdefault(photo, set()).update({"hero", "tall"})
        path = [step["photo"] for step in json.loads(pathlib.Path("data/toolkit.json").read_text(encoding="utf-8"))["path"]]
        named = [name for file in pathlib.Path("site/js").rglob("*.js") for name in re.findall(r'cardPhoto\("([a-z-]+)"', file.read_text(encoding="utf-8"))]
        # 설명 그림의 칸에 놓는 사진(부문)도 카드의 꼴을 쓴다(figure/kinds/tiles.js)
        drawn = [self.seen["where"][name] for file in pathlib.Path("data").rglob("*.json") for name in re.findall(r'"photo": "(sector-[a-z]+)"', file.read_text(encoding="utf-8"))]
        self.assertGreaterEqual(len(drawn), 6)
        for photo in [*self.seen["news"], *self.seen["tools"], *path, *named, *drawn]:
            needed.setdefault(photo, set()).add("card")
        for photo in self.seen["news"]:
            needed[photo].add("cardbig")
        own = set(shapes.DERIVED)   # 저절로 만들어지는 꼴의 자리를 따로 적어 둔 것은 셈하지 않는다
        self.assertEqual({one["id"]: set(one["cuts"]) - own for one in BOOK}, needed)
        for one in BOOK:   # 같은 소식의 사진이 자리의 크기에 따라 다른 곳을 보이지 않는다
            if "cardbig" in one["cuts"]:
                self.assertEqual(one["cuts"]["cardbig"], one["cuts"]["card"], one["id"])

    def test_every_place_is_the_name_of_a_picture(self):
        """왼쪽의 이름은 화면이 부르는 이름이다. 화면이 부르지 않는 이름이 있으면, 이름이 바뀌어 사진이 조용히 사라진 것이다."""
        self.assertEqual(sorted(set(self.seen["where"]) - self.cards - self.columns - named_by_screens()), [])

    def test_every_card_has_a_photo(self):
        """한 줄에 사진이 있는 칸과 없는 칸이 섞이지 않는다."""
        self.assertEqual((len(self.ways), len(self.sectors), len(set(self.seen["scenes"]))), (4, 6, 4))
        self.assertEqual(sorted((self.cards | self.columns) - set(self.seen["where"])), [])

    def test_the_sizes_match_the_program(self):
        self.assertEqual({name: tuple(one) for name, one in self.seen["size"].items()}, shapes.SHAPES)


class CutTest(unittest.TestCase):
    def test_a_photo_is_never_enlarged(self):
        """원본에서 잘라 낸 자리가 만들 크기보다 작으면 늘려야 해서 흐려진다. 그런 사진은 만들지 않는다."""
        picture = Image.new("RGB", (3000, 2000))
        self.assertEqual(make.cut(picture, (2880, 1216), (0.5, 0.5)).size, (2880, 1216))
        with self.assertRaises(ValueError):
            make.cut(picture, (2880, 1216), (0.5, 0.5), 1.2)


if __name__ == "__main__":
    unittest.main()
