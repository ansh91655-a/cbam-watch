"""국문 정리에 나온 수치와 날짜가 원문 글에 실제로 있는지 대조한다.

쓰는 법: python -m tools.check.fact_check --summary-file 정리.txt --source-file 원문.txt
- 정리 글의 날짜는 (연, 월, 일)로 바꿔 원문에서 찾은 날짜와 견준다. 표기 형식이 달라도 같은 날이면 같은 것으로 본다.
- 날짜가 아닌 수는 자릿수 그대로 원문에 있어야 한다. 한 자리 수와 분기·연도처럼 원문이 다르게 적는 수는 따로 본다.
  원문이 소수점을 쉼표로 적은 수(97,5 %)는 정리 글의 97.5와 같은 것으로 본다.
- 날이 없는 날짜(2027년 4월)와 해가 없는 날짜(10월, 12월 16일)도 견준다. 원문이 달을 이름으로 적었으면(October) 같은 것으로 본다.
- 만·억·조를 붙인 큰 수(5만 파운드, 39억 달러)는 값으로 바꿔 견준다(tools/check/amounts.py).
- 수에 붙은 경계(이상, 초과, 이하, 미만)가 원문과 다르면 어긋난 것으로 본다(tools/check/bounds.py). 원문이 경계 없이 적은 수는 unprovenBounds로 알리기만 한다.
결과는 JSON 한 줄이다. 원문에서 찾지 못한 것이 있으면 ok는 거짓이다.
"""
import argparse
import functools
import json
import re
import sys

from tools.check import amounts, bounds, dates

NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?(?:/\d+)?")


def numbers(text):
    """글에서 수를 뽑는다. 천 단위 쉼표는 떼고, '2025/2621' 같은 문서 번호는 통째로 둔다."""
    found = []
    for token in NUMBER.findall(text):
        token = token.rstrip(",")
        plain = token.replace(",", "") if re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?", token) else token
        found.append(plain)
    return found


# 영문이 낱말로 적는 수(a series of ten documents). 한 자리 수는 대조하지 않으므로 열부터다
WORDS = {"ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
         "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90, "hundred": 100}
BARE_MONTH = re.compile(r"(?<!\d)(\d{1,2})\s*월(?:\s*(\d{1,2})\s*일)?(?!\s*\d*\s*호)")
DAY_MONTH = re.compile(rf"(?<!\d)(\d{{1,2}})(?:st|nd|rd|th)?\s+({dates.MONTH_NAME})(?![A-Za-z])|(?<![A-Za-z])({dates.MONTH_NAME})\.?\s+(\d{{1,2}})(?!\d)", re.I)


@functools.lru_cache(maxsize=64)
def _read(source):
    """원문 글에서 대조에 쓰는 것: (날짜들, 천 단위 표기를 뗀 글, 수들, (연, 월)들, 이름으로 적힌 달들, (월, 일)들).

    같은 원문을 여러 글이 근거로 삼는다(규제 분석의 문단들). 긴 원문에서 날짜를 찾는 데 시간이 걸리므로 글마다 한 번만 읽는다.
    """
    found, rest = dates.find(source)
    months, _ = dates.find_months(rest)
    source = re.sub(r"(?<![\d.,])0,(?=\d+(?![\d,]))", "0.", source)  # 유럽식 소수점(0,475). 0으로 시작하는 수의 쉼표는 천 단위일 수 없다
    plain = re.sub(r"(?<=\d)[,\u00a0\u202f ](?=\d{3}\b)", "", source)  # 천 단위의 쉼표나 띄움을 뗀다
    plain = re.sub(r"(?<![\d.])\d{1,3}(?:\.\d{3}){2,}(?![\d.])", lambda match: match[0].replace(".", ""), plain)  # 천 단위를 점으로 적은 수(1.655.613)
    plain += "".join(f" {value}" for word, value in WORDS.items() if re.search(rf"\b{word}\b", source, re.I))
    days = {(month, day) for _, month, day in found}
    for match in BARE_MONTH.finditer(source):
        if match[2]:
            days.add((int(match[1]), int(match[2])))
    for match in DAY_MONTH.finditer(source):
        name, day = (match[2], match[1]) if match[1] else (match[3], match[4])
        days.add((dates.MONTHS[name.lower()], int(day)))
    named = dates.month_names(source) | {int(match[1]) for match in BARE_MONTH.finditer(source)}
    return frozenset(found), plain, frozenset(numbers(plain)), frozenset(months | {(year, month) for year, month, _ in found}), frozenset(named), frozenset(days)


def _month_problems(rest, read):
    """날이나 해가 없는 날짜 가운데 원문에서 찾지 못한 것과, 그 표기를 지운 글."""
    months, rest = dates.find_months(rest)
    missing = []
    for year, month in sorted(months):
        # 원문이 기간의 끝에만 해를 적는 일이 있다('1 April to 30 June 2027'). 달의 이름과 해가 한 글에 있으면 같은 것으로 본다
        if not any((year, month) in have or (month in named and str(year) in plain) for _, plain, _, have, named, _ in read):
            missing.append(f"{year}-{month:02d}")

    def take(match):
        month, day = int(match[1]), int(match[2] or 0)
        if not 1 <= month <= 12:
            return match[0]
        known = any(((month, day) in days if day else month in named or any(month == one for _, one in have)) for _, _, _, have, named, days in read)
        if not known:
            missing.append(" ".join(match[0].split()))
        return " "

    return missing, BARE_MONTH.sub(take, rest)


def check(summary, source):
    """summary의 날짜와 수가 source에 있는지 본다. source는 글 하나이거나 글 여럿의 목록이다(목록이면 어느 글에든 있으면 된다)."""
    sources = [source] if isinstance(source, str) else list(source)
    summary_dates, summary_rest = dates.find(summary)
    read = [_read(text) for text in sources]
    source_dates = frozenset().union(*(row[0] for row in read))
    source_numbers = frozenset().union(*(row[2] for row in read))
    missing_dates = sorted(f"{y}-{m:02d}-{d:02d}" for (y, m, d) in summary_dates - source_dates)
    missing_months, summary_rest = _month_problems(summary_rest, read)
    big = amounts.korean(summary_rest)
    missing_numbers = amounts.missing(summary_rest, sources)
    for shown, _ in big.values():  # 값으로 견준 큰 수의 자릿수는 다시 보지 않는다
        summary_rest = summary_rest.replace(shown, " ")
    for number in numbers(summary_rest):
        if len(number) < 2:  # 한 자리 수는 순서나 개수를 뜻하는 일이 많아 대조하지 않는다
            continue
        if number in source_numbers or any(number in row[1] for row in read):
            continue
        # EU 법령의 영문본은 소수점을 쉼표로 적기도 한다('97,5 %'). 정리 글의 '97.5'는 원문의 '97,5'와 같은 수로 본다.
        if "." in number and number.replace(".", ",") in source_numbers:
            continue
        missing_numbers.append(number)
    mismatched, unproven = bounds.check(summary, sources)
    missing_dates += missing_months
    return {"ok": not missing_dates and not missing_numbers and not mismatched, "missingDates": missing_dates, "missingNumbers": sorted(set(missing_numbers)),
            "boundMismatch": mismatched, "unprovenBounds": unproven,
            "checkedDates": len(summary_dates), "checkedNumbers": len([n for n in numbers(summary_rest) if len(n) >= 2]) + len(big)}


def failures(result):
    """어긋난 것을 한 목록으로: 찾지 못한 날짜와 수, 원문과 다른 경계."""
    return result["missingDates"] + result["missingNumbers"] + [f"경계가 다름 {row}" for row in result["boundMismatch"]]


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--summary", default="")
    parser.add_argument("--summary-file", default="")
    parser.add_argument("--source-file", required=True)
    args = parser.parse_args(argv)
    summary = args.summary
    if args.summary_file:
        with open(args.summary_file, encoding="utf-8") as handle:
            summary += "\n" + handle.read()
    with open(args.source_file, encoding="utf-8") as handle:
        source = handle.read()
    print(json.dumps(check(summary, source), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
