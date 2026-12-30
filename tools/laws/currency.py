"""법령마다 지금 적용되는 글을 싣고 있는지를 가린다. 규정 원문의 목록과 문서의 머리가 그 결과를 한 줄로 적는다.

EU 법령의 제목에는 그 법령이 다른 법령을 고치는 것인지가 적힌다("amending and correcting Implementing Regulation (EU) 2025/486 …").
날마다 받는 연관 문서 기록(collected/archive/eur-lex-related.json)의 제목에서 고치는 법령과 고쳐지는 법령의 짝을 읽고,
통합본의 머리에 적힌 개정 법령의 번호와 견줘 다섯 가지로 가린다.

- consolidated: 개정·정정을 반영한 통합본을 싣고 있다
- behind: 개정하거나 정정한 법령이 있는데, 싣고 있는 글에는 반영되지 않았다(통합본이 아직 없거나 더 늦은 개정이 있다)
- changer: 다른 법령을 고치는 법령이다
- past: 전환기간에만 적용된 법령이다
- asis: 기록을 살핀 날까지 개정하거나 정정하는 규정이 없다
관보의 정오표(CELEX 번호가 …R(01)로 끝나는 것)는 고친 언어본과 함께 적는다(tools/laws/corrigenda.py). 영어본을 고치지 않은 것이면 아래의 영문에 영향이 없다고 밝힌다.
관보에 실리기 전의 글(celex가 없는 것)과, 그 기록에 들지 않는 법령(CBAM 규정에 근거하지 않은 것)은 가리지 않는다.
"""
import re

from tools.archive import consolidated
from tools.common.jsonio import read_json
from tools.laws import catalog, corrigenda, effect

TONGUES = {"Swedish": "스웨덴어", "German": "독일어", "French": "프랑스어", "Spanish": "스페인어", "Italian": "이탈리아어", "Polish": "폴란드어", "Dutch": "네덜란드어", "Danish": "덴마크어", "Finnish": "핀란드어"}   # 한 언어본만 고치는 정정
LEAD = re.compile(r"\b(amending and correcting|correcting|amending) (?:the (\w+) language version of )?(?:Commission )?(?:Implementing |Delegated )?(?:Regulation|Decision|Directive) \((?:EU|EC)\) (?:No )?(\d{4}/\d+)")
ANNEXES = re.compile(r"as regards Annex(?:es)? ([IVX]+(?:(?:, | and )[IVX]+)*) thereto")
VERBS = {"amending and correcting": "개정·정정", "correcting": "정정", "amending": "개정"}
KINDS = (("Implementing Regulation", "이행규정"), ("Delegated Regulation", "위임규정"), ("Implementing Decision", "이행결정"), ("Regulation", "규정"))
PAST = {"32023R1773": "전환기간(2023년 10월 1일~2025년 12월 31일)의 보고 의무를 정한 규정입니다. 2026년 1월 1일에 시작된 확정기간의 의무는 CBAM 규정과 다른 하위 법령에서 확인해 주세요."}

# 통합본의 머리에는 반영했다고 적혀 있으나 본문에는 없는 정정. {(고쳐지는 법령, 고치는 법령): 무엇인지}. 개정 규정의 새 문구를 통합본과 견줘 찾은 것이며, 새 통합본이 나오면 다시 본다
GAPS = {("2025/486", "2025/2549"): "제22조(3)의 인용 조문을 제25조에서 제26조로 고친 정정"}


def _long(day):
    year, month, date = (int(piece) for piece in str(day)[:10].split("-"))
    return f"{year}년 {month}월 {date}일"


def _korean_annexes(title):
    """제목에 적힌 부속서: 'Annexes I and IV thereto' → ['I', 'IV']."""
    hit = ANNEXES.search(title)
    return re.findall(r"[IVX]+", hit.group(1)) if hit else []


def changes(entries):
    """[{"target": "2025/486", "only": "", "by": "2025/2549", "celex", "day", "verb", "kind", "annexes", "applies"}]: 다른 법령을 고치는 법령들. 이른 것부터.

    annexes는 제목에서, 제목에 없으면 받아 둔 글에서 읽는다. applies는 채택한 날보다 뒤에 적용이 시작될 때 그날이다(tools/laws/effect.py).
    only는 한 언어본만 고친 정정일 때 그 언어의 이름이다(이행규정 (EU) 2023/1773의 스웨덴어본).
    """
    found = []
    for entry in entries:
        celex, title = str(entry.get("celex", "")), " ".join(str(entry.get("title", "")).split())  # 제목에는 줄바꿈 없는 빈칸이 섞여 있다
        hit = LEAD.search(title)
        if not hit or not re.fullmatch(r"3\d{4}[RDL]\d{4}", celex):
            continue
        kind = next((korean for english, korean in KINDS if english in title[:hit.start()]), "규정")
        text, day = effect.text_of(celex), str(entry.get("date", ""))
        applies = effect.applies(text)
        found.append({"target": hit.group(3), "only": TONGUES.get(hit.group(2), hit.group(2) or ""), "by": catalog.number_of(celex), "celex": celex, "day": day, "verb": VERBS[hit.group(1)], "kind": kind,
                      "annexes": _korean_annexes(title) or effect.annexes(text), "applies": applies if applies > day else ""})
    return sorted(found, key=lambda row: (row["day"], row["celex"]))


def _named(row):
    since = f", {_long(row['applies'])} 적용" if row.get("applies") else ""
    return f"{row['kind']} (EU) {row['by']}({_long(row['day'])}{since})"


def _parts(rows):
    """{조각 id: [그 부속서를 고친 법령, …]}. 화면이 그 부속서의 머리에 알림을 단다. from은 뒤늦게 적용될 때 그 시작일이다."""
    found = {}
    for row in rows:
        for name in row["annexes"]:
            found.setdefault(f"annex-{name.lower()}", []).append({"by": f"{row['kind']} (EU) {row['by']}", "verb": row["verb"], "celex": row["celex"], **({"from": row["applies"]} if row.get("applies") else {})})
    return found


def _joined(names):
    return ", ".join(names)


CLOSED = {"I", "III", "VI", "VII", "VIII"}   # 일, 삼, 육, 칠, 팔: 받침이 있는 번호


def _annexes(names, open_, closed):
    """'부속서 I과 IV' 뒤에 조사를 붙인 말. open_은 받침이 없을 때, closed는 있을 때의 조사다."""
    joined = f"{names[0]}{'과' if names[0] in CLOSED else '와'} {names[1]}" if len(names) == 2 else ", ".join(names)
    return f"부속서 {joined}{closed if names[-1] in CLOSED else open_}"


def _place(row):
    """고친 곳을 주어로: '부속서 I과 IV가', '이 법령이'."""
    return _annexes(row["annexes"], "가", "이") if row["annexes"] else "이 법령이"


def _behind(rows, shown):
    """싣고 있는 글에 반영되지 않은 개정·정정을 알리는 말. shown은 싣고 있는 통합본의 날짜(통합본이 아니면 빈 글)."""
    each = "되었고, ".join(f"{_place(row)} {_named(row)}으로 {row['verb']}" for row in rows)   # 고친 법령마다 한 마디씩
    verb = "·".join(dict.fromkeys(piece for row in rows for piece in row["verb"].split("·")))
    body = f"아래에 실은 {_long(shown)} 기준 통합본" if shown else "아래 본문"
    return f"{each}되었으나, {body}에는 반영되어 있지 않습니다. 바뀐 내용은 {verb} 규정에서 확인해 주세요."


def _gap(target, by):
    """통합본의 본문에 빠져 있는 정정을 알리는 말. 없으면 빈 글."""
    what = GAPS.get((target, by))
    return f" 다만 {what}은 EUR-Lex 통합본의 본문에 반영되어 있지 않습니다." if what else ""


def _corrigenda(act, rows, entries):
    """싣고 있는 통합본의 기준일 뒤에 관보에 실린 정오표를 알리는 말. 없으면 빈 글."""
    names = {act.get("celex"): "이 법령", **{row["celex"]: f"{row['kind']} (EU) {row['by']}" for row in rows}}
    found = [row for row in corrigenda.rows(entries) if row["act"] in names and row["date"] > str(act.get("consolidated", ""))]
    if not found:
        return ""
    days = {celex: [row["date"] for row in found if row["act"] == celex] for celex in names}
    each = _joined([f"{names[celex]}의 정오표({_joined([_long(day) for day in days[celex]])})" for celex in names if days[celex]])
    return f" 통합본의 기준일 뒤에 {each}가 관보에 게재되었습니다. {_reach(found)}"


def _reach(found):
    """정오표가 아래의 영문에 닿는지를 적은 말."""
    if corrigenda.spares_english(found):
        return f"{'·'.join(corrigenda.tongues(found))}본만 고친 것이므로 영문 본문에는 영향이 없습니다."
    return "고친 내용은 EUR-Lex에서 확인해 주세요."


def _own_corrigenda(celex, entries):
    """개정된 적이 없는 법령의 정오표를 적은 말. 확인하지 않은 법령이면 그렇다고 적는다."""
    found, day = corrigenda.of(celex, entries), corrigenda.as_of(celex)
    if found is None:
        return " 관보의 정오표가 있는지는 확인하지 않았습니다."
    until = f"{_long(day)}까지 " if day else ""
    if not found:
        return f" 관보의 정오표도 {until}게재되지 않았습니다."
    return f" 관보에는 {until}정오표 {len(found)}건({_joined([_long(row['date']) for row in found])})이 게재되었으며, {_reach(found)}"


def state(act, rows, holds=frozenset(), checked="", homes=None, entries=()):
    """법령 하나의 현행 여부: {"key", "short", "text", "acts": [함께 볼 법령의 id]}. 가릴 수 없으면 None.

    behind에는 parts({조각 id: 그 조각을 고친 법령들})도 싣는다(어느 부속서를 고쳤는지 아는 때). changer에도, 그 법령이 바꿔 넣은 부속서를 뒤에 다시 고친 법령이 있으면 싣는다.

    rows는 changes의 결과, holds는 이 법령의 통합본 머리에 적힌 개정 법령의 번호들, checked는 기록을 살핀 날이다(기록에 없는 법령이면 빈 글).
    homes는 {법령 번호: {"id", "name", "holds"}}로, 고치는 법령이 그 대상의 통합본에 반영되었는지를 볼 때 쓴다. entries는 연관 문서 기록의 줄들(정오표를 찾는다).
    """
    celex = act.get("celex", "")
    if not celex:
        return None
    if celex in PAST:
        return {"key": "past", "short": "전환기간 규정", "text": PAST[celex], "acts": []}
    number, homes = catalog.number_of(celex), homes or {}
    mine = [row for row in rows if row["target"] == number]
    waiting = [row for row in mine if row["by"] not in holds]
    if waiting:
        return {"key": "behind", "short": f"{waiting[-1]['verb']} 규정 별도 확인", "text": _behind(waiting, act.get("consolidated", "")), "acts": [row["celex"] for row in waiting],
                "parts": _parts(waiting)}
    if act.get("consolidated"):
        verbs = "·".join(dict.fromkeys(piece for row in mine for piece in row["verb"].split("·"))) or "개정"
        text = f"{_joined([_named(row) for row in mine])}의 {verbs} 내용이 반영된 통합본입니다." if mine else "개정 내용이 반영된 통합본입니다."
        text += "".join(_gap(number, row["by"]) for row in mine) + _corrigenda(act, mine, entries)
        return {"key": "consolidated", "short": f"{act['consolidated']} 통합본", "text": text, "acts": [row["celex"] for row in mine]}
    other = next((row for row in rows if row["by"] == number), None)
    if other:
        home = homes.get(other["target"])
        name = home["name"] if home else f"(EU) {other['target']}"
        where = f"의 {_annexes(other['annexes'], '를', '을')}" if other["annexes"] else "을"
        tail = f" {other['verb'].replace('·', '하거나 ')}한 내용은 해당 규정의 통합본에 반영되어 있습니다." + _gap(other["target"], number) if home and number in home["holds"] else ""
        since = f" {_long(other['applies'])}부터 적용됩니다." if other.get("applies") else ""
        again = [{**row, "annexes": both} for row in rows if row["target"] == other["target"] and row["day"] > other["day"] and row["by"] not in (home or {}).get("holds", ())
                 and (both := [part for part in row["annexes"] if part in other["annexes"]])]
        more = "".join(f" {_place(row)} 그 뒤 {_named(row)}으로 {row['verb']}되었습니다." for row in again)
        return {"key": "changer", "short": f"{other['verb']} 규정", "text": f"{name}{where} {other['verb']}하는 규정입니다.{since}{tail}{more}", "acts": ([home["id"]] if home else []) + [row["celex"] for row in again],
                **({"parts": _parts(again)} if again else {})}
    if not checked:
        return None
    return {"key": "asis", "short": "개정 규정 없음", "text": f"{_long(checked)} 기준으로 이 법령을 개정하거나 정정하는 규정은 확인되지 않았습니다.{_own_corrigenda(celex, entries)}", "acts": []}


def states(acts, holds):
    """{법령 id: 현행 여부}. acts는 싣는 문서들, holds는 {법령 번호: 통합본에 반영된 개정 법령의 번호들}이다."""
    book = read_json(consolidated.RELATED, {}) or {}
    rows = changes(book.get("entries", []))
    listed = [act for act in acts if act.get("group", "act") == "act" and act.get("celex")]
    homes = {catalog.number_of(act["celex"]): {"id": act["id"], "name": act["name"], "holds": holds.get(catalog.number_of(act["celex"]), frozenset())} for act in listed}
    known = {act["id"] for act in listed}
    seen = {str(entry.get("celex", "")) for entry in book.get("entries", [])}   # 기록이 다루는 법령(CBAM 규정에 근거한 것). 여기에 없는 법령은 개정이 있었는지 알 수 없다
    found = {}
    for act in listed:
        made = state(act, rows, homes[catalog.number_of(act["celex"])]["holds"], str(book.get("fetchedAt", ""))[:10] if act["celex"] in seen else "", homes, book.get("entries", []))
        if made:
            if made.get("parts"):   # 이 사이트에 싣지 않은 법령으로는 잇지 않는다
                made["parts"] = {part: [{**change, "celex": change["celex"] if change["celex"] in known else ""} for change in list_] for part, list_ in made["parts"].items()}
            found[act["id"]] = {**made, "acts": [celex for celex in made["acts"] if celex in known]}
    return found
