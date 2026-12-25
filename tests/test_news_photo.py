"""소식의 자료 사진 고르기(site/js/news/photo.js): 내용과 맞는 사진만 고르고 맞는 것이 없으면 비워 두는지,
한 주제의 가까운 줄에 같은 사진이 놓이지 않는지, 어느 화면에서나 같은 소식에 같은 사진이 놓이는지, 그림이 이미 있거나 제목뿐인 소식은 빼는지."""
import json
import pathlib
import shutil
import subprocess
import unittest

from tools.photos import shapes

BOOK = json.loads(pathlib.Path("sources/photos.json").read_text(encoding="utf-8"))["photos"]
ITEMS = json.loads(pathlib.Path("data/items.json").read_text(encoding="utf-8"))
ROWS = ITEMS["items"] if isinstance(ITEMS, dict) else ITEMS
SCRIPT = """
import { readFileSync } from 'node:fs';
const { PHOTOS, photosFor } = await import('./site/js/news/photo.js');
const lists = JSON.parse(readFileSync(0, 'utf8'));
console.log(JSON.stringify({ photos: PHOTOS, picked: lists.map((items) => [...photosFor(items)]) }));
"""


def pick(*lists):
    done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], input=json.dumps(lists), capture_output=True, text=True)
    if done.returncode:
        raise AssertionError(done.stderr[-1500:])
    seen = json.loads(done.stdout)
    return seen["photos"], [[tuple(row) for row in one] for one in seen["picked"]]


@unittest.skipUnless(shutil.which("node"), "node가 없으면 고르기는 시험하지 않는다")
class NewsPhotoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = sorted(ROWS, key=lambda item: item.get("published") or item.get("listed") or "", reverse=True)
        cls.photos, (cls.whole, cls.shown) = pick(cls.rows, [item for item in cls.rows if not item.get("withdrawn")])

    def test_every_photo_has_the_small_cut(self):
        cut = {one["id"] for one in BOOK if "card" in one["cuts"]}
        self.assertEqual(sorted(set(self.photos) - cut), [])
        self.assertIn("card", shapes.SHAPES)

    def test_the_same_photo_does_not_come_back_within_a_few_rows(self):
        picked = dict(self.whole)
        self.assertGreater(len(picked), 20)
        for topic in {item["topic"] for item in self.rows}:
            mine = [item for item in self.rows if item["topic"] == topic and not item.get("withdrawn")]
            names = [picked.get(item["id"]) for item in mine]
            for at, name in enumerate(names):
                if name:
                    self.assertNotIn(name, names[max(0, at - 5):at], mine[at]["title"])

    def test_withdrawn_items_do_not_change_the_others(self):
        """내린 소식을 빼고 넘기는 화면(첫 화면)과 넣어 넘기는 화면(소식)에서 같은 소식에 같은 사진이 놓인다."""
        self.assertEqual(self.whole, self.shown)

    def test_items_with_their_own_picture_or_only_a_title_get_none(self):
        plain = {"id": "a", "title": "철강 수출"}
        _, (picked,) = pick([{**plain, "id": "b", "thumb": "x.webp"}, {**plain, "id": "c", "brief": True}, {**plain, "id": "d", "withdrawn": True}, plain])
        self.assertEqual([item for item, _ in picked], ["a"])

    def test_the_photo_follows_what_the_news_is_about(self):
        """영국 소식에 유럽의회, 알루미늄 소식에 제철소처럼 틀린 인상을 주는 사진이 놓이지 않는다."""
        wanted = {"영국 CBAM 시행 준비": "westminster", "재생 알루미늄의 배출량": "extrusion", "시멘트 업계의 대응": "cement", "비료 수입업자의 신고": "granules", "업계 간담회 개최": "boardroom"}
        _, picked = pick(*[[{"id": f"x{n}", "title": title}] for n, title in enumerate(wanted)])
        self.assertEqual([one[0][1] for one in picked], list(wanted.values()))

    def test_news_without_a_matching_photo_gets_none(self):
        """맞는 사진이 없으면 아무 사진이나 놓지 않는다(2026-12-25 결정). 비슷해 보여도 다른 기관인 EU 이사회에 유럽의회 사진을 놓지 않는다."""
        titles = ["국가 관할당국 목록 새 판: 아이슬란드 추가", "EU 이사회, 확대 제안에 대한 입장 합의", "정부 지원사업 안내"]
        _, picked = pick(*[[{"id": f"y{n}", "title": title}] for n, title in enumerate(titles)])
        self.assertEqual(picked, [[], [], []])


if __name__ == "__main__":
    unittest.main()
