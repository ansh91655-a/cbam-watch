"""같은 일을 적은 일정을 하나로 묶는다(사이트 만들기가 부른다).

일정은 소식마다 원문에 적힌 날짜를 옮긴 것이라, 여러 기관이 알린 하나의 일이 이름만 조금 다르게 여러 번 실린다
("노르웨이와 아이슬란드에 CBAM 적용 시작", "아이슬란드·노르웨이에 CBAM 적용 시작"). 달력과 첫 화면에는 한 번만 나와야 하므로
날짜가 같고 이름의 단어가 대부분 겹치는 것끼리, 또는 같은 법령 문서가 그날 적용된다고 알리는 것끼리 묶어 하나만 남긴다. 저장소의 자료(data/events.json)는 고치지 않는다.

- 남기는 것: 의무 일정(법령의 근거 조문이 붙은 것) → 기한 → 시행 → 입법 → 행사의 차례로 앞선 것, 같으면 설명이 긴 것.
- 묶인 것들의 출처는 남긴 일정의 also에 적어 화면이 함께 보여 준다: [{"sourceName", "link"}]
- 묶지 않는 것: 의무 일정끼리(근거 조문이 다르다), 가격 게시, 이름에 적힌 수가 서로 다른 것.
"""
import re

SPLIT = re.compile(r"[\s·,:;()\[\]/'\"‘’“”]+")
PARTICLE = re.compile(r"(에서|으로|까지|부터|에게|에|의|와|과|을|를|이|가|은|는|로)$")
PLAIN = {"CBAM", "EU", "예정", "예정일", "잠정", "기한", "시작", "개시", "마감", "전면", "첫"}   # 어느 일정에나 붙어 일을 가려 주지 않는 말
RANK = {"기한": 1, "시행": 2, "입법": 3, "행사": 4}
LAW = re.compile(r"CELEX(?::|%3A)(\d\d{4}[A-Z]{1,2}\d{4})\b", re.I)   # 유럽연합 법령 데이터베이스의 문서 번호
STARTS = {"시행", "입법"}   # 법령의 적용을 알리는 일정의 종류(신고 기한 같은 것은 같은 법령이 정한 같은 날의 다른 일일 수 있다)
SAME = 0.6   # 두 이름의 단어가 이만큼 겹치면 같은 일로 본다


def words(title):
    """일정 이름의 뜻을 가르는 단어들: "아이슬란드·노르웨이에 CBAM 적용 시작" → {"아이슬란드", "노르웨이", "적용"}"""
    found = set()
    for word in SPLIT.split(str(title or "")):
        short = PARTICLE.sub("", word) if len(word) > 2 else word
        if short and short not in PLAIN:
            found.add(short)
    return found


def _overlap(one, other):
    """두 묶음에서 짝이 되는 단어의 수. 한쪽이 다른 쪽의 앞부분이면 짝으로 본다("신청"과 "신청서")."""
    left, pairs = set(other), 0
    for word in sorted(one, key=len, reverse=True):
        hit = word if word in left else next((mate for mate in sorted(left) if min(len(word), len(mate)) >= 2 and (word.startswith(mate) or mate.startswith(word))), None)
        if hit is not None:
            left.discard(hit)
            pairs += 1
    return pairs


def _law(row):
    """그날 적용이 시작되는 법령을 알리는 일정이면 그 법령의 번호. 아니면 빈 글"""
    found = LAW.search(str(row.get("link") or ""))
    return found[1] if found and row.get("kind") in STARTS and "적용" in str(row.get("title") or "") else ""


def same(one, other):
    """두 일정이 같은 일인가."""
    if one.get("date") != other.get("date") or "가격" in (one.get("kind"), other.get("kind")) or (one.get("duty") and other.get("duty")):
        return False
    if _law(one) and _law(one) == _law(other):
        return True
    first, second = words(one.get("title")), words(other.get("title"))
    numbers = [{word for word in found if any(char.isdigit() for char in word)} for found in (first, second)]
    if not first or not second or (all(numbers) and numbers[0] != numbers[1]):
        return False
    pairs = _overlap(first, second)
    return pairs / (len(first) + len(second) - pairs) >= SAME


def _rank(row):
    return (0 if row.get("duty") else RANK.get(row.get("kind"), 9), -len(str(row.get("note") or "")), str(row.get("title", "")))


def merge(rows):
    """(묶은 일정, 묶여서 빠진 일정의 수). 받은 목록은 고치지 않는다."""
    groups = []
    for row in rows:
        home = next((group for group in groups if any(same(row, one) for one in group)), None)
        if home is None:
            groups.append([row])
        else:
            home.append(row)
    kept = []
    for group in groups:
        first, *rest = sorted(group, key=_rank)
        seen, also = {first.get("link")}, []
        for row in rest:
            if row.get("link") not in seen:
                seen.add(row.get("link"))
                also.append({"sourceName": row.get("sourceName", ""), "link": row.get("link", "")})
        rule = next((row["rule"] for row in group if row.get("rule")), "")   # 규제의 다음 일정에서 온 것이 묶이면 그 규제로 가는 길은 남긴다
        kept.append({**first, **({"rule": rule} if rule else {}), **({"also": also} if also else {})})
    return sorted(kept, key=lambda row: (str(row.get("date", "")), str(row.get("title", "")))), len(rows) - len(kept)
