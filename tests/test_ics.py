"""달력 파일 만들기(site/js/calendar/ics.js)를 확인한다. 달력 프로그램이 까다롭게 보는 꼴(줄의 길이, 줄 끝, 글자의 표시)을 본다."""
import json
import shutil
import subprocess
import unittest

EVENTS = [
    {"id": "eu-first-declaration", "date": "2027-09-30", "title": "첫 CBAM 신고서 제출과 인증서 제출", "text": "2026년 수입분에 대한 CBAM 신고서를 CBAM 등록부로 내고, 신고한 내재배출량에 해당하는 인증서를 제출합니다; 그 뒤로도 매년 9월 30일이 기한입니다.\n근거: CBAM 규정 제6조(1)", "url": "https://example.org/s/calendar.html#2027.eu-first-declaration"},
    {"id": "year-end", "date": "2027-12-31", "title": "분기말", "text": ""},
    {"id": "month-only", "date": "2027-02", "title": "달만 적힌 일정"},
]
SCRIPT = """
const { icsText, nextDay, fold, trigger } = await import('./site/js/calendar/ics.js');
const events = %s;
console.log(JSON.stringify({ text: icsText(events, { name: 'CBAM 일정', now: new Date('2026-12-23T01:02:03Z'), remind: 7 }), quiet: icsText(events.slice(0, 1), { now: new Date('2026-12-23T01:02:03Z') }),
  days: ['2027-12-31', '2028-02-28', '2027-02-28'].map(nextDay), folded: fold('가'.repeat(60)), triggers: [1, 7, 30].map(trigger) }));
"""


def unfold(text):
    return text.replace("\r\n ", "")


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면의 셈은 시험하지 않는다")
class IcsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT % json.dumps(EVENTS, ensure_ascii=False)], capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr[-1500:])
        cls.seen = json.loads(done.stdout)

    def test_lines_end_and_fold_as_the_standard_says(self):
        text = self.seen["text"]
        self.assertTrue(text.endswith("END:VCALENDAR\r\n"))
        self.assertNotIn("\n", text.replace("\r\n", ""))
        for line in text.split("\r\n"):
            self.assertLessEqual(len(line.encode("utf-8")), 75, line)
        self.assertEqual(self.seen["folded"].replace("\r\n ", ""), "가" * 60)

    def test_each_dated_event_is_an_all_day_event(self):
        text = unfold(self.seen["text"])
        self.assertEqual(text.count("BEGIN:VEVENT"), 2, "날까지 적히지 않은 일정은 넣지 않는다")
        self.assertEqual(text.count("BEGIN:VEVENT"), text.count("END:VEVENT"))
        for needed in ("DTSTART;VALUE=DATE:20270930", "DTEND;VALUE=DATE:20271001", "DTSTART;VALUE=DATE:20271231", "DTEND;VALUE=DATE:20280101", "DTSTAMP:20261223T010203Z", "UID:eu-first-declaration-20270930@cbam-watch", "TRANSP:TRANSPARENT"):
            self.assertIn(needed, text)
        self.assertEqual(self.seen["days"], ["2028-01-01", "2028-02-29", "2027-03-01"])

    def test_text_is_escaped(self):
        text = unfold(self.seen["text"])
        self.assertIn("등록부로 내고\\, 신고한", text)
        self.assertIn("제출합니다\\; 그 뒤로도", text)
        self.assertIn("기한입니다.\\n근거: CBAM 규정", text)

    def test_reminder_only_when_asked(self):
        # 종일 일정은 0시에 시작하므로, 7일 전 오전 9시는 그보다 6일 15시간 앞이다
        self.assertEqual(unfold(self.seen["text"]).count("TRIGGER:-P6DT15H"), 2)
        self.assertEqual(self.seen["triggers"], ["-PT15H", "-P6DT15H", "-P29DT15H"])
        self.assertNotIn("VALARM", self.seen["quiet"])


if __name__ == "__main__":
    unittest.main()
