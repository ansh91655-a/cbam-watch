"""기업 활용 자료 화면의 셈: 표지 그림의 종류(site/js/toolkit/kinds.js), 달력 꼴(issues.js). 규제 화면의 업무별 나누기(site/js/views/rules/areas.js)는 화면 점검이 본다."""
import json
import pathlib
import shutil
import subprocess
import unittest

from tools.publish import toolkit

SCRIPT = r"""
import { kindOf } from './site/js/toolkit/kinds.js';
import { byHeld, byMonth } from './site/js/toolkit/issues.js';
const kind = (use, title, name) => { const { form, name: word } = kindOf({ use, title, name }); return [form, word]; };
const issue = (number, year, month) => ({ title: `월간 CBAM 동향(${number}호, ${year}년 ${month}월)` });
const { years, others } = byMonth([issue(37, 2026, 11), issue(26, 2025, 12), { title: '특별호' }, issue(1, 2026, 13)]);
const held = byHeld([{ id: 'new', published: '2026-07-20' }, { id: 'old', published: '2026-07-01' }, { id: 'day', published: '2026-09-28', until: '2026-10-14' }, { id: 'last', published: '2025-07-01' }], 2026);
console.log(JSON.stringify({
  kinds: [kind('manual', 'EU CBAM 실무 매뉴얼'), kind('manual', '긴 제목', '배출량 산정 핸드북 3권'), kind('form', '기본값 엑셀 파일'), kind('slides', '설명회 발표자료'), kind('slides', '웨비나 녹화본'),
    kind('support', '참여기업 모집 공고 매뉴얼'), kind('support', '찾아가는 헬프데스크'), kind('lawko', '이행규정 분석'), kind('lawko', '이행규정 번역본'), kind('manual', '이름 없는 자료'), kind('new', '이름 없는 자료')],
  years: years.map(({ year, months }) => [year, months.length, months.map((cell) => (cell ? cell.number : 0)).filter(Boolean)]), others: others.length,
  held: held.map((rows) => rows.map((item) => item.id)),
}));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면의 셈은 시험하지 않는다")
class ViewTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr[-1500:])
        cls.seen = json.loads(done.stdout)

    def test_the_cover_follows_words_in_the_title(self):
        self.assertEqual(self.seen["kinds"], [["book", "매뉴얼"], ["book", "핸드북"], ["sheet", "엑셀"], ["slides", "발표자료"], ["video", "웨비나"],
                                              ["notice", "모집 공고"], ["notice", "안내"], ["book", "분석 자료"], ["law", "국문 번역"], ["book", "안내서"], ["notice", "자료"]])

    def test_issues_take_the_place_of_their_month(self):
        self.assertEqual(self.seen["years"], [[2026, 12, [37]], [2025, 12, [26]]])
        self.assertEqual(self.seen["others"], 2)   # 호수를 읽지 못한 것과 없는 달은 따로 남긴다

    def test_meetings_go_to_the_month_they_were_held(self):
        held = self.seen["held"]
        self.assertEqual(len(held), 12)
        self.assertEqual((held[6], held[8], held[9]), (["old", "new"], [], ["day"]))   # 여는 날이 적혀 있으면 그 달에, 같은 달에서는 먼저 것부터


class PathTest(unittest.TestCase):
    STEP = {"code": "target", "name": "대상 확인", "about": "…", "photo": "yard", "links": [{"text": "품목 코드 조회", "href": "#cn"}, {"text": "연계표", "item": "a"}]}

    def test_the_published_path_is_sound(self):
        book = toolkit.load()
        items = json.loads(pathlib.Path("data/items.json").read_text(encoding="utf-8"))["items"]
        self.assertEqual(toolkit.path_problems(book["path"], {item["id"] for item in items}), [])
        self.assertEqual(len(book["path"]), 5)
        self.assertEqual(toolkit.public(book)["path"], book["path"])

    def test_wrong_links_and_photos_are_reported(self):
        self.assertEqual(toolkit.path_problems([self.STEP], {"a"}), [])
        self.assertEqual([what for _, what in toolkit.path_problems([self.STEP], {"b"})], ["없는 소식: a"])
        self.assertEqual([what for _, what in toolkit.path_problems([{**self.STEP, "photo": "none"}], {"a"})], ["없는 사진: none"])
        self.assertEqual(len(toolkit.path_problems([{**self.STEP, "links": [{"text": "밖", "href": "https://example.com"}, {"text": "둘 다", "href": "#cn", "item": "a"}, {"text": "", "href": "#cn"}]}], {"a"})), 3)
        self.assertEqual([what for _, what in toolkit.path_problems([{**self.STEP, "about": ""}], {"a"})], ["빈 값"])


if __name__ == "__main__":
    unittest.main()
