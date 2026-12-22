"""바깥 링크 점검(tools/links)과 그 결과를 알리는 것(tools/run/links_health.py)."""
import json
import pathlib
import socket
import tempfile
import unittest
import urllib.error

from tools.links import run, visit
from tools.links.gather import Place, gather
from tools.links.visit import GONE, OPEN, UNSURE
from tools.run import links_health

PAGE = "<html><head><title>{title}</title></head><body><p>{text}</p>{more}</body></html>"


def answer(status=200, reached=None, kind="text/html; charset=utf-8", title="", text="", more=""):
    return lambda url: (status, reached or url, kind, PAGE.format(title=title, text=text, more=more).encode("utf-8"))


def fails(error):
    def load(url):
        raise error
    return load


class GatherTest(unittest.TestCase):
    def test_links_and_quoted_addresses_are_kept_apart(self):
        with tempfile.TemporaryDirectory() as root:
            for path, body in {
                "data/items.json": {"items": [{"id": "a-1", "link": "https://a.kr/x?id=1#top", "summary": "본문 https://b.kr/y 참고"}]},
                "data/cn.json": {"law": {"url": "https://a.kr/x?id=1", "fetched": "https://a.kr/raw"}},
                "data/laws/L1.json": {"id": "L1", "url": "https://law.eu/L1", "parts": [{"id": "art-1", "text": "정의(https://q.eu/Glossary:N_(CN))와 https://www.example.com, https://www.로"}]},
                "data/diffs/d.json": {"url": "https://skipped.eu/a"},
            }.items():
                file = pathlib.Path(root) / path
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(json.dumps(body, ensure_ascii=False), encoding="utf-8")
            found = gather(root)
        self.assertEqual(set(found), {"https://a.kr/x?id=1", "https://law.eu/L1", "https://q.eu/Glossary:N_(CN)"})
        self.assertEqual(found["https://a.kr/x?id=1"], Place(["품목 코드", "소식 a-1"], True))
        self.assertEqual(found["https://q.eu/Glossary:N_(CN)"], Place(["규정 원문 L1 art-1"], False))


class VisitTest(unittest.TestCase):
    def test_judgement(self):
        url = "https://a.kr/board/view?no=1"
        long = "규정의 설명이 이어진다. " * 200
        for load, expected in [
            (answer(text=long), OPEN),
            (answer(status=404), GONE),
            (answer(status=410), GONE),
            (answer(status=403), UNSURE),
            (answer(status=202), UNSURE),
            (answer(status=503), UNSURE),
            (answer(title="Page not found - EC"), GONE),
            (answer(text="요청하신 페이지를 찾을 수 없습니다."), GONE),
            (answer(more="<script>alert('삭제된 게시물입니다.');history.back();</script>"), GONE),
            (answer(text=long, more="<script>if (e) alert('존재하지 않는 게시물');</script>"), OPEN),   # 어느 화면에나 있는 스크립트의 글
            (answer(text=long + "이미 삭제된 조항은 표시하지 않는다."), OPEN),                         # 긴 글의 한 구절
            (answer(reached="https://a.kr/", text=long), GONE),
            (answer(reached="https://a.kr/main.do", text=long), GONE),
            (answer(reached="https://a.kr/board/read?no=1", text=long), OPEN),
            (answer(kind="application/pdf"), OPEN),
            (fails(urllib.error.URLError(socket.gaierror(socket.EAI_NONAME, "없음"))), GONE),
            (fails(urllib.error.URLError(ConnectionResetError())), UNSURE),
            (fails(TimeoutError()), UNSURE),
        ]:
            self.assertEqual(visit.judge(url, load)[0], expected)

    def test_front_page_itself_is_open(self):
        for url in ["https://a.kr/", "https://a.kr/main.do", "https://a.kr/kor"]:
            self.assertEqual(visit.judge(url, answer(reached="https://a.kr/main.do", text="소개 " * 900))[0], OPEN)


class BookTest(unittest.TestCase):
    PLACES = {"https://a.kr/1": Place(["소식 a"], True), "https://b.kr/2": Place(["규정 원문 L1"], False), "https://c.kr/3": Place(["일정"], True)}

    def test_look_respects_robots_and_time(self):
        found = run.look(self.PLACES, 1, visit=lambda url: (OPEN, ""), allowed=lambda url: ("b.kr" not in url, "robots.txt가 자동 읽기를 막음"), pause=0)
        self.assertEqual(found, {"https://a.kr/1": (OPEN, ""), "https://b.kr/2": (UNSURE, "robots.txt가 자동 읽기를 막음"), "https://c.kr/3": (OPEN, "")})
        self.assertEqual(run.look(self.PLACES, -1, visit=lambda url: (OPEN, ""), allowed=lambda url: (True, ""), pause=0), {})

    def test_repeated_misses_are_counted(self):
        first = run.book(self.PLACES, {"https://a.kr/1": (GONE, "404"), "https://b.kr/2": (GONE, "404"), "https://c.kr/3": (UNSURE, "403")}, day="2026-12-23")
        self.assertEqual([(row["url"], row["times"], row["since"]) for row in first["gone"]], [("https://a.kr/1", 1, "2026-12-23"), ("https://b.kr/2", 1, "2026-12-23")])
        self.assertEqual((first["open"], first["left"], first["unsure"]), (0, 0, {"c.kr": {"count": 1, "why": "403"}}))
        # 이번에 알 수 없던 것은 횟수를 그대로 두고, 다시 열린 것은 지운다
        second = run.book(self.PLACES, {"https://a.kr/1": (UNSURE, "시간 초과"), "https://b.kr/2": (OPEN, "")}, first, day="2026-12-30")
        self.assertEqual([(row["url"], row["times"], row["why"]) for row in second["gone"]], [("https://a.kr/1", 1, "404")])
        self.assertEqual(second["left"], 1)
        third = run.book(self.PLACES, {"https://a.kr/1": (GONE, "404")}, second, day="2027-01-06")
        self.assertEqual([(row["times"], row["since"]) for row in third["gone"]], [(2, "2026-12-23")])


class HealthTest(unittest.TestCase):
    def row(self, **more):
        return {"url": "https://a.kr/1", "why": "404", "places": ["소식 a"], "written": True, "since": "2026-12-23", "times": 2, **more}

    def test_only_links_missed_twice_are_told_on_mondays(self):
        book = {"checkedAt": "2027-01-03T03:50:00+09:00", "gone": [self.row(), self.row(url="https://b.kr", times=1), self.row(url="https://c.kr", written=False)]}
        told = links_health.problems("2027-01-04", book)
        self.assertEqual(len(told), 1)
        self.assertIn("https://a.kr/1", told[0])
        self.assertNotIn("b.kr", told[0])
        self.assertNotIn("c.kr", told[0])
        self.assertEqual(links_health.problems("2027-01-05", book), [])            # 화요일
        self.assertEqual(links_health.problems("2027-01-04", {"checkedAt": "2027-01-03T03:50:00+09:00", "gone": []}), [])

    def test_a_check_that_stopped_running_is_told(self):
        self.assertIn("돌지 않음", links_health.problems("2027-01-25", {"checkedAt": "2027-01-03T03:50:00+09:00", "gone": []})[0])
        self.assertEqual(links_health.problems("2027-01-25", {}), [])                 # 아직 한 번도 돌지 않은 저장소


if __name__ == "__main__":
    unittest.main()
