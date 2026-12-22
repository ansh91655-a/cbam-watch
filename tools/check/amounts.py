"""만·억·조를 붙인 국문의 큰 수(5만 파운드, 39억 달러)를 원문의 수(£50,000, 3.9 billion)와 대조한다.

자릿수 그대로 견주는 수의 대조(fact_check)는 '5만'의 5나 '39억'의 39를 원문에서 찾지 못하거나, 한 자리 수라 지나친다.
"""
import decimal
import re

_KO_UNITS = {"천": 10**3, "만": 10**4, "억": 10**8, "조": 10**12}
_EN_UNITS = {"thousand": 10**3, "million": 10**6, "mln": 10**6, "mn": 10**6, "billion": 10**9, "bln": 10**9, "bn": 10**9, "trillion": 10**12, "tn": 10**12}
_DIGITS = r"\d[\d,]*(?:\.\d+)?"
# 큰 수 하나: 조, 억, 만의 차례로 이어진다(2억 6천만, 1천억, 1조 2,000억)
_KO = re.compile(rf"(?<![\d.,])(?:{_DIGITS}\s?천?\s?[조억만]\s?)+(?![\d가-힣]*년)")
_ARTICLE = re.compile(r"^\s?(?:원|달러|유로|파운드|엔|위안|톤)")  # '조'로 끝나는 수는 뒤에 돈이나 무게의 단위가 올 때만 큰 수다(제31조는 조문의 번호다)
_ABOUT = re.compile(r"약\s?$")  # '약'이 붙은 수는 원문의 수를 어림한 것이다
ROUNDING = decimal.Decimal("0.01")
_KO_PIECE = re.compile(rf"({_DIGITS})\s?(천?)\s?([조억만])")
_EN = re.compile(rf"(?<![\d.,])({_DIGITS})[\s\u00a0-]?(thousand|million|mln|mn|billion|bln|bn|trillion|tn|[mbk])?\b", re.I)
_SHORT = {"m": 10**6, "b": 10**9, "k": 10**3}


def _number(text):
    text = text.rstrip(",")
    if re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?", text):
        text = text.replace(",", "")
    try:
        return decimal.Decimal(text.replace(",", "."))
    except decimal.InvalidOperation:
        return None


def korean(text):
    """{값: (글에 적힌 모습, 어림한 수인가)}. 만·억·조가 붙은 수만 든다."""
    found = {}
    for match in _KO.finditer(text):
        if match.group(0).strip().endswith("조") and not _ARTICLE.match(text[match.end():]):
            continue
        total = decimal.Decimal(0)
        for digits, thousand, unit in _KO_PIECE.findall(match.group(0)):
            value = _number(digits)
            if value is not None:
                total += value * (1000 if thousand else 1) * _KO_UNITS[unit]
        if total:
            found[total.normalize()] = (match.group(0).strip(), bool(_ABOUT.search(text[max(0, match.start() - 3):match.start()])))
    return found


def values(text):
    """원문 글에 적힌 수의 값들. 수 뒤의 million 따위와, 원문이 국문일 때의 만·억·조를 셈한다."""
    text = re.sub(r"(?<=\d)[\u00a0\u202f ](?=\d{3}(?!\d))", ",", text)  # 천 단위를 띄어 쓴 수(50 000)
    found = set(korean(text))
    for digits, unit in _EN.findall(text):
        value = _number(digits)
        if value is None:
            continue
        found.add(value.normalize())
        if unit:
            low = unit.lower()
            found.add((value * (_EN_UNITS.get(low) or _SHORT[low])).normalize())
    return found


def missing(summary, sources):
    """원문에서 찾지 못한 큰 수를 글에 적힌 모습 그대로 돌려준다."""
    wanted = korean(summary)
    if not wanted:
        return []
    have = set().union(*(values(source) for source in sources)) if sources else set()
    return sorted(shown for value, (shown, about) in wanted.items()
                  if value not in have and not (about and any(abs(value - one) <= one * ROUNDING for one in have)))
