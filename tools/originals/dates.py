"""문서가 스스로 적은 날짜: 표지의 날짜나 판의 날짜, 없으면 파일 이름의 날짜.

원문 대장(originals/state.json)의 date는 이 사이트가 그 판을 처음 받은 날이라 문서의 날짜와 다르다(표지가 2026-08-14인 가이던스를 2026-11-10에 받았다).
표지에서 날짜를 적는 정해진 꼴만 읽는다. 그런 꼴이 없으면 비워 두며, 본문에 나오는 다른 날짜로 짐작하지 않는다.
"""
import datetime
import pathlib
import re

COVER = 1200   # 글의 앞머리 가운데 표지로 보는 길이(글자)
MONTHS = {name: index + 1 for index, name in enumerate(
    ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"))}
_WORDED = rf"(\d{{1,2}}) ({'|'.join(MONTHS)}) (20\d\d)"
_NUMBERED = r"(\d{1,2})[./](\d{1,2})[./](20\d\d)"

# 표지가 날짜를 적는 꼴. 앞의 것부터 견준다
ON_COVER = tuple(re.compile(form) for form in (
    rf"\bBrussels,\s+{_WORDED}",              # 가이던스와 질의응답의 표지
    rf"\bLast updated on\s+{_WORDED}",        # 자주 고치는 질의응답
    rf"\bVersion\s+{_WORDED}",
    rf"\bVersion\s+{_NUMBERED}",
    rf"\bDate:\s+{_NUMBERED}",                # 등록부 안내서의 표지
))
IN_NAME = (re.compile(r"(?<!\d)(20\d\d)(\d\d)(\d\d)(?!\d)"), re.compile(r"(?<!\d)(\d\d)\.(\d\d)\.(20\d\d)(?!\d)"))   # Benchmarks_20260206, V1.0 - 18.12.2026


def _iso(year, month, day):
    try:
        return datetime.date(int(year), int(month), int(day)).isoformat()
    except ValueError:
        return ""


def from_cover(text):
    for form in ON_COVER:
        found = form.search(str(text or "")[:COVER])
        if found:
            day, month, year = found.groups()
            return _iso(year, MONTHS.get(month, month), day)
    return ""


def from_name(filename):
    first = IN_NAME[0].search(str(filename or ""))
    if first:
        return _iso(*first.groups())
    second = IN_NAME[1].search(str(filename or ""))
    return _iso(*reversed(second.groups())) if second else ""


def _own_name(versions):
    names = [pathlib.Path(str(version.get("file") or "")).name for version in versions[-2:]]
    return len(names) == 1 or (all(names) and names[0] != names[1])


def issued(doc):
    """원문 대장의 문서 하나의 최신 판에 적힌 날짜(YYYY-MM-DD). 적혀 있지 않으면 빈 글자.

    파일 이름의 날짜는 판이 하나이거나 새 판의 이름이 앞의 판과 다를 때만 쓴다(이름은 그대로 두고 내용만 바꿔 올린 문서가 있어, 이름이 그대로이면 그 날짜가 새 판의 날짜인지 알 수 없다).
    받은 날보다 뒤의 날짜는 잘못 읽은 것으로 보고 버린다.
    """
    versions = doc.get("versions") or []
    if not versions:
        return ""
    path = pathlib.Path(str(versions[-1].get("text") or "-"))
    cover = ""
    if path.is_file():
        with path.open(encoding="utf-8") as opened:
            cover = opened.read(COVER)
    date = from_cover(cover) or (from_name(doc.get("filename", "")) if _own_name(versions) else "")
    received = str(versions[-1].get("date", ""))
    return "" if received and date > received else date
