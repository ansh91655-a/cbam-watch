"""값을 쌓거나 흩어 보이는 그림의 꼴: 더하고 빼는 셈(waterfall), 해마다의 몫(stairs), 값의 분포(spread). 꼴의 설명은 figures/__init__.py에 있다."""
import re

from tools.publish.figures.check import LIMITS, number, rows, text

NEAR = 0.0015      # 반올림한 값끼리 더할 때 눈감아 주는 차이


def _waterfall(figure, found):
    text(figure.get("unit"), LIMITS["value"], "unit", found)
    level, totals = 0.0, 0
    for at, step in enumerate(rows(figure.get("steps"), "steps", 2, 8, found), 1):
        name = f"steps {at}"
        if not isinstance(step, dict) or number(step.get("value")) == number(step.get("total")):
            found.append(f"{name}에는 value와 total 가운데 하나만 수로 적음")
            return
        text(step.get("label"), LIMITS["label"], f"{name}의 label", found)
        text(step.get("text"), LIMITS["text"], f"{name}의 text", found, needed=False)
        if number(step.get("value")):
            level += step["value"]
            if level < -NEAR:
                found.append(f"{name}까지의 합이 0보다 작음")
        else:
            totals += 1
            if at == 1:
                level = float(step["total"])
            elif abs(step["total"] - level) > NEAR:
                found.append(f"{name}의 total이 앞의 합과 다름({step['total']}, {round(level, 4)})")
    if not totals:
        found.append("total이 하나도 없음")


def _stairs(figure, found):
    if not re.match(r"[a-z]+$", str(figure.get("path") or "")):
        found.append("path에 data/factor.json의 경로 이름을 적음")
    text(figure.get("free"), LIMITS["label"], "free", found)
    text(figure.get("pay"), LIMITS["label"], "pay", found)


def _spread(figure, found):
    if not re.match(r"[a-z]{2,5}$", str(figure.get("origin") or "")):
        found.append("origin에 data/spread.json의 원산지를 적음")
    if figure.get("sector") is not None and not re.match(r"[a-z]+$", str(figure["sector"])):
        found.append("sector에 부문의 이름을 적음")


CHECKS = {"waterfall": _waterfall, "stairs": _stairs, "spread": _spread}
