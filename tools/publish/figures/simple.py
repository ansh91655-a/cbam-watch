"""단순한 그림의 꼴: 차례, 때의 흐름, 칸의 묶음, 넣는지 아닌지의 표, 두 쪽이 하는 일, 셈의 틀, 막대, 몫, CBAM 계수. 꼴의 설명은 figures/__init__.py에 있다."""
import re

from tools.publish.figures.check import LIMITS, art, href, number, rows, text

OPS = ("+", "−", "×", "÷", "=")
EDGES = ("", "부터", "까지")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}$")


def _flow(figure, found):
    steps = rows(figure.get("steps"), "steps", 2, 7, found)
    for at, step in enumerate(steps, 1):
        if not isinstance(step, dict):
            found.append(f"steps {at}의 꼴이 다름")
            continue
        text(step.get("title"), LIMITS["label"], f"steps {at}의 title", found)
        text(step.get("text"), LIMITS["text"], f"steps {at}의 text", found, needed=False)
        text(step.get("tag"), LIMITS["tag"], f"steps {at}의 tag", found, needed=False)
        art(step.get("art"), f"steps {at}", found)
    links = figure.get("links")
    if links is not None:
        if not isinstance(links, list) or len(links) != max(len(steps) - 1, 0):
            found.append("links는 steps보다 하나 적어야 함")
        else:
            for at, link in enumerate(links, 1):
                text(link, LIMITS["link"], f"links {at}", found)


def _timeline(figure, found):
    bands = rows(figure.get("bands"), "bands", 1, 4, found)
    marks = 0
    for at, band in enumerate(bands, 1):
        if not isinstance(band, dict):
            found.append(f"bands {at}의 꼴이 다름")
            continue
        text(band.get("label"), LIMITS["label"], f"bands {at}의 label", found)
        text(band.get("text"), LIMITS["text"], f"bands {at}의 text", found, needed=False)
        for order, mark in enumerate(band.get("marks") or [], 1):
            marks += 1
            name = f"bands {at}의 marks {order}"
            if not isinstance(mark, dict):
                found.append(f"{name}의 꼴이 다름")
                continue
            if bool(mark.get("date")) == bool(mark.get("when")):
                found.append(f"{name}에는 date와 when 가운데 하나만 적음")
            if mark.get("date") and not DATE.match(str(mark["date"])):
                found.append(f"{name}의 date는 2027-02-01 꼴이어야 함")
            text(mark.get("when"), LIMITS["tag"], f"{name}의 when", found, needed=False)
            if mark.get("edge", "") not in EDGES:
                found.append(f"{name}의 edge는 '부터'나 '까지'여야 함")
            text(mark.get("label"), LIMITS["label"], f"{name}의 label", found)
            text(mark.get("text"), LIMITS["text"], f"{name}의 text", found, needed=False)
    if not marks:
        found.append("marks가 하나도 없음")


def _tiles(figure, found):
    for at, item in enumerate(rows(figure.get("items"), "items", 2, 8, found), 1):
        if not isinstance(item, dict):
            found.append(f"items {at}의 꼴이 다름")
            continue
        text(item.get("title"), LIMITS["label"], f"items {at}의 title", found)
        text(item.get("text"), LIMITS["text"], f"items {at}의 text", found, needed=False)
        href(item.get("href"), f"items {at}", found)
        art(item.get("art"), f"items {at}", found)
        if item.get("icon") and not re.match(r"[a-z]+$", str(item["icon"])):
            found.append(f"items {at}의 icon 이름이 다름")


def _matrix(figure, found):
    cols = rows(figure.get("cols"), "cols", 1, 4, found)
    for at, col in enumerate(cols, 1):
        text(col, LIMITS["cell"], f"cols {at}", found)
    for at, row in enumerate(rows(figure.get("rows"), "rows", 2, 10, found), 1):
        if not isinstance(row, dict):
            found.append(f"rows {at}의 꼴이 다름")
            continue
        text(row.get("title"), LIMITS["label"], f"rows {at}의 title", found)
        text(row.get("text"), LIMITS["text"], f"rows {at}의 text", found, needed=False)
        cells = row.get("cells")
        if not isinstance(cells, list) or len(cells) != len(cols) or not all(isinstance(cell, bool) for cell in cells):
            found.append(f"rows {at}의 cells는 cols와 같은 수의 true·false여야 함")
    text(figure.get("yes"), LIMITS["cell"], "yes", found)
    text(figure.get("no"), LIMITS["cell"], "no", found)


def _lanes(figure, found):
    for at, lane in enumerate(rows(figure.get("lanes"), "lanes", 2, 2, found), 1):
        if not isinstance(lane, dict):
            found.append(f"lanes {at}의 꼴이 다름")
            continue
        text(lane.get("title"), LIMITS["label"], f"lanes {at}의 title", found)
        art(lane.get("art"), f"lanes {at}", found)
        for order, item in enumerate(rows(lane.get("items"), f"lanes {at}의 items", 1, 6, found), 1):
            text(item, LIMITS["text"], f"lanes {at}의 items {order}", found)
    text(figure.get("handover"), LIMITS["text"], "handover", found)


def _equation(figure, found):
    terms = rows(figure.get("terms"), "terms", 2, 6, found)
    for at, term in enumerate(terms, 1):
        if not isinstance(term, dict):
            found.append(f"terms {at}의 꼴이 다름")
            continue
        text(term.get("label"), LIMITS["label"], f"terms {at}의 label", found)
        text(term.get("text"), LIMITS["text"], f"terms {at}의 text", found, needed=False)
        art(term.get("art"), f"terms {at}", found)
    ops = figure.get("ops")
    if not isinstance(ops, list) or len(ops) != max(len(terms) - 1, 0) or any(op not in OPS for op in ops):
        found.append(f"ops는 terms보다 하나 적어야 하고 {' '.join(OPS)} 가운데 하나여야 함")
    elif ops.count("=") != 1:
        found.append("ops에는 = 가 하나 있어야 함")


def _bars(figure, found):
    text(figure.get("unit"), 10, "unit", found)
    groups = rows(figure.get("groups"), "groups", 2, 8, found)
    for at, group in enumerate(groups, 1):
        text(group, LIMITS["cell"], f"groups {at}", found)
    for at, series in enumerate(rows(figure.get("series"), "series", 1, 2, found), 1):
        if not isinstance(series, dict):
            found.append(f"series {at}의 꼴이 다름")
            continue
        text(series.get("name"), LIMITS["label"], f"series {at}의 name", found)
        values = series.get("values")
        if not isinstance(values, list) or len(values) != len(groups) or not all(number(value) and value >= 0 for value in values):
            found.append(f"series {at}의 values는 groups와 같은 수의 0 이상인 수여야 함")


def _split(figure, found):
    text(figure.get("unit"), 10, "unit", found)
    whole = figure.get("whole")
    if not isinstance(whole, dict) or not number(whole.get("value")) or whole["value"] <= 0:
        found.append("whole의 value는 0보다 큰 수여야 함")
        return
    text(whole.get("label"), LIMITS["label"], "whole의 label", found)
    parts = rows(figure.get("parts"), "parts", 2, 2, found)
    for at, part in enumerate(parts, 1):
        if not isinstance(part, dict) or not number(part.get("value")) or part["value"] < 0:
            found.append(f"parts {at}의 value는 0 이상인 수여야 함")
            return
        text(part.get("label"), LIMITS["label"], f"parts {at}의 label", found)
    if parts and abs(sum(part["value"] for part in parts) - whole["value"]) > 0.0015:
        found.append("parts의 합이 whole과 다름")


def _factor(figure, found):
    if not re.match(r"[a-z]+$", str(figure.get("path") or "")):
        found.append("path에 data/factor.json의 경로 이름을 적음")


CHECKS = {"flow": _flow, "timeline": _timeline, "tiles": _tiles, "matrix": _matrix, "lanes": _lanes,
          "equation": _equation, "bars": _bars, "split": _split, "factor": _factor}
