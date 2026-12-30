"""상태 점검이 회사 홈페이지의 자료 묶음을 보는 것(tools/run/homepage_health.py)."""
import json
import pathlib
import unittest
from unittest import mock

from tools.common.jsonio import read_json
from tools.publish import homepage, shelf
from tools.publish.homepage import pack
from tools.run import homepage_health

ON, OFF = {"on": True}, {"on": False}
WHOLE = json.dumps({"files": {str(i): {} for i in range(pack.FILES)}})


class HomepageHealthTest(unittest.TestCase):
    def problems(self, shown, choice, told=(), notes=()):
        with mock.patch.object(homepage, "notes", return_value=list(notes)):
            return homepage_health.problems(shown, choice, told)

    def test_nothing_is_said_while_it_is_off_or_whole(self):
        self.assertEqual((self.problems("", OFF), self.problems(WHOLE, ON)), ([], []))

    def test_a_bundle_missing_from_the_deployment_is_reported_every_time(self):
        for shown in ("", "{", json.dumps({"files": {"prices": {}}})):
            found = self.problems(shown, ON)
            self.assertEqual(len(found), 1)
            self.assertIn("배포에 실리지 않음", found[0])

    def test_a_broken_settings_file_and_the_notes_are_reported(self):
        self.assertEqual(self.problems("", OFF, [("설정", "on이 true나 false가 아님")]), ["홈페이지 자료 묶음의 설정: on이 true나 false가 아님"])
        self.assertEqual(self.problems(WHOLE, ON, notes=[("news", "등급을 모르는 출처: x")]), ["홈페이지 자료 묶음: news: 등급을 모르는 출처: x"])

    def test_a_broken_row_in_the_stored_data_is_reported_and_does_not_stop_the_daily_report(self):
        choice = json.loads(pathlib.Path(homepage.SOURCE).read_text(encoding="utf-8")) | ON
        broken = {"data/prices.json": {"prices": [None]}, shelf.REGISTRY: {"sources": [{"name": "번호가 없는 출처"}]}, "data/regulations.json": None}
        for path, body in broken.items():
            with self.subTest(path), mock.patch.object(homepage, "read_json", side_effect=lambda asked, default=None: body if asked == path else read_json(asked, default)):
                found = homepage_health.problems(WHOLE, choice)
            self.assertEqual(len(found), 1)
            self.assertIn("살피지 못함", found[0])

    def test_the_notes_can_be_made_from_the_repository_alone(self):
        # 알릴 것이 있는지는 가리지 않는다. 새 출처가 생길 때마다 시험이 막히면 사이트를 싣지 못한다
        choice = json.loads(pathlib.Path(homepage.SOURCE).read_text(encoding="utf-8"))
        self.assertTrue(all(len(pair) == 2 for pair in homepage.notes(choice)))


if __name__ == "__main__":
    unittest.main()
