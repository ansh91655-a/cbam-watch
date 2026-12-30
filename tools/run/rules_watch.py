"""규제 진행 상황에 쓰는 공식 기록이 지난번에 본 뒤로 달라졌는지 찾는다.

쓰는 법: python -m tools.run.rules_watch            달라진 것을 JSON으로 찍는다(달라진 것이 있어도 0으로 끝난다)
        python -m tools.run.rules_watch --accept   지금 상태를 '본 것'으로 적는다(규제 자료에 반영한 뒤에 돌린다)
        달라진 것에 doubt가 붙어 있으면 기록의 날짜가 문서 번호의 차례와 어긋난 것이다. 다른 공식 문서로 날짜를 확인하기 전에는 반영하지 않는다.
        '지난 다음 일정'은 --accept로 없어지지 않는다. 규제의 단계와 다음 일정을 고치면 없어진다.
보는 것: 유럽의회 절차의 사건·단계·예정 일정, 집행위 의견수렴의 단계, EU 법령 데이터베이스의 연관 문서와 법원 사건,
        집행위 보도자료, 영국 법령, 영국 정부 자료, 미국 연방관보 공고. 본 것은 data/rules-seen.json에 적는다.
"""
import argparse
import json
import sys

from tools.archive import chronology
from tools.common.jsonio import read_json, stamp, today, write_json
from tools.publish import rule_turn

ARCHIVE = "collected/archive/"
OVERDUE = "지난 다음 일정"
SEEN = "data/rules-seen.json"


def entries(name):
    return read_json(f"{ARCHIVE}{name}.json", {}).get("entries", [])


def report(name):
    return read_json(f"{ARCHIVE}{name}.json", {}).get("report", {})


def snapshot():
    """기록마다 {열쇠: 값}의 꼴로 지금 상태를 모은다. 값이 바뀌면 달라진 것으로 본다."""
    procedures = {reference: info for reference, info in report("ep-oeil").get("procedures", {}).items() if isinstance(info, dict)}
    return {
        "의회 절차의 사건": {f"{row['procedure']} {row['date']} {row['event']}": row.get("reference", "") for row in entries("ep-oeil")},
        "의회 절차의 단계": {reference: info.get("status", "") for reference, info in procedures.items()},
        "의회 절차의 예정 일정": {reference: "; ".join(f"{row['date']} {row['subject']}" for row in info.get("forecasts", [])) for reference, info in procedures.items()},
        "집행위 의견수렴": {f"{row['id']} {row['title']}": "; ".join(f"{item['stage']}/{item['feedback']}/{item['start'][:10]}~{item['end'][:10]}" for item in row.get("statuses", []))
                      for row in entries("ec-hys")},
        "법령 데이터베이스의 연관 문서": {row["celex"]: f"{row.get('date', '')} {row.get('title', '')[:120]}" for row in entries("eur-lex-related")},
        "법원 사건 문서": dict(read_json(f"{ARCHIVE}report/eur-lex-related.json", {}).get("result", {}).get("cases", {})),
        "집행위 보도자료": {row["reference"]: f"{row['date']} {row['title'][:120]}" for row in entries("ec-press")},
        "영국 법령": {row["number"]: row["title"] for row in entries("uk-legislation")},
        "영국 정부 자료": {row["key"]: " | ".join(part for part in (row.get("title", "")[:100], row.get("note", "")[:80], row.get("closes", "")) if part)
                     for row in entries("uk-govuk") if row.get("key")},
        "미국 연방관보": {row["number"]: f"{row['date']} {row['title'][:120]}" for row in entries("us-fedreg")},
    }


def changes(before, now):
    """(기록, 열쇠, 전 값, 지금 값)의 목록. 새로 생긴 것은 전 값이 None, 사라진 것은 지금 값이 None이다."""
    found = []
    for group, rows in now.items():
        old = before.get(group, {})
        if not rows and old:  # 기록을 통째로 읽지 못한 날은 '모두 사라짐'으로 보지 않는다
            found.append({"group": group, "key": "(기록 전체)", "before": f"{len(old)}건", "now": None})
            continue
        for key, value in rows.items():
            if key not in old:
                found.append({"group": group, "key": key, "before": None, "now": value})
            elif old[key] != value:
                found.append({"group": group, "key": key, "before": old[key], "now": value})
        found += [{"group": group, "key": key, "before": old[key], "now": None} for key in old if key not in rows]
    return found


def with_doubts(found):
    """달라진 의회 사건 가운데 날짜를 믿기 어려운 것에 까닭(doubt)을 붙인다. 그런 사건은 다른 공식 문서로 날짜를 확인하기 전에는 반영하지 않는다."""
    rows = entries("ep-oeil")
    doubtful = {f"{rows[at]['procedure']} {rows[at]['date']} {rows[at]['event']}": why for at, why in chronology.doubts(rows).items()}
    return [{**row, "doubt": doubtful[row["key"]]} if row["group"] == "의회 절차의 사건" and row["now"] is not None and row["key"] in doubtful else row for row in found]


def overdue(rules, day):
    """다음 일정(nextDate)이 지났는데 그대로인 규제. 그날의 일은 그날 늦게 일어나기도 하므로 다음 날부터 본다. 공식 기록에 새 줄이 없어도(시행일이 된 것 따위) 규제 갱신이 단계를 고치게 한다."""
    return [{"group": OVERDUE, "key": rule["id"], "before": str(rule.get("next", "")), "now": f"다음 일정({rule['nextDate']})이 지남"}
            for rule in (rule_turn.on(one, day) for one in rules) if len(str(rule.get("nextDate", ""))) == 10 and rule["nextDate"] < day]


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--accept", action="store_true")
    args = parser.parse_args(argv)
    now = snapshot()
    seen = read_json(SEEN, None)
    if args.accept or seen is None:
        write_json(SEEN, {"acceptedAt": stamp(), "seen": now})
        print(json.dumps({"accepted": True, "groups": {group: len(rows) for group, rows in now.items()}}, ensure_ascii=False))
        return 0
    found = with_doubts(changes(seen.get("seen", {}), now)) + overdue(read_json("data/regulations.json", {}).get("regulations", []), today())
    print(json.dumps({"since": seen.get("acceptedAt", ""), "count": len(found), "changes": found}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
