"""첫 신고 일정(#roadmap): 역할마다 첫 신고까지의 날짜를 한 줄로 보여 주고 달력 파일로 내보내는 화면의 자료.

날짜가 적힌 할 일은 의무 일정(data/duties.json)에서, 날짜가 없는 할 일은 준비 목록(data/prepare.json)에서 온다. 원본 data/roadmap.json에는 그 밖의 것만 적는다.
- roles: 역할마다의 목표와 덧붙일 것(역할의 key, 이름, 설명은 의무 일정의 것을 쓴다).
  goals    첫 신고에 해당하는 의무 일정의 id를 날짜순으로. 화면은 오늘 뒤의 첫 것을 목표로 삼는다(해마다 돌아오는 의무는 다음 해의 것으로 넘어간다).
  prices   분기 인증서 가격의 게시 예정일도 함께 놓을 역할에 적는다. 그 일정에 붙이는 설명 글이다.
  undated  날짜가 정해지지 않은 준비 사항으로 놓을 준비 목록의 항목 id.
- periods: 그림에 띠로 놓는 기간(수입분, 보고기간, 회계기간, 인증서 구매와 제출).
  lane     띠를 놓는 줄: term(언제의 수입분·보고기간인지), work(그동안 할 일), next(다음 신고를 위한 할 일). 한 줄 안에서는 기간이 겹치지 않는다.
  from, to 첫날과 마지막 날. title은 명사로 끝나는 구, text는 설명, basis와 link는 근거, refs는 규정 원문의 조각, evidence는 의무 일정과 같은 꼴의 근거.
검사는 다음을 본다.
- 꼴과 표기 규칙, 역할과 의무 일정과 준비 목록의 항목이 실제로 있는지.
- 근거: 대목이 받아 둔 글에 있는지, 기간의 첫날과 마지막 날이 그 대목에 적혀 있는지. '30 September of each year'처럼 날과 달만 적힌 것은 해마다 돌아오는 의무의 날짜와 맞춰 보고,
  1월 1일과 12월 31일은 대목이 한 해(calendar year, the year 2026)를 가리키면 된다.
- 글에 적힌 날짜와 수가 그 기간의 날짜, 의무 일정의 날짜와 글에 있는지.
검사: python -m tools.publish.roadmap   (문제가 있으면 0이 아닌 값으로 끝난다)
"""
import datetime
import pathlib
import re
import sys

from tools.common.jsonio import read_json, today, write_json
from tools.publish import crossrefs, duties as duty_book, handbook, prepare, regulations

SOURCE = "data/roadmap.json"
LANES = ("term", "work", "next")
LIMITS = {"lead": 160, "note": 200, "title": 30, "text": 200}
WHOLE_YEAR = re.compile(r"\b(?:calendar year|the year \d{4}|of each year|accounting period)\b")
DRIFT = "근거 어긋남"


def _days(body, day=None):
    """의무 일정에 있는 날짜의 묶음(돌아오는 의무의 뒤 일정까지)."""
    return {str(duty.get("date", "")) for duty in duty_book.expanded(body, day)}


def _phrases(evidence):
    evidence = evidence if isinstance(evidence, dict) else {}
    more = evidence.get("also") if isinstance(evidence.get("also"), list) else []
    return [str(phrase) for one in [evidence, *more] if isinstance(one, dict) for phrase in (one.get("contains") or [])]


def day_known(date, phrases, days):
    """기간의 끝 날짜가 근거에 적혀 있는가. 대목에 날짜가 있거나, 의무 일정의 날짜이고 그 날과 달이 대목에 있거나, 한 해의 첫날과 마지막 날이면 된다."""
    if duty_book.date_in_phrases(date, phrases):
        return True
    _, month, day = (int(part) for part in date.split("-"))
    plain = [duty_book.ORDINAL.sub("", phrase) for phrase in phrases]
    if date in days and any(re.search(rf"(?<!\d){day} {duty_book.MONTHS[month - 1]}\b", phrase) for phrase in plain):
        return True
    return date[5:] in ("01-01", "12-31") and any(WHOLE_YEAR.search(phrase) for phrase in plain)


def _korean(date):
    year, month, day = (int(part) for part in date.split("-"))
    return f"{year}년 {month}월 {day}일"


def _period_problems(period, roles, days, texts, term_index, known):
    where, found = f"기간 {period.get('id', '?')}", []
    if not duty_book.SLUG.match(str(period.get("id", ""))) or period.get("lane") not in LANES:
        found.append((where, f"id나 lane({', '.join(LANES)})이 맞지 않음"))
    mine = period.get("roles")
    if not isinstance(mine, list) or not mine or any(role not in roles for role in mine):
        found.append((where, f"roles가 비었거나 모르는 역할이 있음: {mine}"))
    ends = [str(period.get(name, "")) for name in ("from", "to")]
    if any(not duty_book.DATE.match(end) for end in ends) or ends[0] > ends[1]:
        return found + [(where, "from과 to는 YYYY-MM-DD이고 from이 앞서야 함")]
    found += prepare._wording(f"{where} 제목", period.get("title"), LIMITS["title"], term_index, False)
    found += prepare._wording(f"{where} 글", period.get("text"), LIMITS["text"], term_index, True)
    if not str(period.get("basis", "")).strip() or not str(period.get("link", "")).startswith("https://"):
        found.append((where, "근거(basis)와 원문 주소(link)가 있어야 함"))
    for ref in period.get("refs", []):
        if known and (ref.get("act") not in known["acts"] or (ref.get("part") and ref["part"] not in known["parts"][ref["act"]])):
            found.append((where, f"규정 원문에 없는 조각: {ref.get('act')}.{ref.get('part', '')}"))
    have = prepare.source_facts(" ".join([_korean(end) for end in ends] + [_korean(day) for day in days if duty_book.DATE.match(day)] + texts))
    found += prepare.fact_problems(where, f"{period.get('title', '')} {period.get('text', '')}", have)
    evidence = period.get("evidence")
    for one in [evidence, *(evidence.get("also", []) if isinstance(evidence, dict) else [])]:
        problem = regulations.evidence_problem(one, ends[0])
        if problem:
            found.append((where, f"{DRIFT}: {problem}"))
    phrases = _phrases(evidence)
    for end in ends:
        if not day_known(end, phrases, days):
            found.append((where, f"{DRIFT}: 근거 대목에 날짜 {end}이 적혀 있지 않음"))
    return found


def problems(body, duty_body, plan, known=None, term_index=None, day=None):
    """[(자리, 문제)]. duty_body는 의무 일정, plan은 준비 목록(data/prepare.json), known은 규정 원문의 문서와 조각."""
    if not isinstance(body, dict) or not isinstance(body.get("roles"), list) or not body["roles"] or not isinstance(body.get("periods"), list):
        return [("첫 신고 일정", f"자료({SOURCE})를 읽지 못함")]
    term_index = term_index or regulations.term_check.load()
    duties = {duty.get("id"): duty for duty in (duty_body or {}).get("duties", [])}
    known_roles = [role.get("key") for role in (duty_body or {}).get("roles", [])]
    days = _days(duty_body, day)
    texts = list(prepare.duty_texts(duty_body).values())
    found = []
    if not duty_book.DATE.match(str(body.get("asOf", ""))):
        found.append(("첫 신고 일정", "asOf가 날짜가 아님"))
    for name in ("lead", "note"):
        found += prepare._wording(f"첫 신고 일정 {name}", body.get(name), LIMITS[name], term_index, True)
    if [role.get("key") for role in body["roles"]] != known_roles:
        found.append(("첫 신고 일정", "역할이 의무 일정의 역할과 같은 차례로 모두 있어야 함"))
    dated = {item["id"]: item.get("duty") for role in (plan or {}).get("roles", []) for group in role["groups"] for item in group["items"]}
    for role in body["roles"]:
        where, key = f"역할 {role.get('key')}", role.get("key")
        goals = role.get("goals")
        if not isinstance(goals, list) or not goals or any(goal not in duties or key not in duties[goal].get("roles", []) for goal in goals):
            found.append((where, f"goals는 그 역할의 의무 일정이어야 함: {goals}"))
        elif [duties[goal]["date"] for goal in goals] != sorted(duties[goal]["date"] for goal in goals):
            found.append((where, "goals는 날짜순으로 적음"))
        listed = prepare.listed(plan).get(key, set())
        wrong = [item for item in role.get("undated", []) if item not in listed or dated.get(item)]
        if wrong:
            found.append((where, f"undated에 준비 목록에 없거나 날짜가 있는 항목이 있음: {wrong}"))
        if role.get("prices") is not None:
            found += prepare._wording(f"{where} prices", role["prices"], LIMITS["text"], term_index, True)
        if not any(period.get("lane") == "term" and key in (period.get("roles") or []) for period in body["periods"]):
            found.append((where, "그 역할의 기간(lane: term)이 없음"))
    ids = [period.get("id") for period in body["periods"]]
    if len(set(ids)) != len(ids):
        found.append(("첫 신고 일정", "기간의 id가 겹침"))
    for period in body["periods"]:
        found += _period_problems(period, known_roles, days, texts, term_index, known)
    for role in known_roles:
        for lane in LANES:
            mine = sorted((str(one.get("from")), str(one.get("to")), one.get("id")) for one in body["periods"] if one.get("lane") == lane and role in (one.get("roles") or []))
            found += [(f"기간 {two[2]}", f"같은 줄의 {one[2]}와 기간이 겹침") for one, two in zip(mine, mine[1:]) if two[0] <= one[1]]
    return found


def blocking(found):
    """사이트 만들기를 멈출 문제. 근거 어긋남은 알리기만 한다."""
    return [row for row in found if not row[1].startswith(DRIFT)]


def stale(body, duty_body, day=None):
    """오늘의 목표를 정할 수 없거나, 목표가 되는 신고의 기간(띠)이 자료에 없는 역할. [(역할, 까닭)]
    모든 역할의 첫 신고 기한이 지났는데 소개 글이 여전히 첫 신고를 말하는 것도 알린다(화면은 스스로 '다음 신고'로 바꾸어 적는다)."""
    day = day or today()
    rows = duty_book.expanded(duty_body, day)
    dates = {duty.get("id"): str(duty.get("date", "")) for duty in (duty_body or {}).get("duties", [])}
    firsts = [dates.get(role["goals"][0], "") for role in (body or {}).get("roles", []) if role.get("goals")]
    found = []
    if firsts and max(firsts) < day and "첫" in str(body.get("lead", "")):
        found.append(("소개", "모든 역할의 첫 신고 기한이 지남. 소개 글(lead)과 메뉴 이름을 고쳐야 하는지 확인이 필요함"))
    for role in (body or {}).get("roles", []):
        ahead = sorted(row["date"] for row in rows if row["date"] >= day and any(re.fullmatch(rf"{re.escape(goal)}(-20\d\d)?", row["id"]) for goal in role.get("goals", [])))
        if not ahead:
            found.append((f"역할 {role.get('key')}", "다음 신고 기한이 자료에 없음. goals에 다음 신고의 의무 일정을 더해야 함"))
        elif not any(period.get("lane") == "term" and role.get("key") in period.get("roles", []) and period["to"] >= (datetime.date.fromisoformat(ahead[0]) - datetime.timedelta(days=366)).isoformat() for period in body.get("periods", [])):
            found.append((f"역할 {role.get('key')}", f"{ahead[0]} 신고의 기간이 periods에 없음"))
    return found


def public(body, duty_body, known=None):
    """사이트에 싣는 모양. 근거 대목은 빼고, 역할의 이름과 설명은 의무 일정의 것을, 조문의 이름은 규정 원문의 것을 붙인다."""
    names = {role.get("key"): role for role in (duty_body or {}).get("roles", [])}
    roles = [{**role, "name": names.get(role["key"], {}).get("name", role["key"]), "about": names.get(role["key"], {}).get("about", "")} for role in body["roles"]]
    periods = []
    for period in body["periods"]:
        row = {key: value for key, value in period.items() if key not in ("evidence", "refs")}
        refs = [{"act": ref["act"], "part": ref.get("part", ""), "label": crossrefs.label(known, ref["act"], ref.get("part", ""))}
                for ref in period.get("refs", []) if known and ref["act"] in known["acts"]]
        periods.append({**row, "refs": refs} if refs else row)
    return {"asOf": body["asOf"], "lead": body["lead"], "note": body["note"], "roles": roles, "periods": periods}


def write(data_out):
    """사이트의 data/roadmap.json을 쓰고 (기간의 수, 문제)를 돌려준다. 멈출 문제가 있으면 쓰지 않는다. 규정 원문의 목록이 먼저 만들어져 있어야 한다."""
    data_out = pathlib.Path(data_out)
    body, duty_body, plan = read_json(SOURCE, None), read_json(duty_book.SOURCE, None), read_json(prepare.SOURCE, None)
    known = handbook.known_laws(read_json(data_out / "laws" / "index.json", None))
    known = known if known["acts"] else None
    found = problems(body, duty_body, plan, known)
    if blocking(found):
        return 0, found
    write_json(data_out / "roadmap.json", public(body, duty_body, known))
    return len(body["periods"]), found


def main(argv):
    body, duty_body, plan = read_json(SOURCE, None), read_json(duty_book.SOURCE, None), read_json(prepare.SOURCE, None)
    known = handbook.known_laws(read_json(pathlib.Path(argv[0]) / "laws" / "index.json", None)) if argv else None
    found = problems(body, duty_body, plan, known if known and known["acts"] else None) + [(where, why) for where, why in stale(body, duty_body)]
    for where, what in found:
        print(f"문제: {where}: {what}")
    print(f"첫 신고 일정: 기간 {len((body or {}).get('periods', []))}개, 문제 {len(found)}건")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
