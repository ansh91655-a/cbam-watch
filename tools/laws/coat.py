"""개정 법령이 새로 넣는 글의 겉 따옴표를 가려낸다.

개정 법령은 새 글을 따옴표로 싸서 싣는다("‘3. By way of derogation …", "… listed in point 1 of Annex III.’"). 같은 글이 통합본에는 따옴표 없이 실린다.
같은 문장을 찾아 번역을 맞출 때(tools.laws.alike) 겉의 따옴표는 떼고 견주고, 맞춘 뒤에는 그 문단의 것을 도로 붙인다.

- 앞의 따옴표: 번호 앞에 붙은 것("‘3. ", "‘(a) "), 짝이 글의 맨 끝에 있거나(글 전체를 쌈) 이 문단에 없는 것(여러 문단을 쌈).
- 뒤의 따옴표: 앞에서 뗀 것의 짝이거나, 여는 짝이 이 문단에 없는 것. 그 뒤에 붙은 부호("’;", "’.")도 함께 뗀다.
- 낱말을 싼 따옴표("‘goods’ means …", "(the ‘CBAM’)")와 영문의 아포스트로피(operator’s, operators’)는 겉 따옴표가 아니다.
  s 뒤의 ’는 닫는 따옴표일 수도, 복수의 소유격일 수도 있다: 여는 따옴표에 다른 짝이 없을 때만 닫는 것으로 본다.
"""
import re

PAIRS = {"‘": "’", "“": "”"}
NUMBERED = re.compile(r"[‘“](?:\(?\d{1,3}[a-z]?[.)]|\([a-z]{1,4}\))\s")
ENDING = re.compile(r"[’”][’”\";,.]*$")
APOSTROPHE = re.compile(r"(?<=[A-Za-z])’(?=[A-Za-z])")
PLURAL = re.compile(r"(?<=[A-Za-z]s)’(?=\s[a-z])")


def matches(text):
    """따옴표의 짝: ({여는 자리: 닫는 자리}, [짝 없는 여는 자리], [짝 없는 닫는 자리])."""
    plural = [hit.start() for hit in PLURAL.finditer(text)]
    opened, pairs, alone = [], {}, []
    for at, letter in enumerate(text):
        if letter in PAIRS:
            opened.append(at)
        elif letter in PAIRS.values() and at not in plural:
            if opened and PAIRS[text[opened[-1]]] == letter:
                pairs[opened.pop()] = at
            else:
                alone.append(at)
    for at in reversed(list(opened)):
        close = next((spot for spot in plural if spot > at), None) if text[at] == "‘" else None
        if close is not None:
            pairs[at] = close
            opened.remove(at)
    return pairs, opened, alone


def split(text):
    """(앞의 겉 따옴표, 속의 글, 뒤의 겉 따옴표와 부호). 셋을 이으면 본디 글이다."""
    text = str(text)
    plain = APOSTROPHE.sub("'", text)
    pairs, opened, alone = matches(plain)
    ending = ENDING.search(plain)
    end = ending.start() if ending else None
    front = plain[:1] in PAIRS and bool(0 in opened or (0 in pairs and pairs[0] == end) or NUMBERED.match(plain))
    back = end is not None and end > 0 and (end in alone or (front and pairs.get(0) == end))
    begin, stop = (1 if front else 0), (end if back else len(text))
    return text[:begin], text[begin:stop], text[stop:]


def restyle(text, was, now):
    """번역에 든 따옴표를 원문의 꼴에 맞춘다: 바탕의 원문(was)은 ‘홑’인데 이 문단의 원문(now)은 “겹”이면(그 거꾸로도) 바꿔 적는다. 섞여 있으면 그대로 둔다."""
    def style(source):
        found = {letter for letter in str(source) if letter in PAIRS}
        return found.pop() if len(found) == 1 else ""
    before, after = style(was), style(now)
    if not before or not after or before == after or after in text:
        return text
    return text.translate(str.maketrans({before: after, PAIRS[before]: PAIRS[after]}))
