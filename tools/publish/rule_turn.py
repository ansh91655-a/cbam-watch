"""날짜가 법령으로 정해진 시행을 미리 적어 두고, 그날이 되면 규제의 단계와 글이 저절로 바뀌게 한다.

규제(data/regulations.json)에 turn을 둔다. 그날 전에는 지금의 모습을, 그날부터는 바뀐 모습을 보여 준다.
  "turn": {
    "date": "2027-01-01",
    "seen": "<이 turn을 적을 때 본 status의 열쇠>",
    "set": {"at": 2, "stage": "시행 중", "tone": "live", "status": "…", "next": "", "nextDate": "", …},   빈 글은 그 값을 지운다
    "event": {연혁의 한 줄: date, text, source, link, basis, evidence, step}                                선택
  }
- 그 뒤에 status가 고쳐졌으면(seen과 다르면) 새로 고친 글을 덮지 않는다. 단계와 다음 일정만 바꾸고, 검사가 알린다.
- 사이트를 만드는 날이 그날이거나 뒤이면 바뀐 모습으로 싣는다. 앞이면 바뀔 값만 turn에 함께 실어, 화면이 날짜를 보고 바꾼다(site/js/rules/turn.js).
- 규제를 고치는 도구(rule_edit)는 그날이 지난 turn을 먼저 자료에 옮겨 적고 나서 고친다(settle).
분석 글은 turn을 적을 때 그날 뒤에도 맞는지 함께 본 것으로 여긴다(그날이 되었다고 '분석이 뒤처짐'으로 알리지 않는다).
"""
import re

from tools.publish import analysis

DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FIELDS = ("at", "stage", "tone", "status", "summary", "next", "nextDate", "nextTitle", "nextSource", "stepNow")
MUST = ("at", "stage", "tone", "status")


def _key(text):
    from tools.publish import glance   # 서로 부르는 모듈이라 쓸 때 읽는다
    return glance.key_of(text)


def overtaken(rule):
    """turn을 적은 뒤에 규제의 설명(status)이 고쳐졌는가. 그러면 turn의 설명은 쓰지 않는다."""
    return bool(rule.get("turn")) and rule["turn"].get("seen") != _key(rule.get("status", ""))


def turned(rule):
    """그날 뒤의 규제. 받은 규제는 고치지 않는다."""
    turn = rule.get("turn")
    if not turn:
        return rule
    after = {key: value for key, value in rule.items() if key != "turn"}
    skip = {"status"} if overtaken(rule) else set()
    for key, value in turn["set"].items():
        if key in skip:
            continue
        if value == "":
            after.pop(key, None)
        else:
            after[key] = value
    event = turn.get("event")
    if event and not any(row["date"] == event["date"] and row["text"] == event["text"] for row in after.get("timeline", [])):
        after["timeline"] = sorted(after.get("timeline", []) + [event], key=lambda row: row["date"])
    if rule.get("analysis") and not analysis.stale(rule):
        after["analysis"] = {**rule["analysis"], "basedOn": analysis.based_on(after)}
    return after


def on(rule, day):
    """그 날짜(YYYY-MM-DD)의 규제"""
    return turned(rule) if rule.get("turn") and rule["turn"]["date"] <= day else rule


def book_on(body, day):
    """자료 전체를 그 날짜의 모습으로"""
    return {**body, "regulations": [on(rule, day) for rule in body.get("regulations", [])]}


def settle(rule, day):
    """그날이 지난 turn을 자료에 옮겨 적는다. 옮겨 적었으면 True."""
    after = on(rule, day)
    if after is rule:
        return False
    rule.clear()
    rule.update(after)
    return True


def differs(before, after):
    """공개용 자료의 두 모습에서 다른 값만. 없어지는 값은 None으로 적는다."""
    return {key: after.get(key) for key in dict.fromkeys([*before, *after]) if before.get(key) != after.get(key)}


def problems(rule):
    """turn의 꼴. 바뀐 뒤의 규제는 규제 자료의 검사가 여느 규제처럼 다시 본다."""
    turn = rule.get("turn")
    if turn is None:
        return []
    if not isinstance(turn, dict) or not DATE.match(str(turn.get("date", ""))) or not isinstance(turn.get("set"), dict):
        return ["turn에는 날짜(date)와 바꿀 값(set)이 있어야 함"]
    found = [f"turn이 바꿀 수 없는 값: {key}" for key in turn["set"] if key not in FIELDS]
    found += [f"turn에 {key}이(가) 없음" for key in MUST if turn["set"].get(key) in (None, "")]
    if turn.get("event") and turn["event"].get("date") != turn["date"]:
        found.append("turn의 연혁(event)은 그날의 일이어야 함")
    return found
