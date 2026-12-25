"""기업 활용 자료: 소식에 묶음을 붙이는 규칙(tools/publish/toolkit.py), 실제 자료(data/toolkit.json, data/items.json), 화면의 차례(site/js/toolkit/shelf.js)와 설명(entry.js),
초안에 적힌 값을 게시할 때 보는 것(tools/publish/add_items.py)."""
import json
import pathlib
import shutil
import subprocess
import unittest

from tools.publish import add_items, toolkit

BOOK = {
    "uses": [{"code": "support", "name": "지원사업", "about": "…"}, {"code": "manual", "name": "매뉴얼", "about": "…"}, {"code": "monthly", "name": "월간 동향", "about": "…"}],
    "origins": [{"name": "영국", "codes": ["uk-", "hmrc-cbam"]}, {"name": "EU", "codes": ["ec-"]}],
    "makers": [{"name": "한국환경공단", "codes": ["keco-cbam"]}],
    "first": ["b"],
    "sources": ["keco-cbam"],
    "rules": [{"use": "monthly", "match": "월간"}, {"use": "manual", "match": "매뉴얼|해설서"}],
    "series": [{"code": "monthly", "match": "월간"}],
}

SCRIPT = r"""
import { byOrigin, isAside, isTool, lately, shelve, shelves, standing } from './site/js/toolkit/shelf.js';
import { readFileSync } from 'node:fs';
const today = '2026-12-22';
const row = (id, published, more = {}) => ({ id, published, use: 'manual', origin: '국내', title: id, ...more });
const ids = (rows) => rows.map(({ item, label }) => [item.id, label]);
const picked = shelve([
  row('ko-old', '2026-01-05'), row('eu', '2026-12-01', { origin: 'EU' }), row('ko-new', '2026-10-06'), row('uk', '2026-12-18', { origin: '영국' }),
  row('book-4', '2025-11-07', { series: 'book' }), row('book-5', '2026-02-04', { series: 'book' }), row('gone', '2025-05-14', { past: true }), row('first', '2026-02-01', { origin: 'EU', rank: 1 }),
], today);
const notice = (id, published, more = {}) => row(id, published, { use: 'support', ...more });
const notices = [notice('infra-3', '2026-10-02', { series: 'infra', untilNote: '예산 소진 시까지' }), notice('infra-2', '2026-08-26', { series: 'infra' }), notice('desk', '2026-07-09'), notice('shut', '2026-03-27', { past: true }), notice('due', '2026-04-06', { until: '2026-05-14' }), notice('older', '2025-12-18')];
const last = (rows, day) => ids(lately({ use: { code: 'support' }, ...shelve(rows, day) }, day));
const state = (item) => { const { past, label } = standing(item, today); return [past, label]; };
console.log(JSON.stringify({
  now: ids(picked.now), past: ids(picked.past),
  states: {
    open: state({ use: 'support', published: '2026-10-02', untilNote: '예산 소진 시까지' }), dated: state({ use: 'support', published: '2026-12-01', until: '2027-01-15' }),
    lastDay: state({ use: 'support', published: '2026-12-01', until: today }), closed: state({ use: 'support', published: '2026-04-06', until: '2026-05-14' }), lastYear: state({ use: 'support', published: '2025-12-18' }),
    coming: state({ use: 'training', published: '2026-12-10', until: '2027-01-08' }), held: state({ use: 'training', published: '2026-10-14', until: '2026-10-28' }), quiet: state({ use: 'training', published: '2026-07-15' }),
    slides: state({ use: 'slides', published: '2026-01-20' }), oldSlides: state({ use: 'slides', published: '2025-10-20' }), form: state({ use: 'form', published: '' }),
  },
  shelves: shelves([row('a', '2026-01-01'), row('b', '2026-01-02', { use: 'form' }), row('c', '2026-01-03', { withdrawn: true }), { id: 'news', title: '소식' }], [{ code: 'form' }, { code: 'support' }, { code: 'manual' }], today).map((shelf) => [shelf.use.code, shelf.size]),
  lately: [last(notices, today), last(notices, '2027-01-01'), last([...notices, notice('new', '2027-01-20')], '2027-02-01'), ids(lately({ use: { code: 'slides' }, ...shelve(notices, '2027-01-01') }, '2027-01-01'))],
  origins: byOrigin(picked.now).map((part) => [part.origin, part.rows.length]),
  kinds: [isTool(row('a', '')), isTool({ id: 'n' }), isAside({ aside: true }), isAside({ aside: true, withdrawn: true }), isAside(null)],
}));
"""

GIST = r"""
import { readFileSync, writeFileSync } from 'node:fs';
const code = readFileSync('site/js/toolkit/entry.js', 'utf8').replace(/^import .*$/gm, '').replace(/^export /gm, '');
const gist = new Function(`${code}; return gist;`)();
const long = '첫 문장은 EU 규정 2025/2083의 1.5배를 다룹니다. ' + '둘째 문장은 매우 길게 이어지는 설명으로 화면에 다 싣기에는 많은 글자를 차지하는 문장이라서 뒤에서 끊어야 하는 문장입니다. '.repeat(2);
console.log(JSON.stringify([gist({ about: '적어 둔 설명입니다.', summary: '요약입니다.' }), gist({ brief: true, summary: '게시된 안내입니다.' }), gist({}), gist({ summary: '하나입니다. 둘입니다.' }), gist({ summary: long })]));
"""


def node(script):
    done = subprocess.run(["node", "--input-type=module", "-e", script], capture_output=True, text=True)
    if done.returncode:
        raise AssertionError(done.stderr[-1500:])
    return json.loads(done.stdout)


class RuleTest(unittest.TestCase):
    def test_the_first_matching_rule_names_the_shelf(self):
        item = {"id": "a", "sourceCode": "keco-cbam", "title": "월간 CBAM 동향과 매뉴얼"}
        self.assertEqual(toolkit.use_of(item, BOOK), "monthly")                          # 규칙은 적은 차례대로 견준다
        self.assertEqual(toolkit.use_of({**item, "use": "support"}, BOOK), "support")     # 소식에 적힌 값이 앞선다
        self.assertEqual(toolkit.use_of({**item, "use": ""}, BOOK), "")                   # 빈 값을 적으면 묶음에 넣지 않는다
        self.assertEqual(toolkit.use_of({**item, "sourceCode": "motir"}, BOOK), "")       # 규칙은 적어 둔 출처에만 쓴다

    def test_the_site_gets_what_the_screens_need(self):
        rows = toolkit.attach([
            {"id": "a", "sourceCode": "keco-cbam", "title": "월간 CBAM 동향", "summary": "요약"},
            {"id": "b", "sourceCode": "keco-cbam", "title": "업무 매뉴얼", "brief": True},
            {"id": "c", "sourceCode": "uk-govuk", "title": "Guide", "use": "manual"},
            {"id": "d", "sourceCode": "motir", "title": "보도자료", "brief": True},
            {"id": "e", "sourceCode": "keco-cbam", "title": "업무 매뉴얼", "use": "manual", "withdrawn": True},
        ], BOOK)
        seen = {row["id"]: {key: row.get(key) for key in ("use", "origin", "maker", "series", "aside", "rank") if key in row} for row in rows}
        self.assertEqual(seen["a"], {"use": "monthly", "origin": "국내", "maker": "한국환경공단", "series": "monthly", "aside": True})   # 월간 동향은 요약이 있어도 소식 목록에서 뺀다
        self.assertEqual(seen["b"], {"use": "manual", "origin": "국내", "maker": "한국환경공단", "aside": True, "rank": 1})
        self.assertEqual(seen["c"], {"use": "manual", "origin": "영국"})                    # 요약이 있는 소식은 소식 목록에도 남는다
        self.assertEqual(seen["d"], {})
        self.assertEqual(seen["e"], {})                                                     # 내린 소식은 자료로 보이지 않는다

    def test_wrong_values_are_reported(self):
        self.assertEqual(toolkit.item_problems({"use": "manual", "until": "2027-01-15", "untilNote": "예산 소진 시까지", "about": "설명입니다."}, {"manual"}), [])
        self.assertEqual(len(toolkit.item_problems({"use": "none", "until": "1월 15일", "untilNote": "가" * 25, "about": "가" * 121, "name": "가" * 61}, {"manual"})), 5)
        self.assertTrue(toolkit.problems({"uses": []}))
        self.assertIn(("first", "없는 소식: b"), toolkit.problems(BOOK, [{"id": "a"}]))
        bad = {**BOOK, "first": [], "rules": [{"use": "gone", "match": "("}], "contacts": [{"name": "창구", "org": "기관", "about": "…", "link": "http://x", "checkedAt": "2026-12-22", "phone": "전화"}]}
        self.assertEqual(len(toolkit.problems(bad)), 4)                                      # 정규식, 없는 묶음, 주소의 꼴, 전화번호의 꼴

    def test_drafts_keep_only_values_found_in_the_source(self):
        source = "신청 기간은 2027년 1월 15일까지이며 기업당 최대 5천만원을 지원합니다."
        item = {"use": "support", "until": "2027-01-15", "about": "기업당 최대 9천만원을 지원합니다.", "name": "지원사업 공고", "series": "infra"}
        kept, dropped = add_items.toolkit_fields(item, source, {"support"})
        self.assertEqual(kept, {"use": "support", "until": "2027-01-15", "name": "지원사업 공고", "series": "infra"})
        self.assertEqual(len(dropped), 1)
        self.assertTrue(dropped[0].startswith("about: 원문에서 찾지 못함"))
        self.assertEqual(add_items.toolkit_fields({"use": "none"}, None, {"support"}), ({}, ["use가 묶음에 없음: none"]))


class PublishedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.book = toolkit.load()
        cls.items = json.loads(pathlib.Path("data/items.json").read_text(encoding="utf-8"))["items"]
        cls.rows = toolkit.attach(cls.items, cls.book)

    def test_the_published_toolkit_is_sound(self):
        self.assertEqual(toolkit.problems(self.book, self.items), [])
        filled = {row["use"] for row in self.rows if row.get("use")}
        self.assertEqual(filled, {use["code"] for use in self.book["uses"]})                 # 빈 묶음이 없다
        self.assertTrue(any(row.get("phone") for row in self.book["contacts"]))

    def test_every_one_line_notice_of_the_help_desks_has_a_shelf(self):
        lost = [row["id"] for row in self.rows if row.get("brief") and not row.get("use") and row.get("sourceCode") in self.book["sources"]]
        self.assertEqual(lost, [])                                                           # 묶음이 없는 한 줄 소식은 소식 목록에 이름만 남는다

    def test_paid_sources_are_not_offered_as_tools(self):
        registry = json.loads(pathlib.Path("sources/registry.json").read_text(encoding="utf-8"))["sources"]
        hidden = {source["code"] for source in registry if source.get("listed", True) is False}
        self.assertFalse([row["id"] for row in self.rows if row.get("use") and row.get("sourceCode") in hidden])


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면의 차례는 시험하지 않는다")
class ShelfTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seen = node(SCRIPT)

    def test_current_material_comes_first_and_older_editions_are_folded(self):
        # 먼저 놓을 자료 → 국내, EU, 영국의 차례 → 새것부터
        self.assertEqual(self.seen["now"], [["first", ""], ["ko-new", ""], ["book-5", ""], ["ko-old", ""], ["eu", ""], ["uk", ""]])
        self.assertEqual(self.seen["past"], [["book-4", "이전 판"], ["gone", "지난 자료"]])
        self.assertEqual(self.seen["origins"], [["국내", 3], ["EU", 2], ["영국", 1]])

    def test_the_state_follows_the_date(self):
        states = self.seen["states"]
        self.assertEqual(states["open"], [False, "예산 소진 시까지"])
        self.assertEqual(states["dated"], [False, "1월 15일까지"])
        self.assertEqual(states["lastDay"], [False, "12월 22일까지"])                         # 마감일 당일은 아직 열려 있다
        self.assertEqual(states["closed"], [True, "마감"])
        self.assertEqual(states["lastYear"], [True, "지난 공고"])                             # 지원사업은 올해 공고만 지금 것으로 본다. 끝났는지는 모르므로 마감이라 하지 않는다
        self.assertEqual(states["coming"], [False, "1월 8일 개최"])
        self.assertEqual(states["held"], [True, "종료"])
        self.assertEqual(states["quiet"], [True, "종료"])
        self.assertEqual(states["slides"], [False, ""])
        self.assertEqual(states["oldSlides"], [True, "지난 자료"])
        self.assertEqual(states["form"], [False, ""])

    def test_last_years_notices_fill_the_shelf_until_a_new_one_comes(self):
        before, newyear, renewed, other = self.seen["lately"]
        self.assertEqual(before, [])                                                         # 올해 공고가 있으면 그것만 보인다
        self.assertEqual(newyear, [["infra-3", "지난 공고"], ["desk", "지난 공고"]])            # 같은 사업은 가장 새것만, 마감된 것과 더 오래된 것은 뺀다
        self.assertEqual(renewed, [])
        self.assertEqual(other, [])

    def test_shelves_follow_the_book_and_skip_the_empty_ones(self):
        self.assertEqual(self.seen["shelves"], [["form", 1], ["manual", 1]])
        self.assertEqual(self.seen["kinds"], [True, False, True, False, False])

    def test_the_description_ends_at_a_sentence(self):
        about, brief, none, short, long = node(GIST)
        self.assertEqual((about, brief, none, short), ("적어 둔 설명입니다.", "", "", "하나입니다. 둘입니다."))
        self.assertTrue(long.startswith("첫 문장은 EU 규정 2025/2083의 1.5배를 다룹니다."))      # 수의 점에서 끊지 않는다
        self.assertTrue(long.endswith("문장입니다."))
        self.assertLessEqual(len(long), 130)
