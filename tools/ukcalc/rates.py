"""부문별 요율: 영국 정부의 안내 화면에서 분기와 부문마다의 금액(파운드/tCO2e)을 읽는다.

2026년 12월의 꼴은 '분기를 적은 문장' 뒤에 '부문 — £금액'의 목록이 이어지는 것이다:
  The Quarter 1 2027 (1 January to 31 March 2027) CBAM rate (tCO2e) for each sector is as follows:
  Iron and steel — £10.33
분기가 여럿이 되면(지난 요율을 함께 실으면) 문장마다 그 뒤의 목록을 그 분기의 것으로 읽는다. 부문 다섯이 다 읽히지 않은 분기는 싣지 않고 까닭을 돌려준다.
"""
import re

from tools.ukcalc import KEYS, SECTORS

QUARTER = re.compile(r"\bQ(?:uarter )?([1-4])[ ,]+(20\d\d)\b")                                  # Quarter 1 2027, Q1 2027
SPELLED = re.compile(r"\bQ(?:uarter )?([1-4]) \([^()]*?\b(20\d\d)\)")                            # Quarter 4 (1 October 2026 to 31 December 2026)
AMOUNT = re.compile(r"^(iron and steel|aluminium|cement|fertilisers?|hydrogen)\s*(?:[—–:-]\s*)?£\s?(\d{1,4}(?:\.\d{1,4})?)\b", re.I)
ENDS = {1: ("01-01", "03-31"), 2: ("04-01", "06-30"), 3: ("07-01", "09-30"), 4: ("10-01", "12-31")}
TOP = 500   # tCO2e당 이보다 크면 잘못 읽은 것으로 본다(2026년 영국 배출권 가격은 60파운드 안팎)


def quarter(year, number):
    """분기 하나의 이름과 첫날, 끝날"""
    first, last = ENDS[number]
    return {"period": f"{year}-Q{number}", "from": f"{year}-{first}", "to": f"{year}-{last}"}


def quarter_in(text):
    """글에 적힌 분기. 없으면 None"""
    found = QUARTER.search(text) or SPELLED.search(text)
    return quarter(int(found.group(2)), int(found.group(1))) if found else None


def read(lines, tables=()):
    """([{ period, from, to, rates }], 읽지 못한 것의 설명 목록)"""
    rows, now = {}, None
    # 표로 바뀌면 칸이 한 줄씩 떨어진다. 부문의 이름과 금액이 이웃한 칸이면 한 줄로 잇는다
    joined = list(lines)
    for table in tables:
        head = quarter_in(" ".join(table["head"]))
        if head:
            joined.append(f"Quarter {head['period'][-1]} {head['period'][:4]}")
        joined += [" ".join(cells[:2]) for cells in table["rows"][1:] if len(cells) >= 2]
    for line in joined:
        amount = AMOUNT.match(line.strip())
        if amount is None:
            now = quarter_in(line) or now
            continue
        if now is None:
            continue
        rates = rows.setdefault(now["period"], {**now, "rates": {}})["rates"]
        rates.setdefault(SECTORS[amount.group(1).lower()], float(amount.group(2)))
    good, bad = [], []
    for period, row in sorted(rows.items()):
        missing = [key for key in KEYS if key not in row["rates"]]
        odd = [key for key, value in row["rates"].items() if not 0 < value < TOP]
        if missing or odd:
            bad.append(f"{period}: {'빠진 부문 ' + ', '.join(missing) if missing else '값이 이상한 부문 ' + ', '.join(odd)}")
        else:
            good.append(row)
    if not rows:
        bad.append("분기와 부문별 금액을 하나도 읽지 못함")
    return good, bad
