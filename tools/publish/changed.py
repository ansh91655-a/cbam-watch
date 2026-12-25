"""사이트의 내용이 마지막으로 바뀐 날.

화면에는 두 가지를 나누어 적는다: 출처를 마지막으로 확인한 시각(collected/status.json의 checkedAt)과, 내용이 바뀐 날(이 모듈).
사이트를 만든 시각(builtAt)은 수집이 끝날 때마다 달라지므로 내용이 새로워졌다는 뜻이 되지 않는다.

내용이 바뀐 날은 게시 자료(data/)가 스스로 적어 둔 날 가운데 가장 늦은 날이다.
 - 소식: 목록을 고친 때(builtAt)와 소식마다의 게재일(listed), 고친 날(revised)
 - 주간 요약을 쓴 때(writtenAt), 규정 원문의 번역을 고친 날(laws-ko/*.json의 updated)
 - 날을 asOf나 updated로 적는 자료: 규제, 의무 일정, 해설서, 준비 목록, 입법 절차, 가격, 품목 코드, 질의응답 따위(BOOKS)
오늘보다 뒤의 날은 잘못 적힌 것으로 보고 쓰지 않는다.
"""
import pathlib

from tools.common.jsonio import read_json, today

ITEMS = "items.json"
BOOKS = ["regulations.json", "duties.json", "handbook.json", "prepare.json", "procedures.json", "roadmap.json", "routes.json", "countries.json",
         "calc.json", "ukcalc.json", "factor.json", "cn.json", "prices.json", "ukvalues.json", "qa.json"]


def days(folder="data"):
    """게시 자료에 적힌 날들(YYYY-MM-DD)."""
    folder = pathlib.Path(folder)
    listed = read_json(folder / ITEMS, {}) or {}
    found = [listed.get("builtAt")] + [row.get(key) for row in listed.get("items", []) for key in ("listed", "revised")]
    for name in BOOKS:
        book = read_json(folder / name, {}) or {}
        found += [book.get("asOf"), book.get("updated")]
    digests = read_json(folder / "digests.json", {}) or {}
    found += [row.get("writtenAt") for row in digests.get("digests", [])]
    found += [(read_json(path, {}) or {}).get("updated") for path in sorted((folder / "laws-ko").glob("*.json"))]
    return {str(value)[:10] for value in found if value}


def last(folder="data", now=None):
    """내용이 마지막으로 바뀐 날. 적힌 날이 없으면 빈 글."""
    now = now or today()
    return max((day for day in days(folder) if day <= now), default="")
