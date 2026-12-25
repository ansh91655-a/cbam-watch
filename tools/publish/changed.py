"""사이트의 내용이 마지막으로 바뀐 날.

화면에는 두 가지를 나누어 적는다: 출처를 마지막으로 확인한 시각(collected/status.json의 checkedAt)과, 내용이 바뀐 날(이 모듈).
사이트를 만든 시각(builtAt)은 수집이 끝날 때마다 달라지므로 내용이 새로워졌다는 뜻이 되지 않는다.

내용이 바뀐 날은 게시 자료(data/)가 스스로 적어 둔 날 가운데 가장 늦은 날이다.
 - 소식: 목록을 고친 때(builtAt)와 소식마다의 게재일(listed), 고친 날(revised)
 - 주간 요약을 쓴 때(writtenAt), 규정 원문의 번역을 고친 날(laws-ko/*.json의 updated)
 - 날을 asOf나 updated로 적는 자료: 규제, 의무 일정, 해설서, 준비 목록, 입법 절차, 가격, 품목 코드, 질의응답 따위(BOOKS)
오늘보다 뒤의 날은 잘못 적힌 것으로 보고 쓰지 않는다.

이 날은 사이트 전체의 것이라 첫 화면과 바닥글에만 적는다. 메뉴의 머리에는 그 메뉴가 쓰는 자료의 날(by_view)을 적는다.
"""
import pathlib

from tools.common.jsonio import read_json, today

ITEMS = "items.json"
BOOKS = ["regulations.json", "duties.json", "handbook.json", "prepare.json", "procedures.json", "roadmap.json", "routes.json", "countries.json",
         "calc.json", "ukcalc.json", "factor.json", "cn.json", "prices.json", "ukvalues.json", "qa.json"]

# 메뉴의 화면이 쓰는 자료(여럿이면 가장 늦은 날을 적는다). 여기에 없는 화면(소식, 가격, 자료실, 질의응답, 영국 비용 추정 따위)의 머리에는
# 출처를 확인한 시각만 적는다(줄이나 문서, 값마다 제 날짜가 화면에 있다)
VIEWS = {"rules": ["regulations.json"], "procedure": ["procedures.json", "regulations.json"], "calendar": ["duties.json"], "roadmap": ["roadmap.json", "duties.json"],
         "prepare": ["prepare.json"], "handbook": ["handbook.json"], "cn": ["cn.json"], "calc": ["calc.json"], "countries": ["countries.json"]}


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


def by_view(folder="data", now=None):
    """화면마다의 자료 기준일: {"rules": "2026-12-25", …}. 날이 적혀 있지 않거나 오늘보다 뒤이면 넣지 않는다."""
    now = now or today()
    found = {}
    for view, names in VIEWS.items():
        books = [read_json(pathlib.Path(folder) / name, {}) or {} for name in names]
        days_told = [str(book.get("asOf") or book.get("updated") or "")[:10] for book in books]
        told = max((day for day in days_told if day and day <= now), default="")
        if told:
            found[view] = told
    return found
