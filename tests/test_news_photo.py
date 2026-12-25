"""소식의 자료 사진 고르기(site/js/news/photo.js): 있는 사진만 고르는지, 같은 소식에는 같은 사진이 놓이는지,
이웃한 줄에 같은 사진이 놓이지 않는지, 그림이 이미 있거나 제목뿐인 소식은 빼는지."""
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
        cls.photos, (cls.whole, cls.first) = pick(cls.rows, cls.rows[:40])

    def test_every_photo_has_the_small_cut(self):
        cut = {one["id"] for one in BOOK if "card" in one["cuts"]}
        self.assertEqual(sorted(set(self.photos) - cut), [])
        self.assertIn("card", shapes.SHAPES)

    def test_the_same_photo_does_not_come_back_within_a_few_rows(self):
        self.assertGreater(len(self.whole), 20)
        names = [name for _, name in self.whole]
        for at, name in enumerate(names):
            self.assertNotIn(name, names[max(0, at - 5):at], self.whole[at][0])

    def test_showing_more_does_not_change_what_is_already_there(self):
        """'더 보기'를 눌러 목록이 길어져도 앞에 있던 소식의 사진은 그대로다."""
        self.assertEqual(self.whole[:len(self.first)], self.first)

    def test_items_with_their_own_picture_or_only_a_title_get_none(self):
        plain = {"id": "a", "title": "철강 수출"}
        _, (picked,) = pick([{**plain, "id": "b", "thumb": "x.webp"}, {**plain, "id": "c", "brief": True}, {**plain, "id": "d", "withdrawn": True}, plain])
        self.assertEqual([item for item, _ in picked], ["a"])

    def test_the_photo_follows_what_the_news_is_about(self):
        """영국 소식에 유럽의회, 알루미늄 소식에 제철소처럼 틀린 인상을 주는 사진이 놓이지 않는다."""
        _, picked = pick(*[[{"id": f"x{n}", "title": title}] for n, title in enumerate(["영국 CBAM 시행 준비", "재생 알루미늄의 배출량", "시멘트 업계의 대응", "비료 수입업자의 신고"])])
        self.assertEqual([one[0][1] for one in picked], ["westminster", "extrusion", "cement", "granules"])


if __name__ == "__main__":
    unittest.main()
