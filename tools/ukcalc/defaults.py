"""품목별 기본값: 부문마다의 안내 문서에 실린 표를 읽고, 법적 효력이 있는 고시(Force of Law notice)의 표와 견준다."""
import re

from tools.ukcalc import SECTORS, Unreadable, pages

CODE = re.compile(r"^\d{8}$")
VALUE = re.compile(r"^(\d{1,2}\.\d{1,5}) tCO2e per tonne$")
HEAD = ("code", "description", "default value")
NOTICE = "default-values-force-of-law-notice"


def rows_of(record):
    """문서 하나의 표들에서 [(코드, 품명, 값)]. 표의 머리나 칸의 꼴이 다르면 Unreadable."""
    found = []
    for table in pages.read(record)[1]:
        head = [cell.lower() for cell in table["head"]]
        if len(head) != 3 or any(word not in cell for word, cell in zip(HEAD, head)):
            raise Unreadable(f"{record['name']}: 표의 머리가 다름: {table['head']}")
        for cells in table["rows"][1:]:
            value = VALUE.match(cells[2]) if len(cells) == 3 else None
            if value is None or not CODE.match(cells[0].replace(" ", "")) or not cells[1]:
                raise Unreadable(f"{record['name']}: 읽지 못한 줄: {cells}")
            found.append((cells[0].replace(" ", ""), cells[1], float(value.group(1))))
    if not found:
        raise Unreadable(f"{record['name']}: 표가 없음")
    return found


def sector_of(record):
    """문서의 제목('Iron and steel default values')에서 부문의 열쇠"""
    name = re.sub(r"\s+default values$", "", str(record.get("title", "")).strip(), flags=re.I).lower()
    if name not in SECTORS:
        raise Unreadable(f"{record['name']}: 모르는 부문 '{record.get('title')}'")
    return SECTORS[name]


def read(book):
    """({ code: { text, sector, value } }, 고친 날). 부문이 빠졌거나 코드가 겹치거나 고시와 다르면 Unreadable."""
    goods, days = {}, []
    guides = pages.like(book, "defaults-")
    for record in guides:
        sector = sector_of(record)
        for code, text, value in rows_of(record):
            if code in goods:
                raise Unreadable(f"품목 {code}가 두 번 나옴")
            goods[code] = {"text": text, "sector": sector, "value": value}
        days.append(pages.day(record))
    missing = set(SECTORS.values()) - {good["sector"] for good in goods.values()}
    if missing:
        raise Unreadable(f"기본값 문서가 없는 부문: {sorted(missing)}")
    notices = pages.like(book, "notice-", NOTICE)
    if not notices:
        raise Unreadable("기본값 고시가 없음")
    law = {code: value for record in notices for code, _, value in rows_of(record)}
    apart = sorted(code for code in set(goods) | set(law) if (goods.get(code) or {}).get("value") != law.get(code))
    if apart:
        raise Unreadable(f"안내 문서와 고시의 기본값이 다른 품목 {len(apart)}개: {apart[:5]}")
    return goods, max(days + [pages.day(record) for record in notices])
