"""영국 CBAM의 기본값, 요율, 고시 환율(data/ukvalues.json)을 받아 둔 영국 정부 문서에서 새로 만든다. 출처 수집 뒤에 날마다 돈다.

쓰는 법: python -m tools.ukcalc.run [--out data/ukvalues.json]
- 한 번 실은 분기의 요율과 환율은 영국 정부의 화면에서 사라져도 지우지 않는다(화면에는 그 분기의 것만 남을 수 있다).
- 같은 분기의 값이나 기본값이 바뀌면 새 값으로 고치고 revisions에 적는다.
- 읽지 못했거나 안내 문서와 고시가 서로 다르면 앞의 값을 그대로 두고 까닭을 unparsed에 적는다(운영 점검이 알린다). 내용이 달라졌을 때만 파일을 다시 쓴다.
마지막 줄에 결과를 JSON으로 출력한다.
"""
import argparse
import json
import pathlib
import sys

from tools.common.jsonio import read_json, stamp, today
from tools.ukcalc import Unreadable, defaults, exchange, pages, rates, scope

TARGET = "data/ukvalues.json"
ABOUT = "받아 둔 영국 정부 문서에서 프로그램(tools.ukcalc.run)이 만든 자료입니다. 손으로 고치지 않습니다."
FEWEST = 0.8       # 품목이 앞의 것의 이 비율보다 적으면 잘못 읽은 것으로 본다
KEPT = 50          # 남겨 두는 고친 기록의 수


def fold(old, fresh, what, keys, day):
    """분기마다의 줄을 합친다. (줄 목록, 새로 실은 분기, 고친 기록)"""
    book = {row["period"]: dict(row) for row in old}
    added, revised = [], []
    for row in fresh:
        before = book.get(row["period"])
        if before is None:
            added.append(row["period"])
        elif any(before.get(key) != row[key] for key in keys):
            revised.append({"what": what, "period": row["period"], "was": {key: before.get(key) for key in keys}, "now": {key: row[key] for key in keys}, "at": day})
        else:
            continue       # 값이 같으면 앞의 줄(처음 실은 날과 공표일)을 그대로 둔다
        book[row["period"]] = {**row, "firstSeen": (before or {}).get("firstSeen", day)}
    return [book[period] for period in sorted(book)], added, revised


def fresh_goods(book, before):
    """새로 읽은 기본값과 고친 날. 부칙 16과 맞지 않거나 품목이 크게 줄었으면 Unreadable"""
    goods, day = defaults.read(book)
    wrong = scope.problems(goods)
    if wrong:
        raise Unreadable(f"적용 대상 품목과 맞지 않는 곳 {len(wrong)}건: {wrong[0]}")
    if len(goods) < FEWEST * len(before):
        raise Unreadable(f"품목이 {len(before)}개에서 {len(goods)}개로 줄어듦")
    return goods, day


def build(book, old, day):
    """(새 자료, 결과). book: 받아 둔 문서들(pages.load), old: 앞의 자료"""
    unparsed, revised = [], []
    before = {row[0]: {"text": row[1], "sector": row[2], "value": row[3]} for row in old.get("goods", [])}
    goods, goods_day = before, old.get("goodsUpdated", "")
    try:
        fresh, fresh_day = fresh_goods(book, before)
        apart = sorted(code for code in set(before) | set(fresh) if (before.get(code) or {}).get("value") != (fresh.get(code) or {}).get("value"))
        if before and apart:
            revised.append({"what": "defaults", "goods": len(apart), "codes": apart[:20], "at": day})
        if fresh != before:
            goods, goods_day = fresh, fresh_day
    except Unreadable as problem:
        unparsed.append(f"기본값: {problem}")

    quarters, new_rates = old.get("quarters", []), []
    page = book.get("rates")
    if page:
        found, bad = rates.read(*pages.read(page))
        unparsed += [f"요율: {why}" for why in bad]
        quarters, new_rates, changed = fold(quarters, [{**row, "published": pages.day(page)} for row in found], "rates", ("rates",), day)
        revised += changed
    else:
        unparsed.append("요율: 받아 둔 안내 문서가 없음")

    found, bad = exchange.read(book)
    unparsed += [f"환율: {why}" for why in bad]
    money, new_money, changed = fold(old.get("exchange", []), found, "exchange", ("won", "euro"), day)
    revised += changed

    body = {
        "about": ABOUT,
        "goodsUpdated": goods_day,
        "quarters": quarters,
        "exchange": money,
        "revisions": (old.get("revisions", []) + revised)[-KEPT:],
        "unparsed": unparsed,
        "goods": [[code, good["text"], good["sector"], good["value"]] for code, good in sorted(goods.items())],
    }
    return body, {"goods": len(goods), "quarters": len(quarters), "added": new_rates, "exchangeAdded": new_money, "revised": revised, "unparsed": unparsed}


def dump(body):
    """분기와 품목을 한 줄에 하나씩 적는다(바뀐 곳을 보기 쉽게)."""
    parts = []
    for key, value in body.items():
        if key in ("quarters", "exchange", "revisions", "goods") and value:
            rows = ",\n".join("  " + json.dumps(row, ensure_ascii=False) for row in value)
            parts.append(f' "{key}": [\n{rows}\n ]')
        else:
            parts.append(f' "{key}": {json.dumps(value, ensure_ascii=False)}')
    return "{\n" + ",\n".join(parts) + "\n}\n"


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=TARGET)
    args = parser.parse_args(argv)
    book = pages.load()
    if not book:
        print(json.dumps({"skipped": "받아 둔 영국 정부 문서가 없음"}, ensure_ascii=False))
        return 0
    old = read_json(args.out, {}) or {}
    body, told = build(book, old, today())
    same = all(old.get(key) == body[key] for key in body)
    if not same:
        pathlib.Path(args.out).write_text(dump({**body, "updated": stamp()}), encoding="utf-8")
    print(json.dumps({**told, "written": not same}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
