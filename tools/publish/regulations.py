"""규제별 진행 상황(data/regulations.json)을 검사하고, 사이트에 실을 모양으로 바꾼다.

검사: python -m tools.publish.regulations            (문제가 있으면 0이 아닌 값으로 끝난다)
규제에는 분석 글(analysis: 배경, 주요 내용, 쟁점과 정세, 실무에서 볼 점)을 둘 수 있다. 그 꼴과 근거의 검사는 tools/publish/analysis.py가 한다.
한 규제의 연혁은 사건마다 근거를 가진다.
 - basis "stored": 모아 둔 공식 자료와 맞춰 본 것. evidence에 어느 자료의 무엇과 맞추는지 적으며, 이 도구가 실제로 맞춰 본다.
   글 파일(path)은 모아 둔 공식 기록(collected/archive), 게시 데이터(data), 원문 대장이 받아 둔 문서의 글(originals/text) 가운데 하나여야 한다.
 - basis "web":    공식 화면을 읽고 확인한 것(자동으로 받을 수 없는 화면). checkedOn에 확인한 날을 적는다.
 - basis "press":  공식 발표가 없어 언론 보도로만 아는 것. 글에 '보도'라는 말이 있어야 하고, 사이트에서도 따로 표시한다.
규제가 어느 절차를 따르고 지금 그 절차의 어느 단계인지(procedure, 연혁의 step, stepNow, stepNotes, procedureNote)는 tools/publish/rule_steps.py가 검사하고,
사이트에 실을 때 단계마다의 상태를 셈해 붙인다(progress). 절차의 단계는 data/procedures.json에 있다.
날짜가 정해진 시행은 turn에 미리 적어 두어 그날 단계와 글이 저절로 바뀌게 한다(tools/publish/rule_turn.py).
여러 기관이 함께 맡는 단계(자문 의견)의 사건에는 그 일을 한 기관을 by에 적는다(advisory, auditors). 기관별 최근 활동을 이것으로 가른다.
"""
import pathlib
import re
import sys

from tools.check import style_check, term_check
from tools.common.jsonio import read_json, today
from tools.publish import analysis, glance, rule_dates, rule_steps, rule_turn, rulemap

SOURCE = "data/regulations.json"
ARCHIVE = pathlib.Path("collected/archive")
# 근거로 댈 수 있는 글이 있는 곳: 모아 둔 공식 기록, 게시 데이터, 원문 대장이 받아 둔 문서에서 뽑은 글
STORED = (ARCHIVE, pathlib.Path("data"), pathlib.Path("originals/text"))
DATE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")
BASES = {"stored", "web", "press"}
TEXT_FIELDS = ["summary", "status", "next", "nextTitle"]
RELATED_LIMIT = 8
FIGURES = {"cbam-factor"}  # 규제 화면에 붙일 수 있는 그림(site/js/views/rules/figure.js와 같은 이름)
TOOLS = {"calc", "ukcalc", "countries"}  # 규제 화면에서 이어 줄 수 있는 도구(site/js/views/rules/tool.js와 같은 이름)


def evidence_problem(evidence, date):
    """근거가 모아 둔 자료와 맞는지 본다. 맞으면 빈 글, 아니면 사유."""
    if not isinstance(evidence, dict):
        return "근거(evidence)가 없음"
    if "index" in evidence:
        entries = read_json(ARCHIVE / f"{evidence['index']}.json", {}).get("entries", [])
        where = evidence.get("where", {})
        if not where:
            return "근거에 찾을 값(where)이 없음"
        if not any(all(str(entry.get(key, "")) == str(value) for key, value in where.items()) for entry in entries):
            return f"{evidence['index']} 목록에 {where}에 맞는 줄이 없음"
        return ""
    if "path" in evidence:
        path = pathlib.Path(evidence["path"])
        if not any(folder in path.parents for folder in STORED):
            return "근거 파일이 모아 둔 자료가 아님"
        if not path.exists():
            return f"근거 파일이 없음: {path}"
        # 찾을 글은 목록으로 적는다(글 하나를 그냥 적으면 글자 하나하나를 찾게 되어 무엇이든 맞는 것으로 나온다)
        for key in ("contains", "lacks"):
            if key in evidence and not (isinstance(evidence[key], list) and all(isinstance(phrase, str) and phrase for phrase in evidence[key])):
                return f"근거의 {key}는 글의 목록이어야 함"
        if "lines" in evidence and not (isinstance(evidence["lines"], list) and all(
                isinstance(group, list) and group and all(isinstance(phrase, str) and phrase for phrase in group) for group in evidence["lines"])):
            return "근거의 lines는 글 묶음의 목록이어야 함"
        text = path.read_text(encoding="utf-8")
        flat = " ".join(text.split())   # PDF에서 뽑은 글은 문장 가운데서 줄이 바뀐다
        missing = [phrase for phrase in evidence.get("contains", []) if phrase not in text and " ".join(phrase.split()) not in flat]
        present = [phrase for phrase in evidence.get("lacks", []) if phrase.lower() in text.lower()]  # '그런 조항이 없음'의 근거
        # lines: 묶음마다 그 글들이 한 줄에 함께 있어야 한다(칸별로 한 줄씩 적은 대조 문서에서 "의회 칸에 이 말이 있다"를 확인할 때 쓴다)
        rows = text.split("\n")
        apart = [group for group in evidence.get("lines", []) if not any(all(phrase in row for phrase in group) for row in rows)]
        if not evidence.get("contains") and not evidence.get("lacks") and not evidence.get("lines"):
            return "근거에 찾을 글(contains, lines)이나 없어야 할 글(lacks)이 없음"
        if missing:
            return f"근거 파일에 없는 글: {missing}"
        if apart:
            return f"근거 파일에서 한 줄에 함께 있지 않은 글: {apart}"
        return f"근거 파일에 없어야 할 글이 있음: {present}" if present else ""
    return "근거의 꼴을 알 수 없음"


def text_problems(text, term_index):
    found = [f"표기 규칙({hit['rule']}: {hit['sample']})" for hit in style_check.check(text) if hit["hard"]]
    found += [f"쓰지 않는 용어({hit['avoid']} → {hit['use']})" for hit in term_check.check(text, term_index) if hit["hard"]]
    return found


def position_problems(rule, term_index, kinds):
    """기관별 입장 비교표(positions)의 문제. 표가 없으면 빈 목록.

    표는 기관의 목록(parties: key, name, source, link)과 줄의 목록(rows: topic과 기관 key마다의 칸)이다.
    칸은 {"text": 글, "evidence": 근거}이고, 그 기관의 문서가 다루지 않는 줄은 칸을 비운다(없거나 text가 빈 글).
    """
    table = rule.get("positions")
    if table is None:
        return []
    where, found = f"규제 {rule.get('id')} 비교표", []
    parties = table.get("parties", [])
    keys = [party.get("key") for party in parties]
    if len(keys) < 2 or len(set(keys)) != len(keys) or not DATE.match(str(table.get("asOf", ""))):
        found.append((where, "기관이 둘보다 적거나 겹치거나, 기준일(asOf)이 날짜가 아님"))
    for party in parties:
        if not party.get("name") or not party.get("source") or not str(party.get("link", "")).startswith("https://"):
            found.append((where, f"기관의 이름, 문서 이름, 주소(https)가 온전하지 않음: {party.get('key')}"))
    found += [(where, problem) for problem in text_problems(str(table.get("note", "")), term_index)]
    for extra in table.get("also", []) or []:  # 함께 대조한 문서
        if not str(extra.get("text", "")).strip() or not str(extra.get("link", "")).startswith("https://"):
            found.append((where, "함께 대조한 문서(also)의 이름이나 주소(https)가 온전하지 않음"))
    if not table.get("rows"):
        found.append((where, "줄이 없음"))
    for row in table.get("rows", []):
        spot = f"{where} '{row.get('topic', '')}'"
        if not str(row.get("topic", "")).strip():
            found.append((spot, "줄의 이름(topic)이 비어 있음"))
        if not any(str((row.get(key) or {}).get("text", "")).strip() for key in keys):
            found.append((spot, "칸이 모두 비어 있음"))
        for key in keys:
            cell = row.get(key) or {}
            if not str(cell.get("text", "")).strip():
                continue
            found += [(f"{spot} {key}", problem) for problem in text_problems(cell["text"], term_index)]
            problem = evidence_problem(cell.get("evidence"), "") if "evidence" in kinds else ""
            if problem:
                found.append((f"{spot} {key}", "근거 어긋남: " + problem))
    return found


def next_source_problems(rule):
    """다음 일정의 날짜를 알려 준 출처(nextSource)의 꼴. 일정 화면은 이 출처를 그 날짜의 출처로 보여 준다(없으면 규제의 첫 링크).

    언론 보도로만 아는 날짜는 첫 링크의 공식 문서에 적혀 있지 않다. 그런 일정에 공식 문서가 출처로 붙지 않도록,
    다음 일정의 글이나 이름에 '보도'가 있으면 그 보도를 출처로 꼭 적게 한다.
    """
    source = rule.get("nextSource")
    press = bool(rule.get("nextDate")) and "보도" in f"{rule.get('next', '')} {rule.get('nextTitle', '')}"
    if source is None:
        return ["보도에 기댄 다음 일정에는 그 날짜를 알려 준 출처(nextSource)가 있어야 함(rule_edit set --next-source \"<매체 이름> 보도\" --next-link \"<그 보도의 주소>\")"] if press else []
    if not isinstance(source, dict) or not str(source.get("text", "")).strip() or not str(source.get("url", "")).startswith("https://"):
        return ["다음 일정의 출처(nextSource)는 이름(text)과 주소(url, https)를 가져야 함"]
    if press and "보도" not in source["text"]:
        return ["보도에 기댄 다음 일정의 출처 이름(nextSource.text)에는 '보도'가 있어야 함"]
    return []


def problems(body, term_index=None, kinds=("format", "evidence")):
    """자료 전체의 문제를 (어디, 무엇) 목록으로 돌려준다.

    kinds로 볼 것을 고른다. "format"은 자료의 꼴과 글의 표기, "evidence"는 연혁의 근거가 모아 둔 자료와 맞는지다.
    모아 둔 자료는 날마다 바뀌므로(예: 새 판결이 올라옴) 근거가 어긋난 것은 사이트 만들기를 멈추지 않고 점검 결과로만 알린다.
    """
    term_index = term_index or term_check.load()
    found = []
    if not DATE.match(str(body.get("asOf", ""))):
        found.append(("머리", "기준일(asOf)이 날짜가 아님"))
    groups = [group.get("code") for group in body.get("groups", [])]
    procedures = rule_steps.load_kinds()   # 절차의 이름 → 절차(data/procedures.json)
    for group in body.get("groups", []):
        for field in ("name", "about"):
            found += [(f"묶음 {group.get('code')}", problem) for problem in text_problems(str(group.get(field, "")), term_index)]
    seen = set()
    for rule in body.get("regulations", []):
        where = f"규제 {rule.get('id')}"
        if not rule.get("id") or rule["id"] in seen or not re.match(r"^[a-z0-9-]+$", rule["id"]):
            found.append((where, "id가 없거나 겹치거나 소문자·숫자·붙임표가 아님"))
        seen.add(rule.get("id"))
        if rule.get("group") not in groups:
            found.append((where, f"없는 묶음: {rule.get('group')}"))
        for field in ("name", "official", "kind", "stage", "summary", "status"):
            if not str(rule.get(field, "")).strip():
                found.append((where, f"{field}이(가) 비어 있음"))
        path, at = rule.get("path", []), rule.get("at")
        if path and not (isinstance(at, int) and 0 <= at < len(path)):
            found.append((where, "단계 위치(at)가 단계 목록(path) 밖임"))
        if rule.get("nextDate") and not DATE.match(str(rule["nextDate"])):
            found.append((where, "다음 일정 날짜(nextDate)가 날짜가 아님"))
        found += [(where, problem) for problem in next_source_problems(rule)]
        for field in TEXT_FIELDS:
            found += [(f"{where} {field}", problem) for problem in text_problems(str(rule.get(field, "")), term_index)]
        timeline = rule.get("timeline", [])
        if not timeline:
            found.append((where, "연혁이 비어 있음"))
        if [event.get("date", "") for event in timeline] != sorted(event.get("date", "") for event in timeline):
            found.append((where, "연혁이 날짜순이 아님"))
        for event in timeline:
            spot = f"{where} {event.get('date')}"
            if not DATE.match(str(event.get("date", ""))):
                found.append((spot, "날짜가 아님"))
            if not str(event.get("link", "")).startswith("https://") or not event.get("source"):
                found.append((spot, "원문 주소(https)나 출처 이름이 없음"))
            found += [(spot, problem) for problem in text_problems(str(event.get("text", "")), term_index)]
            basis = event.get("basis")
            if basis not in BASES:
                found.append((spot, f"근거 종류가 {sorted(BASES)} 가운데 하나가 아님"))
            elif basis == "stored":
                problem = evidence_problem(event.get("evidence"), event.get("date")) if "evidence" in kinds else ""
                if problem:
                    found.append((spot, "근거 어긋남: " + problem))
            else:
                if not DATE.match(str(event.get("checkedOn", ""))):
                    found.append((spot, "확인한 날(checkedOn)이 없음"))
                if basis == "press" and "보도" not in str(event.get("text", "")):
                    found.append((spot, "언론 보도로만 아는 일인데 글에 '보도'라는 말이 없음"))
        for link in rule.get("links", []):
            if not str(link.get("url", "")).startswith("https://") or not link.get("text"):
                found.append((where, f"링크가 온전하지 않음: {link}"))
        if rule.get("figure") and rule["figure"] not in FIGURES:
            found.append((where, f"모르는 그림 이름: {rule['figure']}"))
        if rule.get("tool") and rule["tool"] not in TOOLS:
            found.append((where, f"모르는 도구 이름: {rule['tool']}"))
        found += position_problems(rule, term_index, kinds)
        found += rule_steps.problems(rule, procedures, lambda text: text_problems(text, term_index), evidence_problem, kinds)
        found += analysis.problems(rule, lambda text: text_problems(text, term_index), kinds)
        shape = rule_turn.problems(rule) if "format" in kinds else []
        found += [(where, problem) for problem in shape]
        if rule.get("turn") and not shape:   # 그날 뒤의 모습도 여느 규제처럼 본다. 지금의 모습에서 이미 나온 문제는 되풀이하지 않는다
            after = problems({**body, "regulations": [rule_turn.turned(rule)]}, term_index, kinds)
            found += [(f"{spot}(바뀐 뒤)", problem) for spot, problem in after if (spot, problem) not in found]
    return found if "format" in kinds else [row for row in found if row[1].startswith("근거 어긋남")]


def related_items(rule, items):
    """이 규제와 이어진 소식의 id. 출처 코드가 같거나 제목·요약에 정해 둔 낱말이 든 소식을 새 것부터 고른다."""
    related = rule.get("related", {})
    sources, words, fixed, skip = set(related.get("sources", [])), related.get("words", []), related.get("items", []), related.get("skip", [])
    picked = []
    for item in items:
        if item.get("id") in skip:   # 출처는 같으나 다른 규제를 다룬 소식
            continue
        text = f"{item.get('title', '')} {item.get('summary', '')}"
        if item.get("id") in fixed or item.get("sourceCode") in sources or any(word in text for word in words):
            picked.append(item)
    picked.sort(key=lambda item: str(item.get("published") or ""), reverse=True)
    return [item["id"] for item in picked[:RELATED_LIMIT]]


def _public_rule(rule, items, short, procedures, acts):
    """규제 하나를 사이트에 실을 모양으로"""
    row = {key: value for key, value in rule.items() if key not in ("related", "timeline", "analysis", "changedOn", "turn") + rule_steps.FIELDS}
    row["timeline"] = [{"date": event["date"], "text": event["text"], "source": event["source"], "link": event["link"],
                        **({"press": True} if event.get("basis") == "press" else {}),
                        **({"by": event["by"]} if event.get("by") else {})} for event in rule.get("timeline", [])]
    if rule.get("procedure") in procedures:  # 세부 절차: 단계마다의 상태와 그 단계의 사건(연혁에서의 차례 번호)
        row["progress"] = rule_steps.progress(rule, procedures[rule["procedure"]])
    else:
        row.pop("procedure", None)
    if rule.get("positions"):  # 비교표: 칸의 근거는 빼고 글만 싣는다
        keys = [party.get("key") for party in rule["positions"].get("parties", [])]
        row["positions"] = {**rule["positions"], "rows": [{"topic": line.get("topic", ""), **{key: {"text": (line.get(key) or {}).get("text", "")} for key in keys}}
                                                         for line in rule["positions"].get("rows", [])]}
    if rule.get("analysis"):  # 분석 글: 자료의 파일 경로는 빼고, 규제가 그 뒤에 달라졌는지를 함께 싣는다
        row["analysis"] = analysis.public(rule)
    row["relatedItems"] = related_items(rule, items)
    dates = rule_dates.of(rule, acts) or rule_dates.from_steps(row)
    if dates:  # 채택, 관보 게재, 발효, 적용 시작의 날짜: 받아 둔 원문에서 읽은 것. 원문이 없으면 연혁의 단계에서 읽는다
        row["dates"] = dates
    return glance.attach(row, rule, short)


def public(body, items, short=None, day=None):
    """사이트에 실을 모양. 안에서만 쓰는 값(근거, 확인한 날, 소식 고르는 조건)은 뺀다. short는 한눈에 보는 짧은 글(glance.py)이다.

    날짜가 정해진 시행(turn)이 있는 규제에는, 그날부터 바뀔 값을 turn에 함께 싣는다: {"date", "set": {바뀌는 값}}. day(만드는 날)가 그날이거나 뒤이면 바뀐 모습만 싣는다.
    """
    short = glance.load() if short is None else short
    procedures, acts, rules = rule_steps.load_kinds(), rule_dates.record(), []
    for rule in rule_turn.book_on(body, day or today())["regulations"]:
        row = _public_rule(rule, items, short, procedures, acts)
        if rule.get("turn"):
            row["turn"] = {"date": rule["turn"]["date"], "set": rule_turn.differs(row, _public_rule(rule_turn.turned(rule), items, short, procedures, acts))}
        rules.append(row)
    return {"asOf": body.get("asOf", ""), "groups": body.get("groups", []), "areas": glance.areas(short), "map": rulemap.public(rulemap.load(), rules), "regulations": rules}


def main(argv):
    body = read_json(argv[0] if argv else SOURCE, None)
    if body is None:
        print("자료를 읽지 못함")
        return 1
    found = problems(body)
    for where, what in found:
        print(f"문제: {where}: {what}")
    kinds = {}
    for rule in body.get("regulations", []):
        for event in rule.get("timeline", []):
            kinds[event.get("basis")] = kinds.get(event.get("basis"), 0) + 1
    written = [rule for rule in body.get("regulations", []) if rule.get("analysis")]
    print(f"규제 {len(body.get('regulations', []))}건, 연혁 {sum(kinds.values())}줄(근거별 {kinds}), 분석 {len(written)}건(규제가 바뀐 뒤 그대로인 것 {sum(analysis.stale(rule) for rule in written)}건), 문제 {len(found)}건")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
