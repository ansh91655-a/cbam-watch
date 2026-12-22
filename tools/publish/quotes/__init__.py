"""소식에 붙는 원문 발췌를 읽기 좋은 꼴(quote)로 바꾼다.

저장해 둔 발췌(excerpt)는 원문에서 그대로 잘라 온 줄들이다. 제목과 날짜, 표의 칸이 문장과 섞여 있어 그대로 보이면 조각난 글이 된다.
여기에서 그 줄들을 제목, 문장, 목록, 표로 가려 놓는다. 원문의 글자는 바꾸지 않고, 문장이나 표가 되지 않는 조각은 싣지 않는다.

quote의 꼴(없는 값은 적지 않는다)
  title   원문의 제목(영문)
  facts   [[이름, 값], …]: 채택일과 관보 게재일, 절차의 현재 단계 따위
  parts   [{"kind": "p"|"h"|"li", "text": …}]: 문장, 소제목, 목록의 줄
  table   {"head": […], "rows": [[…], …]}: 표로 된 원문(인정 현황, 절차 기록)
  note    덧붙이는 국문 설명 한 줄(손으로 적은 quote에만 쓴다)
  값과 글, 표의 칸은 [국문, 원문]으로 적어 두 말을 함께 보일 수 있다.
소식에 quote가 적혀 있으면 그것을 쓴다(표로 된 문서를 손으로 옮긴 것). 없으면 출처의 종류에 맞는 모듈이 발췌에서 만든다:
prose(보도와 안내문), journal(관보), oeil(유럽의회 절차 기록).
어느 쪽이든 영문과 수, 날짜는 발췌에 그대로 있어야 한다(evidence가 본다).
쓰는 법: python -m tools.publish.quotes [소식 id의 일부]   (꼴을 갖추지 못한 발췌와, 원문에 없는 글자가 든 quote를 보여 준다)
"""
import json
import pathlib

from tools.publish.quotes import evidence, journal, oeil, prose, shape
from tools.publish.quotes.lines import split

ITEMS = pathlib.Path(__file__).resolve().parents[3] / "data" / "items.json"

MIN_WORDS = 4  # 낱말이 이보다 적은 글은 문장으로 치지 않는다


def sound(quote):
    """읽을거리가 있는가: 문장이 하나라도 있거나, 표에 줄이 있거나, 문서의 날짜 따위가 둘 이상 있다."""
    if not quote:
        return False
    sentences = [part for part in quote.get("parts", []) if part["kind"] == "p" and len(str(part["text"]).split()) >= MIN_WORDS]
    return bool(sentences or quote.get("table", {}).get("rows") or len(quote.get("facts", [])) >= 2)


def build(item):
    """소식 하나의 quote. 보일 것이 없으면 None."""
    if item.get("withdrawn"):
        return None
    if item.get("quote"):
        return item["quote"]
    rows = split(item.get("excerpt"))
    if not rows:
        return None
    if str(item.get("sourceCode", "")).startswith("ep-oeil"):
        found = oeil.read(rows)
    else:
        found = journal.read(rows) if journal.fits(rows) else prose.read(rows)
    return found if sound(found) else None


def attach(items):
    """사이트에 싣는 소식: 발췌(excerpt) 대신 quote를 붙인 새 목록."""
    rows = []
    for item in items:
        row = {key: value for key, value in item.items() if key not in ("excerpt", "quote")}
        quote = build(item)
        rows.append({**row, "quote": quote} if quote else row)
    return rows


def accepted(item, excerpt):
    """(소식에 실을 값, 초안의 quote를 쓰지 않은 까닭). 발췌가 읽을 꼴이 되지 않으면 실을 값은 비어 있다."""
    if not excerpt:
        return {}, []
    given, why = item.get("quote"), []
    if given:
        why = shape.problems(given) or evidence.problems(given, excerpt, item.get("summary"))
        if not why and sound(given):
            return {"excerpt": excerpt, "quote": given}, []
        why = why or ["문장이나 표가 없음"]
    return ({"excerpt": excerpt} if build({**item, "quote": None, "excerpt": excerpt}) else {}), why


def problems(items):
    """[(소식 id, 무엇)]: 읽을 꼴이 되지 않는 발췌와, 원문에 없는 글자가 든 quote."""
    found = []
    for item in items:
        if item.get("withdrawn") or not (item.get("excerpt") or item.get("quote")):
            continue
        quote = build(item)
        if not sound(quote):
            found.append((item["id"], "문장이나 표가 되지 않는 발췌. 완결된 문장으로 다시 고르거나 quote를 적을 것"))
            continue
        found += [(item["id"], what) for what in shape.problems(quote) + evidence.problems(quote, item.get("excerpt"), item.get("summary"))]
    return found


def main(argv):
    items = json.loads(ITEMS.read_text(encoding="utf-8"))["items"]
    wanted = [item for item in items if not argv or argv[0] in item["id"]]
    if argv:
        for item in wanted:
            print(json.dumps({"id": item["id"], "quote": build(item)}, ensure_ascii=False, indent=1))
    found = problems(wanted)
    for item_id, what in found:
        print(f"{item_id}: {what}")
    print(f"발췌 {sum(1 for item in wanted if build(item))}건, 고칠 곳 {len(found)}곳")
    return 1 if found else 0
