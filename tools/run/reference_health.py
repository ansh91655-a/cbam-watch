"""법령에서 옮겨 온 참고 자료가 낡지 않았는지 본다. 실행 확인과 보고(tools.run.health)가 불러 쓴다.

참고 자료는 아홉이다: CBAM 계수(data/factor.json), 실무 달력(data/duties.json), 인증서 비용 추정(data/calc.json, data/calc-goods.json), 영국 비용 추정(data/ukcalc.json, data/ukvalues.json), 국가별 기본값(data/countries.json, data/countryvalues.json),
배출량 보고서 안내(data/report/), 첫 신고 일정(data/roadmap.json), CBAM 해설서(data/handbook.json), EU 공식 질의응답의 한 줄 답(data/qa.json).
- 해설서는 절마다 근거로 적은 영문 대목이 받아 둔 법령과 안내 문서의 글에 그대로 있는지 본다. 원문이 개정되어 대목이 사라지면 그 절을 다시 봐야 한다.
  절이 관련 화면으로 가리킨 규제의 단계나 연혁이 해설서를 맞춰 본 뒤에 달라진 것은 따로 알린다(handbook_rule_lines, tools.publish.handbook_rules).
  규제는 자주 움직이므로 문제로 세지 않고 '다시 볼 절'로 보고에 싣는다. 그 절을 다시 보고 기록을 고치면 사라진다.
  절이 역할별 준비 목록의 역할이나 항목을 가리키면(#prepare-<역할>.<항목>) 그곳이 목록(data/prepare.json)에 있는지도 본다.
- EU 공식 질의응답의 새 판에서 답이 달라졌거나 새로 생긴 질문이 있으면 알린다. 그 질문은 한 줄 답 없이 질문과 답의 전문만 실린다.
  답을 다시 읽어 data/qa.json을 고치고 python -m tools.publish.qa <만든 사이트의 data> --stamp <번호…>를 돌리면 사라진다.
- 의무 일정과 용어집의 근거에 적힌 조나 부속서가 사이트의 규정 원문에 없는 것도 알린다(tools.publish.crossrefs: 근거를 잘못 적었거나 받아 둔 글이 제대로 갈리지 않은 것).
- 받아 둔 법령 글과 어긋난 것('근거 어긋남')을 알린다. 사이트는 앞의 값으로 계속 돌지만, 글이 바뀐 것인지 자료가 틀린 것인지 사람이 봐야 한다.
- 꼴이 깨진 것도 알린다(이때는 사이트 만들기가 멈춘다).
- 인증서 비용 추정의 근거 법령(무상할당 조정 이행규정, 기본값 이행규정, 부문 간 보정계수 결정)을 고치거나 바로잡는 새 문서가
  법령 데이터베이스 목록에 보이면 알린다. CBAM 벤치마크는 2027년 수입분부터 갱신된 값이 적용될 예정이라 이 알림이 그때를 잡는다.
- 국가별 기본값이 받아 둔 법령의 표와 다르거나, 법령의 표가 EU 집행위원회의 엑셀과 다르면 알린다(표가 개정되면 tools.countries.build로 다시 만든다).
- 배출량 보고서 안내가 설명하는 양식이나 사용 설명서의 새 판을 받았으면 알린다. 안내는 그 전까지 앞의 판을 설명한다(data/report/guide.json의 documents).
- 첫 신고 일정의 근거가 어긋났거나, 다음 신고의 기한이나 기간이 자료에 없으면 알린다(data/roadmap.json의 goals와 periods를 더해야 한다).
- 영국의 기본값, 요율, 환율을 받아 둔 문서에서 읽지 못했거나(tools.ukcalc.run의 unparsed), 이번 분기의 요율이 분기가 시작되고 두 주가 지나도 없으면 알린다.
"""
import datetime

from tools.check import term_check
from tools.common.jsonio import now_kst, read_json
from tools.countries import Unreadable, build as country_values
from tools.publish import calc, countries, crossrefs, duties, factor, handbook, handbook_rules, prepare, qa, report, roadmap, ukcalc

RELATED = "collected/archive/eur-lex-related.json"
LIMIT = 4  # 한 자료에서 알리는 줄 수(같은 까닭의 줄이 길게 이어지지 않게)
UK_WAIT = 14  # 영국의 새 분기 요율을 기다리는 날수(영국 정부는 분기가 시작될 때 되도록 빨리 공표한다고 적었다)


def _lines(name, found):
    lines = [f"{name}: {where}: {what}" for where, what in found[:LIMIT]]
    if len(found) > LIMIT:
        lines.append(f"{name}: 이 밖에 {len(found) - LIMIT}건")
    return lines


def handbook_lines(body=None):
    """해설서의 꼴이 깨진 것과, 근거로 적은 대목이 받아 둔 글에서 사라진 것."""
    body = read_json(handbook.SOURCE, None) if body is None else body
    if body is None:
        return [f"해설서: {handbook.SOURCE} 을 읽지 못함"]
    rules = {rule.get("id") for rule in (read_json("data/regulations.json", {}) or {}).get("regulations", [])}
    plan = read_json(prepare.SOURCE, None)
    return _lines("해설서", handbook.problems(body, term_check.load(), rules=rules, texts=handbook.corpus_texts(), prepared=prepare.listed(plan) if plan else None))


def handbook_rule_lines(body=None, rules=None):
    """해설서의 절이 가리킨 규제 가운데, 해설서를 맞춰 본 뒤에 단계나 연혁이 달라진 것(그 절을 다시 볼 일이다. 문제로 세지 않는다).
    rules는 규제 자료의 regulations다. 주지 않으면 읽는다."""
    body = read_json(handbook.SOURCE, None) if body is None else body
    listed = (read_json(handbook_rules.RULES, {}) or {}).get("regulations", []) if rules is None else rules
    return [f"해설서: {line}" for line in handbook_rules.lines(body, listed)]


def uk_lines(values=None, day=None):
    """영국 비용 추정의 자료: 읽지 못한 문서와, 새 분기가 시작되고도 요율이나 환율이 없는 것."""
    values = (read_json(ukcalc.VALUES, {}) or {}) if values is None else values
    day = day or now_kst().date()
    found = [("받아 둔 문서", why) for why in values.get("unparsed") or []]
    settled = (day - datetime.timedelta(days=UK_WAIT)).isoformat()
    for key, name in (("quarters", "요율"), ("exchange", "환율")):
        last = max((row["to"] for row in values.get(key) or []), default="")
        if last and last < settled:
            found.append((name, f"{last} 뒤의 분기에 쓰는 {name}이 아직 없음. 영국 정부의 화면에 올라왔는지 확인이 필요함"))
    return _lines("영국 비용 추정", found)


def country_lines():
    """국가별 기본값: 자료의 꼴과 근거, 받아 둔 법령의 표로 다시 만든 것과 같은지, EU 집행위원회의 엑셀과 같은지."""
    values = read_json(countries.VALUES, None)
    found = countries.problems(read_json(countries.SOURCE, None), values, read_json(countries.NAMES, None))
    try:
        if country_values.build() != values:
            found.append(("법령의 표", "받아 둔 표가 지금의 자료와 다름. python -m tools.countries.build로 다시 만들어야 하는지 확인이 필요함"))
        found += [(f"{name} {code}", f"EU 집행위원회의 엑셀과 다름: {what}") for name, code, what in country_values.differences()]
    except Unreadable as problem:
        found.append(("법령의 표", str(problem)))
    return _lines("국가별 기본값", found)


def report_lines(book=None):
    """배출량 보고서 안내: 자료의 꼴과 근거, 양식이나 사용 설명서의 새 판을 받았는지."""
    stop, tell = report.problems(report.load() if book is None else book, term_index=term_check.load(), law_texts=handbook.corpus_texts())
    return _lines("배출량 보고서 안내", stop + tell)


def roadmap_lines(day=None):
    """첫 신고 일정: 자료의 꼴과 근거, 다음 신고의 기한과 기간이 자료에 있는지."""
    body, dated = read_json(roadmap.SOURCE, None), read_json(duties.SOURCE, None)
    found = roadmap.problems(body, dated, read_json(prepare.SOURCE, None))
    return _lines("첫 신고 일정", found + (roadmap.stale(body, dated, day.isoformat() if day else None) if not roadmap.blocking(found) else []))


def qa_lines(body=None, act=None):
    """EU 공식 질의응답: 문서가 새로 나와 한 줄 답을 다시 봐야 하는 질문."""
    body = read_json(qa.SOURCE, None) if body is None else body
    act = act or qa.stored()
    if not body or not act:
        return ["질의응답: 자료나 받아 둔 문서를 읽지 못함"]
    return _lines("질의응답", qa.drifted(body, act))


def new_acts(terms, entries):
    """근거 법령을 제목에서 가리키는 문서 가운데 아직 반영하지 않은 것. [(CELEX 번호, 제목)]."""
    watch = (terms or {}).get("watch") or {}
    mentions, known = watch.get("mentions") or [], set(watch.get("known") or [])
    found = []
    for entry in entries:
        celex, title = str(entry.get("celex", "")), str(entry.get("title", ""))
        if celex and celex not in known and any(mention in title for mention in mentions):
            found.append((celex, title))
    return sorted(set(found))


def problems(entries=None, day=None):
    """참고 자료에서 사람이 볼 것 모두. day는 보는 날(datetime.date)이고, 주지 않으면 오늘이다."""
    entries = read_json(RELATED, {}).get("entries", []) if entries is None else entries
    found = _lines("CBAM 계수", factor.problems(read_json(factor.SOURCE, None)))
    found += _lines("실무 달력", duties.problems(read_json(duties.SOURCE, None)))
    terms = read_json(calc.SOURCE, None)
    found += _lines("인증서 비용 추정", calc.problems(terms, read_json(calc.GOODS, None)))
    found += _lines("영국 비용 추정", ukcalc.problems(read_json(ukcalc.SOURCE, None), read_json(ukcalc.VALUES, None))) + uk_lines(day=day)
    found += country_lines()
    found += report_lines()
    found += roadmap_lines(day)
    found += _lines("조문 잇기", crossrefs.source_problems())
    found += handbook_lines()
    found += qa_lines()
    for celex, title in new_acts(terms, entries):
        found.append(f"인증서 비용 추정: 근거 법령을 고치거나 바로잡는 것으로 보이는 새 문서 {celex}({title[:90]}). 표를 다시 받아 자료를 다시 만들어야 하는지 확인이 필요함")
    return found
