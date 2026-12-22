"""개정 법령의 조문에서 무엇을 어떻게 바꾸는지 읽는다: 지시마다의 종류(대체, 신설, 추가, 삭제, 정정)와, 목차에 보일 항목(제2조 개정, 제2a조 신설 …).

법령의 개정 지시는 꼴이 정해져 있다("paragraph 3 is replaced by the following:"). 원문의 그 말에서만 읽고, 읽히지 않으면 아무 표시도 하지 않는다.
상자(새로 넣거나 바꾼 글)는 tools.laws.outline이 찾아 둔 것을 쓴다.
"""
import re

HEAD = re.compile(r"^(?:Commission )?(?:Implementing |Delegated )?(?:Regulation|Decision|Directive) \((?:EU|EC)\) (?:No )?(\d+)/(\d+) is (?:amended|corrected)")
TITLE = re.compile(r"^(?:Amendments?|Corrections?|Corrigend\w+)\b.*?\((?:EU|EC)\) (?:No )?(\d+)/(\d+)", re.I)
DOING = [   # (지시에 쓰인 말, 종류). 앞의 것이 먼저다
    (re.compile(r"\b(?:is|are) deleted\b"), "삭제"),
    (re.compile(r"\b(?:is|are) replaced and corrected\b"), "정정"),
    (re.compile(r"\b(?:is|are) replaced\b"), "대체"),
    (re.compile(r"\b(?:is|are) inserted\b"), "신설"),
    (re.compile(r"\b(?:is|are) added\b"), "추가"),
    (re.compile(r"\bis corrected\b"), "정정"),
    (re.compile(r"\b(?:is|are) amended\b"), "개정"),
]
WHOLE = re.compile(r"^(?:Article \d+[a-z]*|Annex [IVXLC]+[a-z]?|the following (?:article|annex)|a new (?:Article|Annex)|the following Annex)\b", re.I)   # 조나 부속서를 통째로 다루는 지시
TARGET = re.compile(r"\b(Article (\d+[a-z]*)|Annex ([IVXLC]+[a-z]?))\b")
NEW_HEAD = re.compile(r"^‘(?:Article (\d+[a-z]*)|ANNEX(?: ([IVXLC]+[a-z]?))?)$")


def subject(part):
    """이 조각이 고치는 법령의 번호("2023/956"). 개정하는 조문이 아니면 빈 글."""
    for text, pattern in ((part.get("title", ""), TITLE), (part["blocks"][0] if part["blocks"] else "", HEAD)):
        hit = pattern.match(text)
        if hit:
            return f"{hit.group(1)}/{int(hit.group(2))}"
    return ""


def doing(text):
    """지시 한 줄이 하는 일. 없으면 빈 글."""
    return next((name for pattern, name in DOING if pattern.search(text)), "")


def _place(text, following):
    """지시가 가리키는 조나 부속서: (국문 이름, 조각 id). 새로 넣는 조는 뒤따르는 새 글의 머리에서 읽는다."""
    hit = TARGET.search(text)
    fresh = NEW_HEAD.match(following)
    article, annex = (hit.group(2), hit.group(3)) if hit else (fresh.group(1), fresh.group(2)) if fresh else (None, None)
    if article:
        return f"제{article}조", f"art-{article}"
    if annex:
        return f"부속서 {annex}", f"annex-{annex.lower()}"
    return "", ""


def read(part):
    """조각 하나의 개정 정보: {"law": 고치는 법령의 번호, "does": {문단: 종류}, "entries": [{"at", "no", "name", "part"}]}. 개정하는 조각이 아니면 None.

    does에는 지시한 문단마다의 종류를 적는다. 밑에 호가 이어지는 '개정'(제2조를 다음과 같이 개정한다)에는 표시를 달지 않는다.
    entries는 목차에 보일 항목이다. 가장 바깥 단계의 지시마다 하나씩이고, name은 "제8조 개정"처럼 조와 하는 일만 적는다.
    """
    law = subject(part)
    if not part.get("shapes") or (not law and not part.get("boxes")):
        return None
    inside = {index for start, end, _ in part["boxes"] for index in range(start, end + 1)}
    does, entries = {}, []
    outer = min((indent for index, (indent, lead) in enumerate(zip(part["indents"], part["leads"])) if lead and index not in inside and part["shapes"][index] == "li"), default=None)
    for index, text in enumerate(part["blocks"]):
        if index in inside or part["shapes"][index] not in ("li", "p"):
            continue
        lead = part["leads"][index]
        said = text[len(lead):].strip()
        what = doing(said)
        if not what or (index == 0 and HEAD.match(text)):
            continue
        if what != "개정" or index + 1 in inside:
            does[index] = what
        if lead and part["indents"][index] == outer:
            name, target = _place(said, part["blocks"][index + 1] if index + 1 < len(part["blocks"]) else "")
            if name:
                entries.append({"at": index, "no": lead, "name": f"{name} {what if WHOLE.match(said) else '개정'}", "part": target})
    return {"law": law, "does": does, "entries": entries if len(entries) > 1 else []}
