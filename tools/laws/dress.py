"""원문 문단에 붙은 첨자, 기울임, 각주 번호, 기호 그림의 자리를 국문 번역에서 찾는다.

자리는 원문에서만 읽을 수 있다(tools.lawshape). 번역에는 같은 변수와 기호가 다른 자리에 놓이므로, 글자가 같은 낱말을 찾아 옮긴다.
- 첨자와 기울임: 그 글자가 든 낱말("EmInst", "CO2e")이 번역에도 그대로 있으면 거기에 붙인다. 문단 전체에 붙은 굵은 글씨는 번역 전체에 붙인다
- 각주 번호: 번역에 그 번호가 한 번만 나올 때에만 붙인다. 다른 뜻의 (1)에 각주를 달지 않기 위해서다
- 기호 그림: 원문에서 글자가 아니라 그림으로 적힌 변수는 번역에서 빈자리로 남아 있다("는 질량 유량이다"). 조사만 남은 그 자리에 차례대로 넣는다
찾지 못한 것은 붙이지 않는다. 기호 그림만은 빠지면 문장이 읽히지 않으므로 번역의 맨 앞(원문의 끝에 있던 것은 맨 끝)에 둔다.
"""
import re

WORD = re.compile(r"[^\s()\[\]/=+×·;:‘’“”]+")                                      # 낱말 하나(괄호와 셈의 기호에서 끊는다)
HOLE = re.compile(r"(?:(?<=^)|(?<=[ ,(—]))(?=(?:는|은|를|을|의|보다|일 때)(?: |$|[,.()]))")   # 앞말 없이 조사만 남은 자리
EDGE = r"(?<![0-9A-Za-z]){}(?![0-9A-Za-z])"


def _words(text, start, end):
    """범위에 걸친 낱말들: [(시작, 끝)]"""
    return [(hit.start(), hit.end()) for hit in WORD.finditer(text) if hit.start() < end and start < hit.end()]


def _trim(text, start, end):
    """낱말 끝의 문장 부호를 뗀다: "CO2," → "CO2"."""
    while end > start and text[end - 1] in ",.":
        end -= 1
    return start, end


def _alone(en, ko, left, word):
    """띄어 적은 첨자("AL g"의 g)의 번역에서의 자리들. 앞의 낱말까지 같은 곳만 본다: 홀로 쓰인 같은 글자("제품 g")는 첨자가 아니다."""
    before = re.search(r"([^\s()\[\]/=+×·;:‘’“”,]+)[\s,]*$", en[:left])
    if not before:
        return []
    pattern = re.escape(before.group(1)) + r"[\s,]*(" + re.escape(word) + ")"
    return [hit.span(1) for hit in re.finditer(EDGE.format(pattern), ko)]


def styles(en, ko, rows, lead=""):
    """원문의 [[시작, 끝, 꼴]]에 짝이 되는 번역의 자리들."""
    if not ko or not rows:
        return []
    found, seen = [], set()
    body = len(lead)
    for start, end, name in rows:
        if name == "ref":
            mark = en[start:end]
            if mark and ko.count(mark) == 1:
                found.append([ko.index(mark), ko.index(mark) + len(mark), name])
            continue
        if start <= body + 1 and end >= len(en.rstrip(" ;,.:")):          # 문단 전체에 붙은 꼴. 국문은 기울여 쓰지 않는다
            if name != "i":
                found.append([min(body + 1, len(ko)) if lead and ko.startswith(lead) else 0, len(ko), name])
            continue
        if name in ("i", "b") and len(_words(en, start, end)) > 1:          # 구절에 붙은 기울임과 굵게는 번역의 어느 말인지 알 수 없다
            continue
        for left, right in _words(en, start, end):
            left, right = _trim(en, left, right)
            word = en[left:right]
            inner = (max(start, left) - left, min(end, right) - left)
            if not word or inner[1] <= inner[0] or (word, inner, name) in seen or (name == "i" and len(word) == 1 and not word.isascii()):
                continue
            seen.add((word, inner, name))
            if name in ("sub", "sup") and inner == (0, len(word)):
                found += [[first, last, name] for first, last in _alone(en, ko, left, word) if [first, last, name] not in found]
                continue
            for hit in re.finditer(EDGE.format(re.escape(word)), ko):
                if hit.start() and ko[hit.start() - 1:hit.end() + 1] == f"({word})":     # 호의 번호 "(i)"는 변수가 아니다
                    continue
                found.append([hit.start() + inner[0], hit.start() + inner[1], name])
    return sorted(found)


def pictures(en, ko, rows, lead=""):
    """원문의 [[자리, 파일, 너비, 높이, 혼자 한 줄인지]]마다 번역의 자리: 같은 차례의 목록. 번역이 없으면 빈 목록."""
    if not ko:
        return []
    front = len(lead) + 1 if lead and ko.startswith(f"{lead} ") else 0
    holes = [hit.start() for hit in HOLE.finditer(ko) if hit.start() >= front]
    found, last = [], -1
    for spot, _, _, _, alone in rows:
        before = re.search(r"([A-Za-z]+|\[)\s*$", en[:spot])
        if alone:
            found.append(front)
            continue
        if spot >= len(en.rstrip()) and en.strip():
            found.append(len(ko))
            continue
        if before and before.group(1) == "[" and "[ ]" in ko:
            found.append(ko.index("[ ]") + 1)
            continue
        same = [hit.end() for hit in re.finditer(EDGE.format(re.escape(before.group(1))), ko)] if before and before.group(1) != "[" and spot > front else []
        if len(same) == 1 and ")" not in ko[same[0]:same[0] + 1]:         # 병기한 영문의 괄호 안에는 넣지 않는다
            found.append(same[0])
            continue
        hole = next((at for at in holes if at > last), None)
        found.append(front if hole is None else hole)
        last = found[-1]
    return found
