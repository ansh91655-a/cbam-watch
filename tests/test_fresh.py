"""'출처 확인'과 '내용 변경': 내용이 바뀐 날을 게시 자료에서 찾는 것(tools/publish/changed.py)과 화면에 적는 글(js/ui/fresh.js)."""
import json
import pathlib
import subprocess
import tempfile
import unittest

from tools.publish import changed

SCRIPT = r"""
import { freshness, STALE_DAYS } from './site/js/ui/fresh.js';
import { today } from './site/js/ui/format.js';
const back = (days) => new Date(Date.parse(`${today()}T00:00:00Z`) - days * 86400000).toISOString().slice(0, 10);
console.log(JSON.stringify({
  day: back(0), old: back(STALE_DAYS + 1),
  ok: freshness({ lastCollected: `${back(0)}T07:06:42+09:00`, builtAt: `${back(0)}T09:00:00+09:00`, changedOn: '2026-12-24' }),
  edge: freshness({ lastCollected: `${back(STALE_DAYS)}T07:06:42+09:00`, changedOn: '' }).state,
  stale: freshness({ lastCollected: `${back(STALE_DAYS + 1)}T07:06:42+09:00`, builtAt: `${back(0)}T09:00:00+09:00`, changedOn: '2026-12-24' }),
  none: freshness({}),
  views: ['', 'home', 'rules', 'news', undefined].map((view) => freshness({ lastCollected: `${back(0)}T07:06:42+09:00`, changedOn: '2026-12-24', dates: { rules: '2026-12-20' } }, view).text.split(' · ')[1] || ''),
}));
"""


class ChangedTest(unittest.TestCase):
    def write(self, **files):
        folder = pathlib.Path(tempfile.mkdtemp())
        for name, body in files.items():
            (folder / f"{name}.json").write_text(json.dumps(body), encoding="utf-8")
        return folder

    def test_the_latest_written_day_wins(self):
        folder = self.write(items={"builtAt": "2026-12-20T08:00:00+09:00", "items": [{"listed": "2026-12-20"}, {"listed": "2026-11-10", "revised": "2026-12-22"}]},
                            duties={"asOf": "2026-12-21"}, prices={"updated": "2026-12-23T03:00:00+09:00"})
        self.assertEqual(changed.last(folder, "2026-12-25"), "2026-12-23")

    def test_weekly_digests_and_translations_count_too(self):
        folder = self.write(items={"items": [{"listed": "2026-12-20"}]}, digests={"digests": [{"writtenAt": "2026-12-22T16:10:05+09:00"}]})
        self.assertEqual(changed.last(folder, "2026-12-25"), "2026-12-22")
        (folder / "laws-ko").mkdir()
        (folder / "laws-ko" / "32025R0486.json").write_text(json.dumps({"updated": "2026-12-24"}), encoding="utf-8")
        self.assertEqual(changed.last(folder, "2026-12-25"), "2026-12-24")

    def test_a_day_after_today_is_not_used(self):
        folder = self.write(items={"items": [{"listed": "2026-12-20"}]}, duties={"asOf": "2027-12-21"})
        self.assertEqual(changed.last(folder, "2026-12-25"), "2026-12-20")

    def test_nothing_written_gives_an_empty_text(self):
        self.assertEqual(changed.last(self.write(), "2026-12-25"), "")

    def test_each_view_has_the_day_of_its_book(self):
        folder = self.write(regulations={"asOf": "2026-12-20"}, countries={"updated": "2026-12-22T03:00:00+09:00"}, calc={"asOf": "2027-01-05"}, cn={})
        self.assertEqual(changed.by_view(folder, "2026-12-25"), {"rules": "2026-12-20", "procedure": "2026-12-20", "countries": "2026-12-22"})   # 오늘보다 뒤이거나 적히지 않은 날은 싣지 않는다
        routes = pathlib.Path("site/js/router.js").read_text(encoding="utf-8")
        for view, names in changed.VIEWS.items():
            self.assertIn(f'"{view}"', routes)
            self.assertLessEqual(set(names), set(changed.BOOKS), view)

    def test_the_real_books_all_exist_and_carry_a_day(self):
        for name in changed.BOOKS:
            book = json.loads(pathlib.Path("data", name).read_text(encoding="utf-8"))
            self.assertTrue(book.get("asOf") or book.get("updated"), name)


class FreshTextTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seen = json.loads(subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True, check=True).stdout)

    def test_two_facts_are_told_apart(self):
        self.assertEqual(self.seen["ok"], {"state": "ok", "text": f"출처 확인 {self.seen['day']} 07:06 · 내용 변경 2026-12-24"})
        self.assertEqual(self.seen["edge"], "ok")

    def test_an_old_check_is_told_even_if_the_site_was_just_built(self):
        self.assertEqual(self.seen["stale"]["state"], "stale")
        self.assertTrue(self.seen["stale"]["text"].startswith(f"출처 확인 {self.seen['old']} 07:06 · 내용 변경 2026-12-24. 6일 동안"))

    def test_each_menu_tells_its_own_day(self):
        self.assertEqual(self.seen["views"], ["내용 변경 2026-12-24", "내용 변경 2026-12-24", "자료 기준일 2026-12-20", "", "내용 변경 2026-12-24"])   # 바닥글과 첫 화면만 사이트 전체의 날

    def test_no_data_is_told(self):
        self.assertEqual(self.seen["none"]["state"], "bad")


if __name__ == "__main__":
    unittest.main()
