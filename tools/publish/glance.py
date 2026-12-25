"""규제를 한눈에 보이게 하는 짧은 글(data/glance.json)을 검사하고, 규제 자료에 붙인다.

규제 하나의 자리(rules.<규제 id>)에 적는 것:
 - gist   무엇을 정하는 규제인지 한 줄(끝맺지 않은 구). 단계나 날짜가 바뀌어도 그대로인 말로 적는다('제안', '개정안'처럼 단계에 매인 말은 검사가 막는다)
 - area   어느 업무의 규정인지(AREAS). 공개 자료에 실어 자료를 가져다 쓰는 쪽이 나눌 수 있게 한다(규제 화면의 갈래는 data/rulemap.json이 정한다)
 - facts  핵심 수치와 날짜 둘에서 넷: {value, label, note}. 수와 날짜는 그 규제의 글(현재 상황, 개요, 분석, 연혁)에 있어야 한다
 - who    누구에게 무엇이 달라지는지: {role(ROLES), text}
 - figure 그 규제를 설명하는 해설서의 그림("장.절"). 없으면 적지 않는다
 - heads  분석 글의 문단마다의 요지. 문단 글의 열쇠(key_of) → 요지 한 구

문단이나 규제가 바뀌면 짧은 글이 틀린 말이 될 수 있다. 그래서 요지는 문단의 글자에서 만든 열쇠에 붙이고(문단을 고치면 요지가 저절로 떨어진다),
핵심 수치는 규제의 글에서 더는 찾을 수 없으면 싣지 않는다. 규제의 단계가 적을 때(stage)와 달라졌으면 '채택 전'처럼 단계에 매인 말이 든 것도 싣지 않는다.
규제가 바뀐 뒤에도 그대로인 글은 상태 점검(tools/run/rules_health.py)이 알린다. 넣을 때 그 규제의 단계, 설명, 연혁에서 만든 열쇠(basis)를 함께 적어 두고 지금 것과 견준다. 다시 보고 고칠 것이 없으면 같은 글을 put으로 다시 넣는다. 떨어진 것이 있어도 화면은 문단을 그대로 보여 주므로 사이트 만들기는 멈추지 않는다.

쓰는 법:
  python -m tools.publish.glance                       전체 검사(문제가 있으면 1로 끝난다)
  python -m tools.publish.glance show --id <규제>      그 규제의 글과, 문단마다의 자리(background.1)와 요지
  python -m tools.publish.glance get --id <규제> --out g.json   그 규제에 적은 것을 고쳐 넣을 수 있는 꼴로 꺼낸다(요지가 떨어진 문단은 빈 글로 나온다)
  python -m tools.publish.glance check --file g.json   파일에 적은 것만 검사. 꼴은 {"<규제 id>": {gist, area, facts, who, figure, heads: {"content.1": "…"}}}
  python -m tools.publish.glance put --file g.json     검사를 통과하면 data/glance.json에 넣는다(적은 규제만 바뀐다)
"""
import argparse
import hashlib
import json
import re
import sys

from tools.check import fact_check, term_check, ui_words
from tools.common.jsonio import read_json, today, write_json

SOURCE = "data/glance.json"
RULES = "data/regulations.json"
AREAS = {"base": "제도의 기본", "emissions": "배출량 산정", "verify": "검증", "declare": "신고·등록·통관", "cost": "인증서와 비용", "fund": "재원과 지원", "abroad": "다른 나라와의 관계", "dispute": "분쟁과 통상"}
ROLES = {"maker": "한국의 생산자·수출자", "importer": "EU 수입자·CBAM 신고인", "uk": "영국 수입자", "verifier": "검증기관"}
LONG = {"gist": 46, "value": 14, "label": 18, "note": 24, "who": 44, "head": 42}   # 글자 수의 한도
FACTS = (2, 4)
PENDING = re.compile(r"제안|채택|협상|합의|초안|개정안|미확인|아직")   # 규제의 단계가 바뀌면 틀린 말이 되기 쉬운 말
ENDING = re.compile(r"(니다|세요|어요|이다|한다|된다|있다|없다)\.?$|\.$")   # 구로 적는다: 문장으로 끝맺지 않는다


def load():
    """규제마다의 짧은 글: {규제 id: 글}"""
    return read_json(SOURCE, {}).get("rules", {})


def key_of(text):
    """문단의 열쇠. 글자가 하나라도 바뀌면 달라진다."""
    return hashlib.sha1(str(text).strip().encode("utf-8")).hexdigest()[:10]


def spots(rule):
    """분석 글의 문단: [(자리("content.1"), 문단)]"""
    sections = (rule.get("analysis") or {}).get("sections") or []
    return [(f"{section.get('key')}.{at}", item) for section in sections for at, item in enumerate(section.get("items") or [], 1)]


def basis_of(rule):
    """짧은 글이 기댄 규제의 모습(단계, 설명, 다음 일정, 연혁)의 열쇠. 분석 글의 문단은 요지의 열쇠가 따로 지킨다."""
    parts = [str(rule.get(name) or "") for name in ("name", "official", "stage", "summary", "status", "next", "nextDate")]
    return key_of("\n".join(parts + [f"{event.get('date', '')} {event.get('text', '')}" for event in rule.get("timeline") or []]))


def words_of(rule):
    """그 규제가 화면에 보여 주는 글 전체. 핵심 수치를 여기에서 찾는다."""
    parts = [str(rule.get(name) or "") for name in ("name", "official", "summary", "status", "next", "nextDate")]
    parts += [f"{item.get('label') or ''} {item.get('text', '')}" for _, item in spots(rule)]
    parts += [f"{event.get('date', '')} {event.get('text', '')}" for event in rule.get("timeline") or []]
    return "\n".join(parts)


def _unproven(text, source):
    """글에 적은 날짜와 수 가운데 원래 글에 없는 것."""
    result = fact_check.check(text, [source])
    return [] if result["ok"] else result["missingDates"] + result["missingNumbers"] + result["boundMismatch"]


def _phrase(where, text, limit, look):
    text = str(text or "").strip()
    if not text:
        return [(where, "비어 있음")]
    found = [(where, problem) for problem in look(text)]
    if len(text) > limit:
        found.append((where, f"{len(text)}자로 김({limit}자까지): {text}"))
    if ENDING.search(text):
        found.append((where, f"문장으로 끝맺음(구로 적음): {text}"))
    return found


def looker():
    """글 하나의 표기, 용어, 화면 말투, 권유하는 말의 문제를 돌려주는 함수."""
    from tools.publish import analysis, regulations   # 서로 부르는 모듈이라 쓸 때 읽는다
    terms, words = term_check.load(), read_json(ui_words.SOURCE, {}).get("words", [])

    def look(text):
        said = analysis.ADVICE.search(text)
        return regulations.text_problems(text, terms) + [f"화면에 쓰지 않는 말({avoid} → {use})" for avoid, use in ui_words.find(text, words)] + ([f"권유나 전망의 말({said.group(0)})"] if said else [])
    return look


def entry_problems(rule, entry, look, figures=None):
    """규제 하나에 적은 것의 문제. heads의 열쇠는 자리("content.1")다."""
    name, found = rule["id"], []
    found += _phrase(f"{name} gist", entry.get("gist"), LONG["gist"], look)
    bound = PENDING.search(str(entry.get("gist") or ""))
    if bound:
        found.append((f"{name} gist", f"단계가 바뀌면 틀릴 말이 있음: {bound.group(0)}"))
    if entry.get("area") not in AREAS:
        found.append((name, f"area가 {list(AREAS)} 가운데 하나가 아님"))
    if entry.get("figure") and figures is not None and entry["figure"] not in figures:
        found.append((name, f"해설서에 없는 그림: {entry['figure']}"))
    source, facts = words_of(rule), entry.get("facts") or []
    if not FACTS[0] <= len(facts) <= FACTS[1]:
        found.append((name, f"facts가 {FACTS[0]}~{FACTS[1]}개가 아님"))
    for at, fact in enumerate(facts, 1):
        spot = f"{name} facts.{at}"
        found += _phrase(spot, fact.get("value"), LONG["value"], look) + _phrase(spot, fact.get("label"), LONG["label"], look)
        found += _phrase(spot, fact["note"], LONG["note"], look) if fact.get("note") else []
        missing = _unproven(f"{fact.get('value')} {fact.get('label')} {fact.get('note') or ''}", source)
        if missing:
            found.append((spot, f"규제의 글에 없는 수나 날짜: {missing}"))
    seen = [one.get("role") for one in entry.get("who") or []]
    if len(set(seen)) != len(seen) or any(role not in ROLES for role in seen):
        found.append((name, f"who의 role이 겹치거나 {list(ROLES)} 가운데 하나가 아님"))
    for one in entry.get("who") or []:
        found += _phrase(f"{name} who.{one.get('role')}", one.get("text"), LONG["who"], look)
        missing = _unproven(str(one.get("text")), source)
        if missing:
            found.append((f"{name} who.{one.get('role')}", f"규제의 글에 없는 수나 날짜: {missing}"))
    items, heads = dict(spots(rule)), entry.get("heads") or {}
    press = {source.get("key") for source in (rule.get("analysis") or {}).get("sources") or [] if source.get("basis") == "press"}
    for spot, head in heads.items():
        where = f"{name} {spot}"
        if spot not in items:
            found.append((where, "없는 문단"))
            continue
        item = items[spot]
        found += _phrase(where, head, LONG["head"], look)
        missing = _unproven(str(head), f"{item.get('label') or ''} {item['text']}")
        if missing:
            found.append((where, f"그 문단에 없는 수나 날짜: {missing}"))
        if set(item.get("refs") or []) and set(item["refs"]) <= press and "보도" not in head:
            found.append((where, "언론 보도에만 기댄 문단인데 요지에 '보도'가 없음"))
        if item.get("label") and str(head).startswith(item["label"]):
            found.append((where, "문단의 이름을 되풀이함(이름은 요지의 앞에 따로 보인다)"))
    found += [(f"{name} {spot}", "요지가 없음") for spot in items if spot not in heads]
    if entry.get("stage") and entry["stage"] != rule.get("stage"):
        found += [(name, f"단계가 '{entry['stage']}'에서 '{rule.get('stage')}'(으)로 바뀜: 단계에 매인 글을 확인: {text}") for text in [_said(one) for one in facts + (entry.get("who") or [])] if PENDING.search(text)]
    return found


def _said(one):
    """핵심 수치 하나나 역할 하나에 적힌 말 전체"""
    return " ".join(str(one[key]) for key in ("value", "label", "note", "text") if one.get(key))


def book_figures():
    """해설서에서 그림이 있는 절의 이름들("장.절")"""
    return {f"{chapter['id']}.{section['id']}" for chapter in read_json("data/handbook.json", {}).get("chapters", []) for section in chapter.get("sections", []) if section.get("figure")}


def behind(rules, book):
    """글을 적은 뒤에 규제가 바뀐 것: [(규제, 바뀐 날)]. 고친 날(changedOn)이 적히지 않는 고침이면 글을 적은 날을 돌려준다."""
    moved = [rule for rule in rules if rule["id"] in book and book[rule["id"]].get("basis") != basis_of(rule)]
    return [(rule, max(str(rule.get("changedOn") or ""), str(book[rule["id"]].get("asOf") or ""))) for rule in moved]


def spelled(rule, entry):
    """저장된 것(heads의 열쇠가 문단의 열쇠)을 자리로 적은 꼴로. 문단이 바뀌어 떨어진 요지는 빠진다."""
    kept = entry.get("heads") or {}
    return {**entry, "heads": {spot: kept[key_of(item["text"])] for spot, item in spots(rule) if key_of(item["text"]) in kept}}


def problems(rules=None, book=None):
    """[(어디, 무엇)]. 적혀 있지 않은 규제와 요지가 떨어진 문단도 알린다."""
    rules = rules if rules is not None else read_json(RULES, {}).get("regulations", [])
    book = book if book is not None else load()
    look, figures = looker(), book_figures()
    found = []
    for rule in rules:
        entry = book.get(rule["id"])
        found += entry_problems(rule, spelled(rule, entry), look, figures) if entry else [(rule["id"], "한눈에 보는 글이 없음")]
    known = {rule["id"] for rule in rules}
    return found + [(name, "규제 자료에 없는 규제") for name in book if name not in known]


def attach(row, rule, book):
    """사이트에 실을 규제(row)에 짧은 글을 붙인다. 규제의 글에서 찾을 수 없게 된 수치와, 문단이 바뀐 요지는 싣지 않는다."""
    entry = book.get(rule["id"])
    if not entry:
        return row
    source, moved = words_of(rule), entry.get("stage", rule.get("stage")) != rule.get("stage")
    sound = lambda one: not _unproven(_said(one), source) and not (moved and PENDING.search(_said(one)))   # noqa: E731
    facts = [fact for fact in entry.get("facts") or [] if sound(fact)]
    who = [{"role": one["role"], "name": ROLES[one["role"]], "text": one["text"]} for one in entry.get("who") or [] if sound(one)]
    row["glance"] = {"gist": entry["gist"], "area": entry["area"], "facts": facts if len(facts) >= FACTS[0] else [], "who": who, **({"figure": entry["figure"]} if entry.get("figure") else {})}
    heads = entry.get("heads") or {}
    for section in (row.get("analysis") or {}).get("sections", []):
        for item in section["items"]:
            if key_of(item["text"]) in heads:
                item["head"] = heads[key_of(item["text"])]
    return row


def areas(book):
    """공개용 자료에 싣는 업무의 차례와 이름. 이 사이트의 화면은 쓰지 않고, 자료를 읽어 가는 곳을 위해 남긴다"""
    used = {entry.get("area") for entry in book.values()}
    return [{"code": code, "name": name} for code, name in AREAS.items() if code in used]


def taken(rule, book):
    """고쳐서 다시 넣을 수 있는 꼴: {규제 id: 글}. 넣을 때 스스로 적히는 값은 빼고, 요지가 없는 문단은 빈 글로 자리를 남긴다."""
    entry = spelled(rule, book.get(rule["id"], {"gist": "", "area": "", "facts": [], "who": []}))
    return {rule["id"]: {**{key: value for key, value in entry.items() if key not in ("asOf", "basis", "stage")}, "heads": {spot: entry["heads"].get(spot, "") for spot, _ in spots(rule)}}}


def show(rule, book):
    print(json.dumps({key: rule.get(key) for key in ("id", "name", "official", "stage", "tone", "path", "at", "summary", "status", "next", "nextDate")}, ensure_ascii=False, indent=1))
    heads = spelled(rule, book.get(rule["id"], {})).get("heads", {})
    press = {source["key"] for source in (rule.get("analysis") or {}).get("sources", []) if source.get("basis") == "press"}
    for spot, item in spots(rule):
        mark = " [언론 보도에만 기댄 문단]" if item.get("refs") and set(item["refs"]) <= press else ""
        print(f"\n[{spot}]{mark} 이름: {item.get('label') or '(없음)'}\n  글: {item['text']}\n  요지: {heads.get(spot, '(없음)')}")
    for event in rule.get("timeline", []):
        print(f"연혁 {event['date']}: {event['text']}")


def main(argv):
    parser = argparse.ArgumentParser(description="규제를 한눈에 보이게 하는 짧은 글")
    parser.add_argument("do", nargs="?", default="all", choices=["all", "show", "get", "check", "put"])
    parser.add_argument("--id")
    parser.add_argument("--file")
    parser.add_argument("--out")
    args = parser.parse_args(argv)
    rules = {rule["id"]: rule for rule in read_json(RULES, {}).get("regulations", [])}
    body = read_json(SOURCE, {"note": "규제를 한눈에 보이게 하는 짧은 글. 꼴과 넣는 법은 tools/publish/glance.py의 머리글에 있다.", "rules": {}})
    if args.do == "show":
        show(rules[args.id], body["rules"])
        return 0
    if args.do == "get":
        write_json(args.out, taken(rules[args.id], body["rules"]))
        print(f"꺼냄: {args.out}")
        return 0
    if args.do == "all":
        found = problems(list(rules.values()), body["rules"])
    else:
        new, look, figures = read_json(args.file, None), looker(), book_figures()
        found = [(name, "규제 자료에 없는 규제") for name in new if name not in rules]
        for name, entry in new.items():
            found += entry_problems(rules[name], entry, look, figures) if name in rules else []
    for where, what in found:
        print(f"문제: {where}: {what}")
    print(f"문제 {len(found)}건")
    if args.do == "put" and not found:
        for name, entry in new.items():
            items = dict(spots(rules[name]))
            body["rules"][name] = {**entry, "asOf": today(), "basis": basis_of(rules[name]), "stage": rules[name]["stage"], "heads": {key_of(items[spot]["text"]): head for spot, head in entry["heads"].items()}}
        body["rules"] = {name: body["rules"][name] for name in rules if name in body["rules"]}
        write_json(SOURCE, body)
        print(f"넣음: {', '.join(new)}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
