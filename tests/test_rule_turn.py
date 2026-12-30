"""날짜가 정해진 시행을 미리 적어 두고 그날 단계가 바뀌게 하는 것(tools/publish/rule_turn.py, site/js/rules/turn.js)."""
import json
import pathlib
import shutil
import subprocess
import unittest

from tools.publish import glance, regulations, rule_turn

STATUS = "2027년 1월 1일에 적용됩니다."


def rule(**more):
    body = {"id": "one", "at": 2, "stage": "적용 예정", "tone": "soon", "status": STATUS, "next": "적용이 시작됩니다.", "nextDate": "2027-01-01",
            "timeline": [{"date": "2026-12-29", "text": "관보에 게재되었습니다."}],
            "turn": {"date": "2027-01-01", "seen": glance.key_of(STATUS),
                     "set": {"at": 3, "stage": "시행 중", "tone": "live", "status": "2027년 1월 1일부터 적용되고 있습니다.", "next": "", "nextDate": ""},
                     "event": {"date": "2027-01-01", "text": "적용되기 시작했습니다."}}}
    return {**body, **more}


class TurnTest(unittest.TestCase):
    def test_the_rule_changes_on_the_day_and_not_before(self):
        one = rule()
        self.assertIs(rule_turn.on(one, "2026-12-31"), one)
        after = rule_turn.on(one, "2027-01-01")
        self.assertEqual((after["at"], after["stage"], after["status"]), (3, "시행 중", "2027년 1월 1일부터 적용되고 있습니다."))
        self.assertNotIn("next", after)       # 빈 글은 그 값을 지운다
        self.assertNotIn("nextDate", after)
        self.assertNotIn("turn", after)
        self.assertEqual([row["date"] for row in after["timeline"]], ["2026-12-29", "2027-01-01"])
        self.assertEqual(one["stage"], "적용 예정")   # 받은 규제는 그대로다

    def test_a_status_written_later_is_not_overwritten(self):
        one = rule(status="그 뒤에 새로 고친 글입니다.")
        self.assertTrue(rule_turn.overtaken(one))
        after = rule_turn.on(one, "2027-01-01")
        self.assertEqual((after["stage"], after["status"]), ("시행 중", "그 뒤에 새로 고친 글입니다."))

    def test_the_event_is_not_written_twice(self):
        one = rule()
        one["timeline"].append(dict(one["turn"]["event"]))
        self.assertEqual(len(rule_turn.on(one, "2027-01-02")["timeline"]), 2)

    def test_editing_after_the_day_writes_the_change_down_first(self):
        early, late = rule(), rule()
        self.assertFalse(rule_turn.settle(early, "2026-12-31"))
        self.assertTrue(rule_turn.settle(late, "2027-01-01"))
        self.assertNotIn("turn", late)
        self.assertEqual(late["stage"], "시행 중")

    def test_a_broken_turn_is_told(self):
        for spoiled, told in (({"date": "내년"}, "날짜"), ({"set": {"at": 3}}, "stage"), ({"set": {**rule()["turn"]["set"], "name": "다른 이름"}}, "바꿀 수 없는 값"),
                              ({"event": {"date": "2026-01-01", "text": ""}}, "그날의 일")):
            found = rule_turn.problems(rule(turn={**rule()["turn"], **spoiled}))
            self.assertTrue(any(told in line for line in found), (spoiled, found))
        self.assertEqual(rule_turn.problems(rule()), [])


class RepositoryTest(unittest.TestCase):
    BODY = json.loads(pathlib.Path("data/regulations.json").read_text(encoding="utf-8"))

    def test_the_stored_rules_pass_the_checks_on_both_sides_of_the_day(self):
        for one in self.BODY["regulations"]:
            if not one.get("turn"):
                continue
            self.assertFalse(rule_turn.overtaken(one), one["id"])
            self.assertEqual(rule_turn.problems(one), [])

    @unittest.skipUnless(shutil.which("node"), "node가 없는 환경에서는 화면 코드를 시험하지 않는다")
    def test_the_screen_shows_the_same_rule_as_a_site_built_on_that_day(self):
        """전날 만든 사이트를 그날 열었을 때와, 그날 만든 사이트의 규제가 같아야 한다."""
        turning = [one for one in self.BODY["regulations"] if one.get("turn")]
        if not turning:
            self.skipTest("미리 적어 둔 시행이 없음")
        day = max(one["turn"]["date"] for one in turning)
        before = regulations.public(self.BODY, [], {}, "2000-01-01")
        after = regulations.public(rule_turn.book_on(self.BODY, day), [], {}, day)
        script = """import('./site/js/rules/turn.js').then((m) => {
          let text = ''; process.stdin.on('data', (piece) => { text += piece; }).on('end', () => {
            const [body, day] = JSON.parse(text);
            console.log(JSON.stringify([m.bookOn(body, '2000-01-01').regulations, m.bookOn(body, day).regulations])); }); });"""
        done = subprocess.run(["node", "-e", script], input=json.dumps([before, day]), capture_output=True, text=True, check=True)
        early, late = json.loads(done.stdout)
        self.assertEqual(early, before["regulations"])
        self.assertEqual(late, after["regulations"])


if __name__ == "__main__":
    unittest.main()
