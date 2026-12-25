"""첫 화면의 큰 머리에서 넘어가는 네 장면에 적을 것을 고르는 셈(site/js/home/scenes.js)."""
import json
import shutil
import subprocess
import unittest

SCRIPT = r"""
import { scenesOf } from './site/js/home/scenes.js';
const todayIso = '2026-12-26';
const dateOf = (item) => item.published || item.listed;
const book = { unit: '유로', prices: [{ label: '2026년 2분기', value: 70.1 }, { label: '2026년 3분기', value: 75.36 }], upcoming: [{ label: '2025년 4분기', published: '2026-12-25' }, { label: '2027년 4분기' }, { label: '2026년 4분기', published: '2027-01-04' }] };
const rules = [
  { id: 'done', group: 'eu-pending', tone: 'adopted', name: '끝난 것', stage: '채택', timeline: [] }, { id: 'uk', group: 'uk', tone: 'progress', name: '영국', stage: '심의', timeline: [] },
  { id: 'bill', group: 'eu-pending', tone: 'progress', name: '개정안', stage: '의회 표결 대기', timeline: [{ date: '2026-12-10', text: '승인' }] },
];
const events = [
  { date: '2027-06-30', kind: '행사', title: '신고서 제출 설명회' }, { date: '2027-09-30', kind: '기한', title: '첫 CBAM 신고서 제출' }, { date: '2027-03-31', kind: '기한', title: '분기 신고서 제출', minor: true },
  { date: '2026-05-31', kind: '기한', title: '지난 신고서 제출' }, { date: '2028-09-30', kind: '기한', title: '둘째 CBAM 신고서 제출' },
];
const lead = { id: '7', title: '주요 소식의 제목', published: '2026-12-22' };
console.log(JSON.stringify({
  all: scenesOf({ lead, dateOf, book, rules, events, todayIso }),
  few: scenesOf({ lead: null, dateOf, book: { prices: [] }, rules: [], events: [], todayIso }),
  listed: scenesOf({ lead: { id: '8', title: '날짜 없는 문서', published: '', listed: '2026-12-07' }, dateOf, book: {}, rules: [], events: [], todayIso })[0].when,
  one: scenesOf({ lead: null, dateOf, book: { prices: [{ label: '1', value: 70 }] }, rules, events: [], todayIso }).map((scene) => [scene.key, scene.note]),
}));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면의 셈은 시험하지 않는다")
class ScenesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr[-1500:])
        cls.seen = json.loads(done.stdout)
        cls.scenes = {scene["key"]: scene for scene in cls.seen["all"]}

    def test_the_four_scenes_come_in_order(self):
        self.assertEqual([(scene["key"], scene["name"]) for scene in self.seen["all"]], [("news", "주요 소식"), ("price", "인증서 가격"), ("law", "입법 진행"), ("filing", "신고 기한")])
        self.assertEqual([scene["href"] for scene in self.seen["all"]], ["#item-7", "#price", "#rules-bill", "#roadmap"])

    def test_a_listing_date_is_called_so(self):
        """원문에 날짜가 없는 소식은 이 사이트에 실은 날을 적고 '수록'이라고 밝힌다."""
        self.assertEqual(self.scenes["news"]["when"], "2026년 12월 22일(화)")
        self.assertEqual(self.seen["listed"], "2026년 12월 7일(월) 수록")

    def test_the_price_scene_says_the_change_and_the_next_date(self):
        self.assertIn("75.36", self.scenes["price"]["title"])
        self.assertIn("5.26", self.scenes["price"]["note"])
        self.assertIn("2027년 1월 4일", self.scenes["price"]["note"])   # 게시일이 정해진 첫 분기. 지난 날짜는 다음 게시가 아니다

    def test_the_law_scene_takes_a_bill_still_in_progress(self):
        """사진이 유럽의회이므로 영국의 규제나 이미 채택된 것은 놓지 않는다."""
        self.assertEqual(self.scenes["law"]["title"], "개정안")

    def test_the_filing_scene_counts_to_the_next_declaration(self):
        self.assertEqual((self.scenes["filing"]["title"], self.scenes["filing"]["note"]), ("첫 CBAM 신고서 제출", "2027년 9월 30일(목)"))

    def test_a_scene_without_data_is_left_out(self):
        self.assertEqual(self.seen["few"], [])
        self.assertEqual([key for key, _ in self.seen["one"]], ["price", "law"])
        self.assertEqual(self.seen["one"][0][1], "")


if __name__ == "__main__":
    unittest.main()
