"""첫 화면의 '주요 소식'에 놓을 소식과 사진을 고르는 셈(site/js/home/stories.js)."""
import json
import shutil
import subprocess
import unittest

SCRIPT = r"""
import { arrange, pictures } from './site/js/home/stories.js';
const rows = ['a', 'b', 'c', 'd', 'e'].map((id) => ({ id }));
const brief = ({ main, others, shown }) => ({ main: main && main.id, others: others.map((one) => one.id), shown: [...shown] });
const items = [
  { id: '1', title: '정부 합동 설명회 개최', topic: 'korea' }, { id: '2', title: 'EU 집행위원회 안내문 게시', topic: 'law' },
  { id: '3', title: '영국 CBAM 요율 공표', topic: 'abroad', thumb: { file: 'uk.webp' } }, { id: '4', title: '내용이 다른 공지', topic: 'law', thumb: { file: 'x.webp' } },
];
const found = pictures(items);
console.log(JSON.stringify({
  second: brief(arrange(rows, new Map([['b', 'x'], ['c', 'x'], ['d', 'y']]), 3)),
  none: brief(arrange(rows, new Map(), 2)),
  late: brief(arrange(rows, new Map([['e', 'x']]), 4)),
  empty: brief(arrange([], new Map(), 5)),
  photos: items.map((item) => found.get(item.id)),
}));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면의 셈은 시험하지 않는다")
class StoriesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr[-1500:])
        cls.seen = json.loads(done.stdout)

    def test_the_large_place_goes_to_the_first_story_with_a_photo(self):
        self.assertEqual(self.seen["second"], {"main": "b", "others": ["a", "c", "d"], "shown": [["b", "x"], ["d", "y"]]})   # 같은 사진은 되풀이하지 않는다

    def test_without_photos_nearby_the_order_is_kept(self):
        self.assertEqual(self.seen["none"], {"main": "a", "others": ["b", "c"], "shown": []})
        self.assertEqual((self.seen["late"]["main"], self.seen["late"]["shown"]), ("a", [["e", "x"]]))
        self.assertEqual(self.seen["empty"], {"main": None, "others": [], "shown": []})

    def test_only_related_photos_are_used(self):
        """설명회에는 강의실 같은 사진이, 영국 소식에는 영국 의회가 놓이고, 맞는 사진이 없는 소식에는 원문 그림이 있어도 아무것도 놓지 않는다."""
        briefing, notice, britain, other = self.seen["photos"]
        self.assertIn(briefing, ("lecture", "auditorium", "notes"))
        self.assertEqual((notice, britain, other), ("", "westminster", ""))


if __name__ == "__main__":
    unittest.main()
