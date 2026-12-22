"""관계와 구조를 보이는 그림의 꼴: 관계도와 공정도(graph), 갈래(tree), 판단 순서(decide), 견주기(compare), 임계값(threshold), 한 해의 고리(ring), 코드의 자리(code).
꼴의 설명은 figures/__init__.py에 있다."""
import re

from tools.publish.figures.check import ID, LIMITS, art, href, number, rows, text, tone

MONTH_DAY = re.compile(r"(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$")
SIDES = ("l", "r", "t", "b")
WORD = 8          # 선 위에 적는 짧은 말의 길이


def _spot(value, cols):
    return isinstance(value, list) and len(value) == 2 and all(isinstance(one, int) and not isinstance(one, bool) and one >= 0 for one in value) and value[0] < cols


def _graph(figure, found):
    cols = figure.get("cols")
    if not isinstance(cols, int) or isinstance(cols, bool) or not 2 <= cols <= 5:
        found.append("cols는 2~5여야 함")
        return
    ids, taken = set(), set()
    for at, node in enumerate(rows(figure.get("nodes"), "nodes", 2, 16, found), 1):
        name = f"nodes {at}"
        if not isinstance(node, dict):
            found.append(f"{name}의 꼴이 다름")
            continue
        if not ID.match(str(node.get("id") or "")) or node.get("id") in ids:
            found.append(f"{name}의 id가 없거나 겹침")
        ids.add(node.get("id"))
        place, span = node.get("at"), node.get("span") or [1, 1]
        if not _spot(place, cols) or not isinstance(span, list) or len(span) != 2 or place[0] + span[0] > cols:
            found.append(f"{name}의 at은 [칸, 줄]이고 칸은 cols보다 작아야 함")
        else:
            cells = {(place[0] + x, place[1] + y) for x in range(span[0]) for y in range(span[1])}
            if cells & taken:
                found.append(f"{name}의 자리가 다른 칸과 겹침")
            taken |= cells
        text(node.get("title"), LIMITS["label"], f"{name}의 title", found)
        text(node.get("text"), LIMITS["text"], f"{name}의 text", found, needed=False)
        art(node.get("art"), name, found)
        href(node.get("href"), name, found)
        tone(node.get("tone"), name, found)
    for at, frame in enumerate(figure.get("frames") or [], 1):
        if not isinstance(frame, dict) or not _spot(frame.get("from"), cols) or not _spot(frame.get("to"), cols):
            found.append(f"frames {at}의 from과 to는 [칸, 줄]이어야 함")
            continue
        text(frame.get("title"), LIMITS["label"], f"frames {at}의 title", found)
        if frame.get("id") is not None:   # 선이 묶음에서 나가거나 묶음으로 들어갈 때에만 id를 적는다
            if not ID.match(str(frame["id"])) or frame["id"] in ids:
                found.append(f"frames {at}의 id가 다르거나 겹침")
            ids.add(frame["id"])
    for at, wire in enumerate(rows(figure.get("wires"), "wires", 1, 24, found), 1):
        name = f"wires {at}"
        if not isinstance(wire, dict) or wire.get("from") not in ids or wire.get("to") not in ids or wire.get("from") == wire.get("to"):
            found.append(f"{name}의 from과 to는 서로 다른 nodes(또는 frames)의 id여야 함")
            continue
        text(wire.get("text"), LIMITS["text"], f"{name}의 text", found, needed=False)
        text(wire.get("word"), WORD, f"{name}의 word", found, needed=False)
        if any(wire.get(side) not in (None, *SIDES) for side in ("out", "in")):
            found.append(f"{name}의 out과 in은 {', '.join(SIDES)} 가운데 하나여야 함")
        for key in ("lane", "turn", "outAt", "inAt"):
            if wire.get(key) is not None and not number(wire[key]):
                found.append(f"{name}의 {key}는 수여야 함")
    for at, key in enumerate(figure.get("keys") or [], 1):
        if not isinstance(key, dict):
            found.append(f"keys {at}의 꼴이 다름")
            continue
        tone(key.get("tone"), f"keys {at}", found)
        text(key.get("text"), LIMITS["label"], f"keys {at}의 text", found)


def _tree(figure, found):
    root = figure.get("root")
    if not isinstance(root, dict):
        found.append("root가 없음")
        return
    text(root.get("title"), LIMITS["label"], "root의 title", found)
    text(root.get("text"), LIMITS["text"], "root의 text", found, needed=False)
    href(root.get("href"), "root", found)
    art(root.get("art"), "root", found)
    for at, branch in enumerate(rows(figure.get("branches"), "branches", 2, 5, found), 1):
        if not isinstance(branch, dict):
            found.append(f"branches {at}의 꼴이 다름")
            continue
        text(branch.get("title"), LIMITS["label"], f"branches {at}의 title", found)
        text(branch.get("text"), LIMITS["text"], f"branches {at}의 text", found, needed=False)
        for order, item in enumerate(rows(branch.get("items"), f"branches {at}의 items", 1, 7, found), 1):
            name = f"branches {at}의 items {order}"
            if not isinstance(item, dict):
                found.append(f"{name}의 꼴이 다름")
                continue
            text(item.get("title"), LIMITS["label"], f"{name}의 title", found)
            text(item.get("text"), LIMITS["text"], f"{name}의 text", found, needed=False)
            tags = item.get("tag")
            for tag in tags if isinstance(tags, list) else [tags]:
                text(tag, LIMITS["tag"], f"{name}의 tag", found, needed=False)
            href(item.get("href"), name, found)
            for link in rows(item.get("links"), f"{name}의 links", 1, 3, found) if "links" in item else []:     # 칸 하나에 문서가 여럿일 때(생산자용, 수입자용)
                text(link.get("text"), LIMITS["cell"], f"{name}의 links", found)
                href(link.get("href"), name, found)


def _end(value, name, found):
    if not isinstance(value, dict):
        found.append(f"{name}이 없음")
        return
    text(value.get("title"), LIMITS["label"], f"{name}의 title", found)
    text(value.get("text"), LIMITS["text"], f"{name}의 text", found, needed=False)
    tone(value.get("tone"), name, found)
    href(value.get("href"), name, found)


def _decide(figure, found):
    for at, step in enumerate(rows(figure.get("steps"), "steps", 1, 7, found), 1):
        name = f"steps {at}"
        if not isinstance(step, dict):
            found.append(f"{name}의 꼴이 다름")
            continue
        text(step.get("ask"), LIMITS["text"], f"{name}의 ask", found)
        text(step.get("text"), LIMITS["text"], f"{name}의 text", found, needed=False)
        if step.get("out") not in ("예", "아니요"):
            found.append(f"{name}의 out은 '예'나 '아니요'여야 함")
        _end(step.get("end"), f"{name}의 end", found)
    _end(figure.get("last"), "last", found)


def _compare(figure, found):
    sides = rows(figure.get("sides"), "sides", 2, 3, found)
    for at, side in enumerate(sides, 1):
        if not isinstance(side, dict):
            found.append(f"sides {at}의 꼴이 다름")
            continue
        text(side.get("title"), LIMITS["label"], f"sides {at}의 title", found)
        text(side.get("text"), LIMITS["text"], f"sides {at}의 text", found, needed=False)
        art(side.get("art"), f"sides {at}", found)
    for at, row in enumerate(rows(figure.get("rows"), "rows", 2, 10, found), 1):
        if not isinstance(row, dict) or not isinstance(row.get("cells"), list) or len(row["cells"]) != len(sides):
            found.append(f"rows {at}의 cells는 sides와 같은 수여야 함")
            continue
        text(row.get("name"), LIMITS["cell"], f"rows {at}의 name", found)
        for order, cell in enumerate(row["cells"], 1):
            text(cell, LIMITS["text"], f"rows {at}의 cells {order}", found)


def _threshold(figure, found):
    mark = figure.get("mark")
    if not isinstance(mark, dict):
        found.append("mark가 없음")
    else:
        text(mark.get("value"), LIMITS["value"], "mark의 value", found)
        text(mark.get("text"), LIMITS["text"], "mark의 text", found)
    for key in ("below", "above"):
        side = figure.get(key)
        if not isinstance(side, dict):
            found.append(f"{key}가 없음")
            continue
        text(side.get("title"), LIMITS["label"], f"{key}의 title", found)
        for order, item in enumerate(rows(side.get("items"), f"{key}의 items", 1, 4, found), 1):
            text(item, LIMITS["text"], f"{key}의 items {order}", found)
    if figure.get("except") is not None:
        _end(figure["except"], "except", found)


def _ring(figure, found):
    center = figure.get("center")
    if not isinstance(center, dict):
        found.append("center가 없음")
    else:
        text(center.get("title"), LIMITS["cell"], "center의 title", found)
        text(center.get("text"), LIMITS["label"], "center의 text", found, needed=False)
    for at, mark in enumerate(rows(figure.get("marks"), "marks", 2, 9, found), 1):
        name = f"marks {at}"
        if not isinstance(mark, dict):
            found.append(f"{name}의 꼴이 다름")
            continue
        dates = mark.get("dates")
        if not isinstance(dates, list) or not dates or not all(MONTH_DAY.match(str(one)) for one in dates):
            found.append(f"{name}의 dates는 09-30 꼴의 목록이어야 함")
        if mark.get("edge", "") not in ("", "부터", "까지"):
            found.append(f"{name}의 edge는 '부터'나 '까지'여야 함")
        text(mark.get("when"), LIMITS["tag"], f"{name}의 when", found, needed=False)
        text(mark.get("title"), LIMITS["label"], f"{name}의 title", found)
        text(mark.get("text"), LIMITS["text"], f"{name}의 text", found, needed=False)
        tone(mark.get("tone"), name, found)
        href(mark.get("href"), name, found)


def _code(figure, found):
    for at, part in enumerate(rows(figure.get("parts"), "parts", 2, 6, found), 1):
        if not isinstance(part, dict) or not re.match(r"\d[\d ]{0,8}$", str(part.get("digits") or "")):
            found.append(f"parts {at}의 digits는 숫자여야 함")
            continue
        text(part.get("name"), LIMITS["cell"], f"parts {at}의 name", found)
        text(part.get("text"), LIMITS["text"], f"parts {at}의 text", found, needed=False)


CHECKS = {"graph": _graph, "tree": _tree, "decide": _decide, "compare": _compare, "threshold": _threshold, "ring": _ring, "code": _code}
