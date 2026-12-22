"""수에 붙은 경계의 말(이상, 초과, 이하, 미만)이 원문과 같은지 대조한다.

수가 같아도 경계가 다르면 뜻이 달라진다. 'over 2%'는 '2% 초과'이지 '2% 이상'이 아니다(2026-12-18에 이 까닭으로 보류된 초안이 있다).
판정은 원문이 그 수에 경계의 말을 붙였을 때만 한다.
- 원문의 그 수에 붙은 경계가 정리 글과 하나도 맞지 않으면 어긋난 것(mismatched)이다.
- 원문이 그 수를 경계 없이만 적었으면 확인하지 못한 것(unproven)으로 알리기만 한다('the threshold of 50 tonnes'를 '50톤을 넘는'으로 풀어 쓴 글 등).
"""
import re

AT_LEAST, MORE, AT_MOST, LESS = "이상", "초과", "이하", "미만"

_NUM = r"(?<![\d.,/])(\d[\d,]*(?:\.\d+)?)(?![\d/])"
_UNIT = r"\s?(?:[%㎏°]|[^\s\d.,()]{1,8})?(?:\([^()]{1,24}\))?"  # 수와 경계의 말 사이의 단위(50톤, 5만 파운드(£50,000))
_KO = [
    (MORE, re.compile(_NUM + _UNIT + r"(?:[을를이가]|\s)*\s?(?:초과|넘[는을어게으])")),
    (AT_LEAST, re.compile(_NUM + _UNIT + r"\s?이상")),
    (AT_MOST, re.compile(_NUM + _UNIT + r"\s?이하")),
    (LESS, re.compile(_NUM + _UNIT + r"(?:에|\s)*\s?미만")),
]
_MONEY = r"(?:\s?(?:EUR|GBP|USD|KRW|US)\s?|\s?[€£$₩]\s?|\s)"
# 앞에 놓이는 말. 부정이 든 말('not less than')이 그 안의 말('less than')보다 먼저 와야 한다
_BEFORE = [
    (AT_MOST, r"(?:not\s+(?:to\s+)?exceed(?:ing)?|(?:no|not)\s+(?:more|greater|higher|later)\s+than|(?:does|do|shall|may|must|should|would)\s+not\s+exceed|up\s+to|at\s+most|(?:a\s+)?maximum\s+of|≤)"),
    (AT_LEAST, r"(?:(?:no|not)\s+(?:less|fewer|lower)\s+than|at\s+least|(?:a\s+)?minimum\s+of|≥)"),
    (MORE, r"(?:more\s+than|greater\s+than|higher\s+than|in\s+excess\s+of|exceed(?:s|ed|ing)?|over|above|surpass(?:es|ed|ing)?|>)"),
    (LESS, r"(?:less\s+than|fewer\s+than|lower\s+than|under|below|<)"),
]
_BEFORE = [(kind, re.compile(words + r"(?:\s+(?:the|a|an|threshold|total|value|of|around|about))*" + _MONEY + r"*$", re.I)) for kind, words in _BEFORE]
_AFTER = [
    (AT_LEAST, re.compile(r"^\s?(?:%|per\s?cent|\w+)?\s?(?:or|and)\s+(?:more|above|over|higher|greater)\b", re.I)),
    (AT_MOST, re.compile(r"^\s?(?:%|per\s?cent|\w+)?\s?(?:or|and)\s+(?:less|below|under|lower|fewer)\b", re.I)),
]
_NUMBER = re.compile(_NUM)
# 같은 수라도 단위가 다르면 다른 값이다(50톤과 50%). 아는 단위는 수와 함께 견준다
_AFTER_UNITS = [("%", re.compile(r"^\s?(?:%|per\s?cent|퍼센트)", re.I)), ("톤", re.compile(r"^\s?(?:톤|tonnes?\b|tons?\b|t\b)", re.I)),
                ("돈", re.compile(r"^\s?(?:[천만억조\s]*(?:유로|파운드|달러|원)|(?:\w+\s)?(?:euros?|pounds?|dollars?|EUR|GBP|USD)\b)", re.I))]
_MONEY_BEFORE = re.compile(r"(?:EUR|GBP|USD|US\$|[€£$₩])\s?$")


def _plain(number):
    """천 단위 쉼표를 떼고 소수점 표기를 하나로 맞춘 수."""
    if re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?", number):
        return number.replace(",", "")
    return re.sub(r"^(\d+),(\d{1,2})$", r"\1.\2", number.rstrip(","))


def _keyed(text, match):
    """(수, 단위). 모르는 단위는 빈 글이다."""
    unit = next((name for name, pattern in _AFTER_UNITS if pattern.match(text[match.end(1):match.end(1) + 20])), "")
    if not unit and _MONEY_BEFORE.search(text[max(0, match.start(1) - 5):match.start(1)]):
        unit = "돈"
    return _plain(match.group(1)), unit


def claims(text):
    """국문 글에서 경계가 붙은 수: [((수, 단위), 경계, 그 대목)]. 이름의 일부인 말(국경을 넘는)은 수가 없으므로 들지 않는다."""
    return [(_keyed(text, match), kind, match.group(0).strip()) for kind, pattern in _KO for match in pattern.finditer(text)]


def _english(source):
    """원문의 수마다 붙은 경계: {(수, 단위): 경계의 묶음}. 경계 없이 적힌 수는 빈 묶음이다."""
    found = {}
    for match in _NUMBER.finditer(source):
        kinds = found.setdefault(_keyed(source, match), set())
        before, after = source[max(0, match.start() - 60):match.start()], source[match.end():match.end() + 40]
        kind = next((kind for kind, pattern in _BEFORE if pattern.search(before)), None) or next((kind for kind, pattern in _AFTER if pattern.match(after)), None)
        if kind:
            kinds.add(kind)
    return found


def check(summary, sources):
    """(어긋난 것, 확인하지 못한 것). sources는 원문 글의 목록이다. 원문에 없는 수는 수의 대조(fact_check)가 따로 잡는다."""
    wanted = claims(summary)
    if not wanted:
        return [], []
    seen = {}
    for source in sources:
        for key, kinds in _english(source).items():
            seen.setdefault(key, set()).update(kinds)
        for key, kind, _ in claims(source):
            seen.setdefault(key, set()).add(kind)
    mismatched, unproven = [], []
    for (number, unit), kind, sample in wanted:
        # 단위를 아는 수는 같은 단위의 것과 견주고, 원문에서 그 단위를 읽지 못했으면 단위를 모르는 것과 견준다
        kinds = seen.get((number, unit), seen.get((number, "")))
        if kinds is None or kind in kinds:
            continue
        if kinds:
            mismatched.append(f"{sample}(원문은 {number}{unit if unit in '%톤' else ''} {'·'.join(sorted(kinds))})")
        else:
            unproven.append(sample)
    return sorted(set(mismatched)), sorted(set(unproven))
