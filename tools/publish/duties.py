"""실무 달력: 법령에 날짜가 적힌 의무 일정(EU CBAM, 영국 CBAM). 사이트의 일정 화면이 쓴다.

원본은 data/duties.json이다. 의무마다 날짜, 할 일, 누가 하는지, 근거 조문과 그 조문이 적힌 글(evidence)이 있다.
- roles: 그 일정이 누구의 것인지(자료의 roles에 적어 둔 역할의 key들). 화면이 역할로 골라 보여 준다.
  supplier는 제3국 사업자(생산자)가 준비할 것, verifier는 검증기관이 알아 둘 것을 적은 글이다(없어도 된다).
- scope: 첫 화면의 '앞으로 12개월 일정'이 먼저 고를 것을 가리는 표시(없어도 된다). "main"은 많은 기업에 해당하는 날, "narrow"는 EU 기관이 하는 일이나 일부 대상만의 일정이다.
- yearly: 해마다 같은 날에 돌아오는 의무에 붙인다(빈 사전이면 같은 글로 되풀이한다). 사이트에 실을 때 이듬해부터 '올해 + AHEAD년'까지의 일정을 만들어 넣는다.
  그 일정의 글을 달리 적으려면 title, text, supplier, verifier를 적는다. {year}는 그 일정의 해, {prev}는 그 앞의 해로 바뀐다.
- quarterly: 분기의 마지막 날마다 돌아오는 의무에 붙인다(yearly와 함께 쓰지 않는다). 적는 법은 yearly와 같고, {quarter}는 그 분기의 수로 바뀐다.
  다음 분기부터 '올해 + AHEAD년'의 4분기까지 만든다. 자주 돌아오므로 화면은 이 일정의 이름표를 다른 일정 뒤에 놓는다(일정의 minor).
검사는 다음을 본다.
- 꼴: 값이 다 있는지, 날짜와 종류가 맞는지, 글이 표기 규칙(높임말, 용어집)에 맞는지.
- 근거: evidence의 대목이 받아 둔 법령 글에 있는지, 그리고 의무의 날짜(날과 달, 해)가 그 대목 안에 적혀 있는지.
  법령은 "By 30 September of each year, and for the first time in 2027"처럼 날과 해를 떨어뜨려 적기도 하므로,
  날과 달이 든 대목과 해가 든 대목이 각각 있으면 된다. 분기마다 돌아오는 의무는 날짜가 분기의 마지막 날이고, 대목에 "end of each quarter"와 그 해가 있으면 된다.
  글이 날짜가 적힌 글 밖의 다른 글에도 기대면(다른 법령의 조문, 공식 안내) evidence의 also에 그 글의 근거를 더 적는다(꼴은 evidence와 같다).
검사: python -m tools.publish.duties   (문제가 있으면 0이 아닌 값으로 끝난다)
"""
import re
import sys

from tools.common.jsonio import read_json, today
from tools.publish import regulations

SOURCE = "data/duties.json"
KINDS = {"시행", "기한"}
SCOPES = {"main", "narrow"}   # 첫 화면이 일정을 고를 때 보는 표시
DATE = re.compile(r"^(20\d\d)-(\d\d)-(\d\d)$")
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
ORDINAL = re.compile(r"(?<=\d)(st|nd|rd|th)\b")
LEAP_DAY = "02-29"
QUARTER_ENDS = ("03-31", "06-30", "09-30", "12-31")
QUARTER_WORDS = "end of each quarter"        # 법령이 분기의 마지막 날을 적는 말
MADE_ID = re.compile(r"^(.+)-(20\d\d)(-q[1-4])?$")     # 해마다, 분기마다 돌아오는 의무가 만드는 일정의 id
AHEAD = 2                                    # 해마다 돌아오는 의무를 올해에서 이만큼 뒤의 해까지 싣는다
PLANS = ("yearly", "quarterly")              # 돌아오는 의무에 붙이는 칸
REPEATED = ("title", "text", "supplier", "verifier")   # 그 칸에서 달리 적을 수 있는 글
NOTES = ("text", "supplier", "verifier")     # 표기 규칙을 보는 글


def date_in_phrases(date, phrases):
    """의무의 날짜가 근거 대목에 적혀 있는가. 날과 달이 든 대목, 해가 든 대목이 있어야 한다."""
    match = DATE.match(str(date))
    if not match:
        return False
    year, month, day = match.group(1), int(match.group(2)), int(match.group(3))
    plain = [ORDINAL.sub("", str(phrase)) for phrase in phrases]
    day_month = re.compile(rf"(?<!\d){day} {MONTHS[month - 1]}\b")
    return any(day_month.search(phrase) for phrase in plain) and any(year in phrase for phrase in plain)


def quarter_in_phrases(date, phrases):
    """분기의 마지막 날이라고 적은 의무의 날짜가 맞는가: 분기의 마지막 날이고, 근거에 '분기 말'과 그 해가 적혀 있어야 한다."""
    match = DATE.match(str(date))
    return bool(match) and str(date)[5:] in QUARTER_ENDS and any(QUARTER_WORDS in str(phrase) for phrase in phrases) and any(match.group(1) in str(phrase) for phrase in phrases)


def _filled(template, year, quarter=0):
    """돌아오는 일정의 글에서 {year}, {prev}, {quarter}를 그 해, 앞의 해, 그 분기로 바꾼다."""
    return str(template).replace("{year}", str(year)).replace("{prev}", str(year - 1)).replace("{quarter}", str(quarter))


def _again(base, plan, made, date, repeat, quarter=0):
    """돌아오는 의무의 뒤 일정 하나. plan(yearly나 quarterly)에 적힌 글은 그해(그 분기)에 맞춰 바꾼다."""
    row = {**base, "id": made, "date": date, "repeat": repeat}
    row.pop("covers", None)   # 게시 데이터의 일정과 겹치는지는 첫 일정으로만 본다
    if repeat == "quarter":
        row.pop("scope", None)   # 분기마다 돌아오는 것은 첫 번째만 앞세운다
    return {**row, **{name: _filled(plan[name], int(date[:4]), quarter) for name in REPEATED if name in plan}}


def expanded(body, day=None):
    """의무의 목록에 돌아오는 의무의 뒤 일정을 더한 것. day는 오늘(YYYY-MM-DD)이고, 그 해에서 AHEAD년 뒤까지 만든다.

    만든 일정의 id는 해마다 돌아오는 것이 "<원래 id>-<해>", 분기마다 돌아오는 것이 "<원래 id>-<해>-q<분기>"이다.
    repeat에는 "year"나 "quarter"를 적는다(원래 의무에도 적어 화면이 '매년', '매 분기'로 알린다). yearly와 quarterly는 싣지 않는다.
    """
    last = int(str(day or today())[:4]) + AHEAD
    found = []
    for duty in (body or {}).get("duties", []):
        base = {key: value for key, value in duty.items() if key not in PLANS}
        date, yearly, quarterly = str(duty.get("date", "")), duty.get("yearly"), duty.get("quarterly")
        if DATE.match(date) and isinstance(quarterly, dict) and date[5:] in QUARTER_ENDS:
            found.append({**base, "repeat": "quarter"})
            ends = [f"{year}-{end}" for year in range(int(date[:4]), last + 1) for end in QUARTER_ENDS]
            for end in [one for one in ends if one > date]:
                quarter = QUARTER_ENDS.index(end[5:]) + 1
                found.append(_again(base, quarterly, f"{duty['id']}-{end[:4]}-q{quarter}", end, "quarter", quarter))
        elif DATE.match(date) and isinstance(yearly, dict) and date[5:] != LEAP_DAY:
            found.append({**base, "repeat": "year"})
            for year in range(int(date[:4]) + 1, last + 1):
                found.append(_again(base, yearly, f"{duty['id']}-{year}", f"{year}{date[4:]}", "year"))
        else:
            found.append(base)   # 2월 29일은 해마다 있는 날이 아니어서 되풀이하지 않는다(검사가 따로 알린다)
    return found


def _plan_problems(where, duty, term_index):
    """돌아오는 의무에 붙인 칸(yearly, quarterly)의 꼴과 글."""
    found = []
    date = str(duty.get("date", ""))
    if all(isinstance(duty.get(name), dict) for name in PLANS):
        found.append((where, "yearly와 quarterly를 함께 붙일 수 없음"))
    if duty.get("yearly") is not None and date[5:] == LEAP_DAY:
        found.append((where, "yearly는 2월 29일의 의무에 붙일 수 없음(해마다 있는 날이 아니다)"))
    if duty.get("quarterly") is not None and date[5:] not in QUARTER_ENDS:
        found.append((where, f"quarterly는 분기의 마지막 날({', '.join(QUARTER_ENDS)})의 의무에만 붙임"))
    for name in PLANS:
        plan = duty.get(name)
        if plan is None:
            continue
        if not isinstance(plan, dict) or any(key not in REPEATED for key in plan):
            found.append((where, f"{name}에는 {list(REPEATED)}만 적을 수 있음"))
            continue
        if str(plan.get("title", "")).rstrip().endswith("."):
            found.append((where, f"{name}의 제목이 마침표로 끝남"))
        for field in NOTES:
            found += [(f"{where} {name} {field}", problem) for problem in regulations.text_problems(_filled(plan.get(field, ""), 2028, 2), term_index)]
    return found


def duty_problems(duty, schemes, term_index, kinds, roles=frozenset()):
    where, found = f"의무 {duty.get('id', '?')}", []
    if "format" in kinds:
        if not SLUG.match(str(duty.get("id", ""))):
            found.append((where, "id가 소문자와 붙임표로 된 이름이 아님"))
        if duty.get("scheme") not in schemes:
            found.append((where, f"모르는 제도: {duty.get('scheme')}"))
        if not DATE.match(str(duty.get("date", ""))) or duty.get("kind") not in KINDS:
            found.append((where, f"날짜가 YYYY-MM-DD가 아니거나 종류가 {sorted(KINDS)} 가운데 하나가 아님"))
        if duty.get("scope") is not None and duty["scope"] not in SCOPES:
            found.append((where, f"scope가 {sorted(SCOPES)} 가운데 하나가 아님: {duty['scope']}"))
        for field in ("title", "who", "text", "basis"):
            if not str(duty.get(field, "")).strip():
                found.append((where, f"{field}가 비어 있음"))
        if str(duty.get("title", "")).rstrip().endswith("."):
            found.append((where, "제목이 마침표로 끝남(제목은 명사로 끝나는 구다)"))
        if not str(duty.get("link", "")).startswith("https://"):
            found.append((where, "원문 주소(link)가 https로 시작하지 않음"))
        for field in NOTES:
            found += [(f"{where} {field}", problem) for problem in regulations.text_problems(str(duty.get(field, "")), term_index)]
        mine = duty.get("roles")
        if not isinstance(mine, list) or not mine or any(role not in roles for role in mine):
            found.append((where, f"roles가 비었거나 모르는 역할이 있음: {mine}"))
        found += _plan_problems(where, duty, term_index)
        cover = duty.get("covers")
        if cover is not None and (not isinstance(cover.get("dates"), list) or not cover.get("dates") or not str(cover.get("word", "")).strip()):
            found.append((where, "covers에는 날짜 목록(dates)과 낱말(word)이 있어야 함"))
    if "evidence" in kinds:
        evidence = duty.get("evidence")
        problem = regulations.evidence_problem(evidence, duty.get("date"))
        if problem:
            found.append((where, "근거 어긋남: " + problem))
        elif isinstance(duty.get("quarterly"), dict):
            if not quarter_in_phrases(duty.get("date"), evidence.get("contains", [])):
                found.append((where, f"근거 어긋남: {duty.get('date')}이 분기의 마지막 날이 아니거나, 근거 대목에 분기 말({QUARTER_WORDS})과 해가 적혀 있지 않음"))
        elif not date_in_phrases(duty.get("date"), evidence.get("contains", [])):
            found.append((where, f"근거 어긋남: 근거 대목에 날짜 {duty.get('date')}(날과 달, 해)가 적혀 있지 않음"))
        more = evidence.get("also", []) if isinstance(evidence, dict) else []
        if not isinstance(more, list):
            found.append((where, "근거 어긋남: 더한 근거(also)는 근거의 목록이어야 함"))
            more = []
        for extra in more:
            problem = regulations.evidence_problem(extra, duty.get("date"))
            if problem:
                found.append((where, "근거 어긋남: 더한 근거(also): " + problem))
    return found


def problems(body, term_index=None, kinds=("format", "evidence")):
    """[(자리, 문제)] 목록. kinds는 regulations.problems와 같다: "format"은 꼴과 표기, "evidence"는 근거."""
    if not isinstance(body, dict) or not isinstance(body.get("duties"), list) or not body["duties"]:
        return [("실무 달력", "자료(data/duties.json)를 읽지 못함")]
    term_index = term_index or regulations.term_check.load()
    schemes = {scheme.get("key") for scheme in body.get("schemes", [])}
    roles = frozenset(role.get("key") for role in body.get("roles", []))
    found = []
    ids = [duty.get("id") for duty in body["duties"]]
    if "format" in kinds:
        if len(set(ids)) != len(ids):
            found.append(("실무 달력", "id가 겹침"))
        # 돌아오는 의무는 "<id>-<해>"나 "<id>-<해>-q<분기>"라는 id의 일정을 만든다. 같은 꼴의 id를 따로 적어 두면 언젠가 겹친다
        repeating = {duty.get("id") for duty in body["duties"] if any(isinstance(duty.get(name), dict) for name in PLANS)}
        for duty_id in ids:
            made = MADE_ID.match(str(duty_id))
            if made and made.group(1) in repeating:
                found.append((f"의무 {duty_id}", f"id가 돌아오는 의무 {made.group(1)}가 만드는 일정의 id와 겹침"))
        found += [("실무 달력 note", problem) for problem in regulations.text_problems(str(body.get("note", "")), term_index)]
        for role in body.get("roles", []):
            if not SLUG.match(str(role.get("key", ""))) or not str(role.get("name", "")).strip():
                found.append(("실무 달력 roles", f"역할에 key(소문자 이름)와 name이 있어야 함: {role}"))
            found += [(f"실무 달력 roles {role.get('key')}", problem) for problem in regulations.text_problems(str(role.get("about", "")), term_index)]
    for duty in body["duties"]:
        found += duty_problems(duty, schemes, term_index, kinds, roles)
    return found if "format" in kinds else [row for row in found if row[1].startswith("근거 어긋남")]


def public(body, day=None):
    """사이트에 실을 모양. 근거 대목과 겹침 처리용 값은 뺀다. 돌아오는 의무는 뒤의 일정까지 넣고, 날짜순으로 놓는다.
    같은 날의 것은 자료에 적은 차례를 따르고, 분기마다 돌아오는 것은 그날의 끝에 놓는다."""
    names = {scheme["key"]: scheme["name"] for scheme in body.get("schemes", [])}
    rows = [{**{key: value for key, value in duty.items() if key not in ("evidence", "covers")}, "schemeName": names.get(duty.get("scheme"), "")}
            for duty in expanded(body, day)]
    return {"asOf": body.get("asOf", ""), "note": body.get("note", ""), "schemes": body.get("schemes", []), "roles": body.get("roles", []),
            "duties": sorted(rows, key=lambda row: (row["date"], row.get("repeat") == "quarter"))}


def events(body, day=None):
    """의무를 일정 화면의 일정 꼴로 바꾼다(돌아오는 의무의 뒤 일정까지). 분기마다 돌아오는 것에는 minor를 적는다."""
    names = {scheme["key"]: scheme["name"] for scheme in (body or {}).get("schemes", [])}
    return [{"date": duty["date"], "title": duty["title"], "kind": duty["kind"], "note": duty["text"], "sourceName": duty["basis"], "link": duty["link"],
             "derived": True, "duty": duty["id"], "scheme": names.get(duty.get("scheme"), ""), "roles": duty.get("roles", []),
             **({"scope": duty["scope"]} if duty.get("scope") else {}), **({"minor": True} if duty.get("repeat") == "quarter" else {})} for duty in expanded(body, day)]


def superseded(event, body):
    """게시 데이터의 일정이 의무 일정과 같은 일을 가리키는가(같은 일을 두 번 싣지 않으려고 본다)."""
    for duty in (body or {}).get("duties", []):
        cover = duty.get("covers") or {}
        if event.get("date") in cover.get("dates", []) and event.get("kind") == duty.get("kind") and cover.get("word", "\0") in str(event.get("title", "")):
            return True
    return False


def main():
    found = problems(read_json(SOURCE, None))
    for where, what in found:
        print(f"문제: {where}: {what}")
    print(f"실무 달력: 문제 {len(found)}건")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
