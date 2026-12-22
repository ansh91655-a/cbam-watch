"""영국 CBAM 비용 추정의 자료를 검사하고 사이트에 실을 모양으로 바꾼다.

자료는 둘이다.
- data/ukcalc.json: 손으로 적는 계산식과 설명 글, 근거 자료의 이름과 주소. 글마다 그 내용이 적힌 영문 대목(evidence)을 가리키고, 검사는 그 대목이 받아 둔 글에 있는지를 본다.
- data/ukvalues.json: 받아 둔 영국 정부 문서에서 프로그램이 만든 기본값, 분기별 요율, 고시 환율(tools/ukcalc/run.py).
꼴이 깨진 것은 '문제'이고 사이트 만들기를 멈춘다. 받아 둔 글과 달라진 것은 '근거 어긋남'으로 알리기만 한다(사이트는 앞의 값으로 계속 돈다).
검사: python -m tools.publish.ukcalc   (문제가 있으면 0이 아닌 값으로 끝난다)
"""
import re
import sys

from tools.check import style_check
from tools.common.jsonio import read_json
from tools.publish.evidence import DRIFT, evidence_problems, keys_of
from tools.ukcalc import KEYS
from tools.ukcalc.run import TARGET as VALUES

SOURCE = "data/ukcalc.json"
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PERIOD = re.compile(r"^(20\d\d)-Q([1-4])$")
CODE = re.compile(r"^\d{8}$")


def period_name(period):
    """2027-Q1 → 2027년 1분기"""
    year, number = PERIOD.match(period).groups()
    return f"{year}년 {number}분기"


def terms_problems(terms):
    """손으로 적은 글: 열쇠, 근거 자료, 근거 대목, 표기"""
    found = []
    if not DATE.match(str(terms.get("asOf", ""))):
        found.append(("기준일", "asOf가 날짜가 아님"))
    listed = terms.get("sources") or []
    sources = {source.get("key") for source in listed}
    if not listed or len(sources) != len(listed) or any(not source.get("key") or not source.get("text") or not str(source.get("url", "")).startswith("https://") for source in listed):
        found.append(("근거 자료", "열쇠, 이름, 주소 가운데 빠지거나 겹친 것이 있음"))
    if not set((terms.get("pages") or {}).values()) <= sources or "rates" not in (terms.get("pages") or {}):
        found.append(("안내 문서", "pages가 근거 자료를 가리키지 않음"))
    notes = terms.get("notes") or []
    if not notes or len({note.get("key") for note in notes}) != len(notes):
        found.append(("설명 글", "글이 없거나 열쇠가 겹침"))
    for where, entry in [("계산식", terms.get("formula") or {})] + [(f"설명 글 {note.get('key', '?')}", note) for note in notes]:
        if not entry.get("text") or not keys_of(entry) or not set(keys_of(entry)) <= sources:
            found.append((where, "글이 없거나 근거 자료를 가리키지 않음"))
            continue
        found += [(where, f"표기: {hit['message']}") for hit in style_check.check(entry["text"]) if hit["hard"]]
        found += [(where, f"사이트 안의 링크가 아님: {link}") for link in entry.get("links") or [] if not str(link.get("href", "")).startswith("#") or not link.get("text")]
        found += evidence_problems(where, entry.get("evidence"))
    return found


def _amount(value, top):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and 0 < value < top


def values_problems(values):
    """프로그램이 만든 값의 꼴"""
    found = []
    codes = set()
    for row in values.get("goods") or []:
        if len(row) != 4 or not CODE.match(str(row[0])) or row[0] in codes or not row[1] or row[2] not in KEYS or not _amount(row[3], 100):
            found.append((f"품목 {row[0] if row else '?'}", "코드, 품명, 부문, 기본값 가운데 틀린 것이 있음"))
        codes.add(row[0] if row else None)
    if not codes:
        found.append(("품목", "기본값이 하나도 없음"))
    quarters = values.get("quarters") or []
    if not quarters:
        found.append(("요율", "공표된 분기가 하나도 없음"))
    for row in quarters:
        rates = row.get("rates") or {}
        if not PERIOD.match(str(row.get("period", ""))) or not all(DATE.match(str(row.get(key, ""))) for key in ("from", "to", "published")) or set(rates) != set(KEYS) or not all(_amount(value, 500) for value in rates.values()):
            found.append((f"요율 {row.get('period', '?')}", "분기, 날짜, 부문별 금액 가운데 틀린 것이 있음"))
    for row in values.get("exchange") or []:
        if not all(PERIOD.match(str(row.get(key, ""))) for key in ("period", "average")) or not _amount(row.get("won"), 10000) or not _amount(row.get("euro"), 10):
            found.append((f"환율 {row.get('period', '?')}", "분기나 금액이 틀림"))
    if not DATE.match(str(values.get("goodsUpdated", ""))):
        found.append(("품목", "기본값 문서를 고친 날이 없음"))
    return found[:20]


def problems(terms, values):
    """[(자리, 문제)] 목록."""
    if not isinstance(terms, dict) or not isinstance(values, dict):
        return [("영국 비용 추정", f"자료({SOURCE}, {VALUES})를 읽지 못함")]
    return terms_problems(terms) + values_problems(values)


def blocking(found):
    return [row for row in found if not row[1].startswith(DRIFT)]


def public(terms, values):
    """사이트에 실을 모양. 근거 대목과 저장소 안의 경로는 뺀다.

    goods: [품목 코드, 품명, 부문, 기본값(tCO2e/t)]
    quarters: 이른 분기부터 { period, label, from, to, published, rates(부문마다 파운드/tCO2e) }
    exchange: 이른 분기부터 { period(이 환율을 쓰는 수입 분기), label, average(환율을 낸 분기), won, euro(1파운드당 금액) }
    """
    sources = {source["key"]: {"text": source["text"], "url": source["url"]} for source in terms["sources"]}
    quarters = values["quarters"]
    return {
        "asOf": terms["asOf"],
        "goodsUpdated": values["goodsUpdated"],
        "ratesUpdated": max(row["published"] for row in quarters),
        "pages": {key: sources[name]["url"] for key, name in terms["pages"].items()},
        "formula": {"text": terms["formula"]["text"], "sources": [sources[key] for key in keys_of(terms["formula"])]},
        "notes": [{"key": note["key"], "text": note["text"], "sources": [sources[key] for key in keys_of(note)], **({"links": note["links"]} if note.get("links") else {})} for note in terms["notes"]],
        "quarters": [{"period": row["period"], "label": period_name(row["period"]), "from": row["from"], "to": row["to"], "published": row["published"], "rates": row["rates"]} for row in quarters],
        "exchange": [{"period": row["period"], "label": period_name(row["period"]), "average": period_name(row["average"]), "won": row["won"], "euro": row["euro"]} for row in values.get("exchange") or []],
        "goods": values["goods"],
    }


def main():
    found = problems(read_json(SOURCE, None), read_json(VALUES, None))
    for where, what in found:
        print(f"{where}: {what}")
    if not found:
        print("영국 비용 추정 자료: 문제 없음")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
