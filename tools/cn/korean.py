"""품목명의 국문 참고 번역(data/cn-ko.json)을 사이트의 자료에 잇는다.

- annex: 부속서 I의 현행 목록과 하류제품 확대 개정안의 합의 문안에 적힌 품목(제외 품목과 협상에서 빠진 품목을 넣어). 열쇠는 화면에 적는 코드("ex 2507 00 80").
  현행 목록의 이름은 규정 원문 메뉴의 부속서 I 번역과 같다(소수점의 쉼표만 점으로 적는다).
- goods: 기본값과 CBAM 벤치마크의 표에 있는 8자리 품목(data/calc-goods.json). 열쇠는 숫자만 적은 코드. 영국의 품목 코드도 이 8자리와 같아 함께 쓴다.
- remarks: 기본값 표의 영문이 EU의 품목분류표(Combined Nomenclature)와 다른 품목과 그 다른 점. 이름(goods)은 품목분류표에 맞추어 적고, 무엇이 다른지는 화면에 함께 적는다.
- heads: 4자리 코드(호)마다의 이름과, 업계에서 부르는 말(words). 품목명으로 찾을 때 쓴다.
번역은 품목을 찾고 알아보게 하려는 것이고, 품목의 범위는 영문 원문이 정한다. 화면은 국문 이름 아래에 영문 원문을 함께 보인다.
목록이 바뀌어 번역이 없는 품목은 영문만 보인다(짓기를 멈추지 않고 알리기만 한다).

쓰는 법: python -m tools.cn.korean   (자료를 본다. 문제가 있으면 1로 끝난다)
"""
import re
import sys

from tools.common.jsonio import read_json

SOURCE = "data/cn-ko.json"
MISSING = "국문 품목명이 없음"
HANGUL = re.compile(r"[가-힣]")
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
THOUSANDS = re.compile(r"\d{1,3}(?:[., ]\d{3})+(?!\d)")
SENTENCE = re.compile(r"(?:다|요|임)\.?\)?$")   # 이름은 글월로 끝맺지 않는다


def load():
    return read_json(SOURCE, None) or {}


def _numbers(text):
    """글에 적힌 수들. 소수점의 쉼표("406,4")와 천 단위를 끊은 점·쉼표·빈칸("2.050", "2,050", "1 500")을 맞추어 견준다."""
    text = re.sub(r"\bten\b", "10", text)   # 원문이 낱말로 적은 수
    whole = {str(float(re.sub(r"[., ]", "", found))) for found in THOUSANDS.findall(text)}
    parts = [found.replace(",", ".") for found in NUMBER.findall(text)]
    return whole | {str(float(found)) for found in parts if found.count(".") < 2}


def written(name):
    """이름에 적힌 수들(국문은 소수점에 점, 천 단위에 쉼표를 쓴다). 품목 코드("7304 51 10")와 "1회"는 수로 보지 않는다."""
    name = re.sub(r"(?<!\d)(?:\d{4}(?: \d{2}){1,3}(?!\d)|1회)", " ", name)
    return {str(float(found.replace(",", ""))) for found in NUMBER.findall(name) if found.count(".") < 2}   # "8407.34.10"처럼 적은 코드는 수로 보지 않는다


def entries_of(cn):
    """품목 코드 자료의 모든 줄: 현행 목록, 개정안, 협상에서 빠진 품목과 저마다의 제외 품목."""
    for part in ("current", "proposed", "dropped"):
        for entry in cn.get(part) or []:
            yield entry
            yield from entry.get("except") or []


def _name_problems(where, ko, english, sentence=True):
    found = []
    if not HANGUL.search(ko):
        found.append((where, "국문이 없음"))
    if sentence and SENTENCE.search(ko):
        found.append((where, f"이름이 글월로 끝남: {ko}"))
    if "ㆍ" in ko or "  " in ko or ko != ko.strip():
        found.append((where, f"가운뎃점이나 빈칸이 다름: {ko}"))
    extra = written(ko) - _numbers(english)
    if extra:
        found.append((where, f"원문에 없는 수: {', '.join(sorted(extra))}"))
    return found


def problems(book, cn, goods):
    """[(자리, 문제)]. 원문에 없는 수가 이름에 들어갔는지, 목록에 있는데 이름이 없는 품목이 있는지 본다."""
    if not all(isinstance(book.get(part), kind) for part, kind in (("annex", dict), ("goods", dict), ("heads", list))):
        return [("국문 품목명", f"자료({SOURCE})를 읽지 못함")]
    found, remarks = [], book.get("remarks") or {}
    found += [(f"품목 {code}", "풀이만 있고 이름이 없음") for code in remarks if code not in book["goods"]]
    for entry in entries_of(cn):
        ko, where = book["annex"].get(entry["shown"]), f"품목 {entry['shown']}"
        if ko:
            found += _name_problems(where, ko, entry["text"], sentence=False)   # 부속서의 번역은 "…로 한정한다"로 끝나기도 한다
        elif entry["text"]:   # 법령에 이름 없이 코드만 적힌 품목(8704 21 39 등)은 국문도 없다
            found.append((where, MISSING))
    for good in goods:
        ko = book["goods"].get(good["code"])
        found += _name_problems(f"품목 {good['code']}", ko, f"{good['text']} {remarks.get(good['code'], '')}") if ko else [(f"품목 {good['code']}", MISSING)]
    heads = [head.get("code") for head in book["heads"]]
    if len(set(heads)) != len(heads):
        found.append(("4자리 코드", "겹치는 코드가 있음"))
    for head in book["heads"]:
        words = head.get("words")
        if not re.fullmatch(r"\d{4}", str(head.get("code"))) or not HANGUL.search(str(head.get("name", ""))) or not isinstance(words, list) or not all(str(word).strip() for word in words):
            found.append((f"4자리 코드 {head.get('code', '?')}", "코드, 이름, 찾는 말 가운데 틀린 것이 있음"))
    have = set(heads)
    used = {code[:4] for entry in entries_of(cn) for code in entry["codes"] if len(code) >= 4} | {good["code"][:4] for good in goods}
    found += [(f"4자리 코드 {code}", MISSING) for code in sorted(used - have)]
    return found


def blocking(found):
    """짓기를 멈출 문제. 번역이 아직 없는 품목은 영문만 보이므로 멈추지 않는다."""
    return [row for row in found if row[1] != MISSING]


def with_names(cn, book):
    """품목 코드 자료의 줄마다 국문 이름(ko)을 붙이고, 4자리 코드의 이름과 찾는 말(heads)을 싣는다."""
    names = book.get("annex", {})

    def named(entry):
        body = {**entry, "ko": names.get(entry["shown"], "")}
        if entry.get("except"):
            body["except"] = [{**item, "ko": names.get(item["shown"], "")} for item in entry["except"]]
        return body

    return {**cn, **{part: [named(entry) for entry in cn[part]] for part in ("current", "proposed", "dropped") if part in cn}, "heads": book.get("heads", [])}


def for_goods(body, book, width, remarks=True):
    """비용 추정의 자료(짧은 꼴)에서 품목마다의 줄 끝(width번째 자리)에 국문 이름을 붙이고, 그 품목들이 드는 4자리 코드의 이름과 찾는 말을 싣는다.
    remarks는 EU의 기본값 표에 관한 풀이이므로 영국의 자료에는 싣지 않는다."""
    names = book.get("goods", {})
    goods = [[*row, *[""] * (width - len(row)), names.get(row[0], "")] for row in body["goods"]]
    used = {row[0][:4] for row in goods}
    told = {row[0]: book["remarks"][row[0]] for row in goods if row[0] in (book.get("remarks") or {})} if remarks else {}
    return {**body, "goods": goods, **({"remarks": told} if told else {}), "heads": [[head["code"], head["name"], *head["words"]] for head in book.get("heads", []) if head["code"] in used]}


def main():
    cn, goods = read_json("data/cn.json", {}), (read_json("data/calc-goods.json", {}) or {}).get("goods", [])
    found = problems(load(), cn, goods)
    for where, what in found:
        print(f"{where}: {what}")
    if not found:
        print("국문 품목명: 문제 없음")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
