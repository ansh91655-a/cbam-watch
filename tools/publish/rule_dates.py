"""규제가 가리키는 EU 법령의 날짜: 채택, 관보 게재, 발효, 적용 시작, 그 뒤의 개정·정정 규정과 정오표. 사람이 적지 않고 받아 둔 원문과 기록에서 읽는다.

- 채택일은 제목 아래의 'of 10 December 2025', 게재일은 관보의 머리에 적힌 날이다. 통합본에는 이 둘이 없으므로 처음 관보에 실린 글(eu-earlier)을 먼저 본다.
- 조문마다 적용일이 다른 법령(CBAM 규정 제36조)은 처음 적용된 날 뒤에 적용이 시작되는 날들을 later에 따로 담는다. 개정으로 바뀌므로 통합본에서 읽는다.
- 고친 규정의 원문을 받아 두지 않았으면 게재일(published)은 빈 글로 두고, 고쳤다는 사실은 그대로 싣는다.
- 관보의 정오표(tools/laws/corrigenda.py)는 corrigenda에 날짜의 목록으로 담는다. 확인했고 없으면 빈 목록, 확인하지 않은 법령이면 None이다.
  corrigendaIn은 같은 차례로 적은 고친 언어본(모르면 None), corrigendaAsOf는 손으로 확인한 날(날마다의 기록이 담는 법령이면 빈 글)이다.
- 발효일은 'on the third day following that of its publication' 같은 조문으로 센다. 적용 시작일이 따로 적혀 있지 않으면 발효한 날부터 적용된다.
"""
import datetime
import pathlib
import re

from tools.archive import consolidated
from tools.common.jsonio import read_json
from tools.laws import corrigenda, currency

FOLDERS = ("collected/archive/pages/eu-earlier", "collected/archive/pages/eu-acts")
MONTHS = {name: index + 1 for index, name in enumerate("January February March April May June July August September October November December".split())}
LONG = r"(\d{1,2}) (" + "|".join(MONTHS) + r") (\d{4})"
AFTER = {"on the day": 1, "on the third day": 3, "on the twentieth day": 20}
CURRENT = {"32023R0956": "collected/archive/pages/eu-fulltext/cbam-consolidated.txt"}   # 조문마다 적용일이 다른 법령의 통합본
HEAD = 24   # 제목과 게재일을 찾아 볼 줄 수


def _iso(hit):
    return f"{hit.group(3)}-{MONTHS[hit.group(2)]:02d}-{int(hit.group(1)):02d}"


def _text(celex):
    for folder in FOLDERS:
        path = pathlib.Path(folder) / f"{celex}.txt"
        if path.is_file():
            return path.read_text(encoding="utf-8")
    return ""


def read(text):
    """원문 하나에서 읽은 날짜: {"adopted", "published", "force", "applies"}. 찾지 못한 것은 빈 글이다."""
    head = text.splitlines()[:HEAD]
    adopted = next((_iso(hit) for line in head if (hit := re.match(r"of " + LONG + r"\b", line))), "")
    published = next((f"{hit.group(3)}-{int(hit.group(2)):02d}-{int(hit.group(1)):02d}" for line in head if (hit := re.match(r"(\d{1,2})\.(\d{1,2})\.(\d{4})$", line.strip()))), "")
    entry = re.search(r"This Regulation shall enter into force (on the(?: \w+)? day) following that of its publication", text)
    force = ""
    if published and entry and entry.group(1) in AFTER:
        force = (datetime.date.fromisoformat(published) + datetime.timedelta(days=AFTER[entry.group(1)])).isoformat()
    applies = re.search(r"^(?:\d+\. )?(?:It|This Regulation) shall apply from " + LONG, text, re.M)
    return {"adopted": adopted, "published": published, "force": force, "applies": _iso(applies) if applies else ""}


def later(text, start):
    """일부 조문이 start보다 늦게 적용되는 날들(이른 것부터). 'Articles 5, 10 … shall apply from 31 December 2024' 꼴의 줄을 읽는다."""
    days = {_iso(hit) for hit in re.finditer(r"^(?:►\w+ )?Articles? \d.* shall apply from " + LONG, text, re.M)}
    return sorted(day for day in days if start and day > start)


def record():
    """EU 법령 데이터베이스의 기록에 있는 줄들."""
    return (read_json(consolidated.RELATED, {}) or {}).get("entries", [])


def corrected(celex, entries):
    """그 법령의 정오표: 관보에 실린 날들(이른 것부터), 고친 언어본, 확인한 날. 확인하지 않은 법령이면 날들이 None이다(없다는 뜻이 아니다)."""
    found = corrigenda.of(celex, entries)
    return {"corrigenda": None if found is None else [row["date"] for row in found], "corrigendaIn": [row["languages"] for row in found or []], "corrigendaAsOf": corrigenda.as_of(celex)}


# 원문을 받아 두지 않은 규제의 날짜를 절차의 단계에서 읽을 때 보는 단계들(앞의 것이 먼저다)
STEPS = {"adopted": ("act", "adoption", "joint", "conclusion", "council-decision", "signature"), "published": ("publication",), "applies": ("application", "force", "entry")}


def from_steps(row):
    """시행된 규제의 날짜를 공개용 자료(progress와 timeline)에서 읽는다. 영국의 법률이나 EEA 편입처럼 of()가 읽을 원문이 없는 것이 시행된 뒤 날짜 표에서 빠지지 않게 한다.

    적용이 시작된 날이 연혁에 없으면 None. 개정 기록과 정오표를 받지 않는 법령이므로 after와 corrigenda는 None이다(화면은 '없음'이라고 적지 않는다).
    """
    days = {step["key"]: max(row["timeline"][at]["date"] for at in step["events"]) for step in (row.get("progress") or {}).get("steps", []) if step.get("events")}
    found = {name: next((days[key] for key in keys if key in days), "") for name, keys in STEPS.items()}
    return {**found, "force": "", "later": [], "after": None, "corrigenda": None, "corrigendaIn": [], "corrigendaAsOf": ""} if row.get("tone") == "live" and found["applies"] else None


def of(rule, entries=None):
    """규제의 첫 법령의 날짜와 그 뒤의 개정·정정 규정, 정오표. 원문이 없으면 None. entries는 record()의 결과."""
    first = re.search(r"\(EU\) (\d{4})/(\d+)", str(rule.get("official", "")))
    if not first:
        return None
    celex = f"3{first.group(1)}R{int(first.group(2)):04d}"
    text = _text(celex)
    dates = read(text) if text else {}
    if not dates.get("published"):
        return None
    entries = record() if entries is None else entries
    after = [{"by": row["by"], "verb": row["verb"], "only": row["only"], "published": read(_text(row["celex"])).get("published", "")} for row in currency.changes(entries) if row["target"] == f"{first.group(1)}/{int(first.group(2))}"]
    current = pathlib.Path(CURRENT.get(celex, ""))
    return {**dates, "later": later(current.read_text(encoding="utf-8"), dates["applies"]) if current.is_file() else [], "after": after, **corrected(celex, entries)}
