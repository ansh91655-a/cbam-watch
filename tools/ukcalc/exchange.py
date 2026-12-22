"""탄소가격 경감에 쓰는 고시 환율: 영국 국세청이 분기마다 싣는 표에서 원화와 유로화의 값을 읽는다.

문서는 '어느 분기에 수입한 제품에 쓰는지'를 글에 적고(그 앞 분기의 평균 환율이다), 표에는 나라, 통화, 통화 부호, 1파운드당 금액을 적는다.
"""
import re

from tools.ukcalc import pages
from tools.ukcalc.rates import quarter_in

USE = re.compile(r"goods imported in (Quarter [1-4] 20\d\d)", re.I)
WANTED = {"KRW": "won", "EUR": "euro"}
NUMBER = re.compile(r"^\d{1,3}(?:,\d{3})*(?:\.\d+)?$|^\d+(?:\.\d+)?$")
SPAN = {"won": (500, 5000), "euro": (0.5, 3)}   # 이 밖이면 잘못 읽은 것으로 본다


def read_one(record):
    """문서 하나: ({ period(수입 분기), average(환율을 낸 분기), won, euro, updated }, 문제)"""
    lines, tables = pages.read(record)
    use = next((USE.search(line) for line in lines if USE.search(line)), None)
    if use is None:
        return None, f"{record['name']}: 어느 분기의 수입에 쓰는지 읽지 못함"
    row = {**quarter_in(use.group(1)), "updated": pages.day(record)}
    average = quarter_in(record.get("title", ""))
    if average is None or average["to"] >= row["from"]:
        return None, f"{record['name']}: 어느 분기의 평균인지 읽지 못함"
    row["average"] = average["period"]
    for table in tables:
        head = [cell.lower() for cell in table["head"]]
        if len(head) != 4 or "code" not in head[2] or "per £1" not in head[3]:
            continue
        for cells in table["rows"][1:]:
            key = WANTED.get(cells[2]) if len(cells) == 4 else None
            if key and NUMBER.match(cells[3]):
                row.setdefault(key, float(cells[3].replace(",", "")))
    for key, (low, high) in SPAN.items():
        if not low < row.get(key, 0) < high:
            return None, f"{record['name']}: {key} 환율을 읽지 못함({row.get(key)})"
    return {key: row[key] for key in ("period", "from", "to", "average", "won", "euro", "updated")}, ""


def read(book):
    """([수입 분기마다의 환율], 읽지 못한 것의 설명 목록)"""
    good, bad = [], []
    for record in pages.like(book, "exchange-"):
        row, problem = read_one(record)
        if row:
            good.append(row)
        else:
            bad.append(problem)
    return sorted(good, key=lambda row: row["from"]), bad
