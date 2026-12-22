"""유럽의회 입법 관측소(OEIL)의 절차 기록: 화면의 칸이 줄마다 흩어진 발췌를 날짜, 기록, 문서 번호의 표로 되돌린다.

발췌에는 두 꼴이 있다: 표의 칸을 '|'로 이은 줄("07/12/2026 | Vote in committee, 1st reading | PE798.526")과, 칸마다 한 줄씩 적힌 것.
기록의 이름(EVENTS)에 있는 말만 표에 올린다. 없는 말은 날짜가 바로 앞에 있을 때만 영문 그대로 올린다.
"""
import re

from tools.publish.quotes.lines import date_of, iso

PROCEDURE = re.compile(r"^\d{4}/\d{4}\([A-Z]{3}\)$")
REFERENCE = re.compile(r"^(?:(?:PE\d|T\d|A\d|COM\(|SWD\(|SEC\(|C\(|GEDA/|CES\d|CDR\d|N\d|\d{5}/\d)\S*\s*)+$")
COMMITTEE = re.compile(r"^[A-Z]{4}$")
HEADERS = {"Full procedure", "Status", "Forecasts", "Date", "Subject", "Document type", "Reference", "Summary", "Institution/body", "Key players", "Key events",
           "Committee for opinion", "Committee responsible", "Rapporteur", "Rapporteur for opinion", "Appointed"}
EVENTS = {
    "Legislative proposal published": "입법 제안 공개",
    "Legislative proposal": "입법 제안",
    "Committee referral announced in Parliament, 1st reading": "위원회 회부(제1독회)",
    "Committee opinion": "위원회 의견",
    "Committee draft report": "위원회 보고서 초안",
    "Vote in committee, 1st reading": "제1독회 위원회 표결",
    "Committee report tabled for plenary, 1st reading": "위원회 보고서의 본회의 상정(제1독회)",
    "Matter referred back to the committee responsible for interinstitutional negotiations": "기관 간 협상을 위한 소관 위원회 환송",
    "Text agreed during interinstitutional negotiations": "기관 간 협상 합의문",
    "Coreper letter confirming interinstitutional agreement": "기관 간 합의 확인 서한",
    "Approval in committee of the text agreed at 1st reading interinstitutional negotiations": "제1독회 기관 간 합의문의 위원회 승인",
    "Debate in Parliament": "본회의 토론",
    "Vote in plenary scheduled": "본회의 표결 예정",
    "Indicative plenary sitting date, 1st reading": "제1독회 본회의 예정일",
    "Results of vote in Parliament": "본회의 표결 결과",
    "Decision by Parliament, 1st reading": "유럽의회 제1독회 결정",
    "Act adopted by Council after Parliament's 1st reading": "이사회 채택(유럽의회 제1독회 이후)",
    "Final act signed": "최종 법령 서명",
    "Final act published in Official Journal": "최종 법령의 관보 게재",
    "Economic and Social Committee: opinion, report": "유럽경제사회위원회 의견",
}
STATES = {
    "Awaiting committee decision": "위원회 결정 대기",
    "Awaiting Parliament's position in 1st reading": "유럽의회 제1독회 입장 대기",
    "Awaiting Council's 1st reading position": "이사회 제1독회 입장 대기",
    "Awaiting signature of act": "서명 대기",
    "Procedure completed": "절차 완료",
}
COMMITTEES = {"ENVI": "환경위원회", "BUDG": "예산위원회", "TRAN": "교통관광위원회", "ITRE": "산업연구에너지위원회", "INTA": "국제통상위원회", "ECON": "경제통화위원회", "IMCO": "내부시장소비자보호위원회"}


def _named(text, names):
    """[국문 이름, 원문]. 이름을 정해 두지 않은 말은 원문 그대로 둔다."""
    return [names[text], text] if text in names else text


def _row(date, event, reference="", committee=""):
    name = _named(event, EVENTS)
    if committee and isinstance(name, list):
        where = f"{COMMITTEES[committee]}, {committee}" if committee in COMMITTEES else committee
        name = [f"{name[0]}({where})", name[1]]
    return [iso(date), name, " ".join(reference.split())]


def _cells(line):
    """'|'로 이은 줄 하나를 표의 줄로. 머리글이거나 기록이 아니면 None."""
    cells = [cell.strip() for cell in line.split("|")]
    cells = [cell for cell in cells if cell and cell not in HEADERS]
    date = next((date_of(cell) for cell in cells if date_of(cell)), None)
    reference = " ".join(cell for cell in cells if REFERENCE.match(cell))
    texts = [cell for cell in cells if not date_of(cell) and not REFERENCE.match(cell)]
    event = next((text for text in texts if text in EVENTS), texts[-1] if texts else "")
    return _row(date, event, reference) if date and event else None


def _flat(tokens):
    """칸마다 한 줄씩 적힌 것에서 기록을 찾는다: '날짜, 기록[, 문서]'이거나 '기록[, 위원회], 문서, 날짜'다."""
    rows, at = [], 0
    while at < len(tokens):
        here, rest = tokens[at], tokens[at + 1:at + 4]
        if date_of(here) and rest and not date_of(rest[0]) and not REFERENCE.match(rest[0]):
            reference = rest[1] if len(rest) > 1 and REFERENCE.match(rest[1]) else ""
            rows.append(_row(date_of(here), rest[0], reference))
            at += 3 if reference else 2
            continue
        if here in EVENTS:
            committee = rest[0] if rest and COMMITTEE.match(rest[0]) else ""
            after = rest[1:] if committee else rest
            if len(after) > 1 and REFERENCE.match(after[0]) and date_of(after[1]):
                rows.append(_row(date_of(after[1]), here, after[0], committee))
                at += 4 if committee else 3
                continue
        at += 1
    return rows


def read(lines):
    number = next((line for line in lines if PROCEDURE.match(line)), "")
    state = next((text for line in lines for text in [cell.strip() for cell in line.split("|")] if text in STATES or text.startswith("Awaiting ")), "")
    left = [line for line in lines if line != number and line != state and line not in HEADERS]
    title = next((line for line in left if "|" not in line and not date_of(line)), "")
    piped = [_cells(line) for line in left if "|" in line and state not in [cell.strip() for cell in line.split("|") if state]]
    flat = _flat([line for line in left if "|" not in line and line != title])
    rows = []
    for row in sorted((row for row in piped + flat if row), key=lambda row: row[0]):  # 같은 날의 기록은 원문의 차례대로
        if row not in rows:
            rows.append(row)
    facts = [["절차 번호", number]] if number else []
    if state:
        facts.append(["현재 단계", _named(state, STATES)])
    quote = {"title": title, "facts": facts}
    if rows:
        width = 3 if any(row[2] for row in rows) else 2
        quote["table"] = {"head": ["날짜", "기록", "문서"][:width], "rows": [row[:width] for row in rows]}
    return quote
