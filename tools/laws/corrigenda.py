"""관보의 정오표: 어느 법령의 것인지, 언제 실렸는지, 어느 언어본을 고쳤는지.

날짜는 날마다의 연관 문서 기록과 손으로 확인한 목록(sources/corrigenda.json)에서 읽는다. 기록은 CBAM 규정과 개정 규정 (EU) 2025/2083의 것만 담고(cellar.BASES)
언어를 적지 않으므로, 언어와 하위 법령의 정오표는 EUR-Lex의 문서 화면에서 확인하여 그 목록에 적는다. 목록에 없는 새 정오표는 언어를 모르는 것으로 둔다.
"""
import re

from tools.archive import cellar
from tools.common.jsonio import read_json

SOURCE = "sources/corrigenda.json"
NUMBER = re.compile(r"^(3\d{4}[RDL]\d{4})R\(\d+\)$")   # 정오표의 CELEX 번호: 32023R0956R(05)
ENGLISH = "영어"


def book():
    return read_json(SOURCE, {}) or {}


def rows(entries, listed=None):
    """[{"celex", "act"(고친 법령의 CELEX), "date", "languages"(모르면 None)}]: 기록과 목록을 합친 것. 이른 것부터."""
    listed = book().get("rows", []) if listed is None else listed
    tongues = {row["celex"]: row["languages"] for row in listed}
    days = {str(entry.get("celex", "")): str(entry.get("date", "")) for entry in [*listed, *entries]}
    found = [{"celex": celex, "act": hit.group(1), "date": day, "languages": tongues.get(celex)} for celex, day in days.items() if day and (hit := NUMBER.match(celex))]
    return sorted(found, key=lambda row: (row["date"], row["celex"]))


def of(celex, entries):
    """그 법령의 정오표들. 정오표를 확인하지 않은 법령이면 None(없다는 뜻이 아니다)."""
    mine = [row for row in rows(entries) if row["act"] == celex]
    return mine if mine or celex in cellar.BASES or celex in book().get("acts", []) else None


def as_of(celex):
    """목록으로만 확인한 법령이면 확인한 날, 날마다의 기록이 담는 법령이면 빈 글."""
    return "" if celex in cellar.BASES or celex not in book().get("acts", []) else str(book().get("checked", ""))


def spares_english(found):
    """모두 영어본이 아닌 언어본만 고친 것인지. 언어를 모르는 것이 하나라도 있으면 아니다."""
    return bool(found) and all(row["languages"] and ENGLISH not in row["languages"] for row in found)


def tongues(found):
    """고친 언어본들의 이름(겹치는 것은 한 번만)."""
    return list(dict.fromkeys(name for row in found for name in row["languages"] or []))
