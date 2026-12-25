"""검증을 통과한 항목을 게시 데이터(data/items.json, data/events.json)에 더한다.

데이터베이스에서 받아 둔 items와 verdicts를 읽어, 판정이 pass이고 아직 게시되지 않은 항목만 더한다.
쓰는 법: python -m tools.publish.add_items --db-dir /tmp/run/db

판정과 별도로 이 프로그램이 한 번 더 막는 것
- 형식: id, 제목, 요약, 종류, 중요도, 링크, 게시일의 꼴
- 주제(topic)는 data/topics.json의 code 가운데 하나여야 한다. 비었거나 목록에 없으면 막지 않고 '기타'(etc)로 싣고,
  결과의 topicDefaulted에 적는다(주제가 틀렸다고 검증을 통과한 소식을 묵히지 않는다).
- 사실: 저장소에 원문 글(sourceTextPath)이 있으면, 제목·요약·실무 영향에 나온 수치와 날짜가 그 글에 있고 경계(이상·초과 따위)가 같아야 한다.
  제목만으로 쓴 소식(등급 C, brief)은 수집 기록의 원문 제목과 견준다.
  검증 실행이 표기 차이라고 적은 값(factNote)만 넘어간다. 경계가 다른 것은 넘어가지 않는다.
- 날짜: 유럽의회 절차 기록의 날짜가 문서 번호의 차례와 어긋나면(tools/archive/chronology.py) 싣지 않는다.
  다른 공식 문서로 날짜를 확인했으면 factNote에 그 문서 번호(T10-0420/2026 따위)와 확인한 자료를 적는다.
원문 발췌(excerpt)는 EU 공식 출처(등급 A)이고 원문 글에 그대로 있으며, 제목과 문장이나 표로 읽힐 때(tools/publish/quotes)만 싣는다.
  낱말이나 숫자의 조각뿐이면 발췌만 빼고 싣는다(withoutExcerpt). 표로 된 문서는 초안의 quote에 표를 적어 두면 그것을 쓴다.
  quote가 발췌와 어긋나면 쓰지 않고, 까닭을 결과의 quoteDropped에 적는다.
기업 활용 자료의 값(use, series, until, untilNote, name, about: tools/publish/toolkit.py)도 꼴이 맞고 원문 글에 있는 사실일 때만 싣는다. 아니면 그 값만 빼고,
  결과의 toolkitDropped에 까닭을 적는다.
초안에 brief가 참이면(본문을 읽지 못해 제목만 옮긴 소식) 그 표시를 그대로 싣는다. 사이트가 한 줄 소식으로 보여 준다.
마지막 줄에 결과를 JSON으로 출력한다.
"""
import argparse
import json
import pathlib
import re
import sys

from tools.archive import chronology
from tools.check import dates, excerpt_check, fact_check
from tools.common.jsonio import read_json, stamp, today, write_json
from tools.publish import quotes, toolkit, topics
from tools.run import dbdump, feed_title

KINDS = {"법령", "가이던스", "가격", "입법", "제도 안내", "국내", "해외", "행사", "원문 변경", "소식"}
OEIL = "collected/archive/ep-oeil.json"  # 유럽의회 절차 기록
LEVELS = {"높음", "보통", "낮음"}
ID = re.compile(r"^[a-z0-9][a-z0-9-]{5,79}$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DATE_OR_MONTH = re.compile(r"^\d{4}-\d{2}(-\d{2})?$")
EVENT_KINDS = {"기한", "시행", "가격", "행사", "예정"}   # 예정: 의무나 시행이 아니라 자료 공개처럼 기관이 하겠다고 밝힌 일
PUBLIC_FIELDS = ["id", "published", "title", "summary", "impact", "kind", "topic", "importance", "topics", "sourceCode", "sourceName", "link", "price"]


def format_problems(item):
    found = []
    if not ID.match(str(item.get("id", ""))):
        found.append("id 형식")
    if not str(item.get("title", "")).strip() or len(item["title"]) > 120:
        found.append("제목")
    if not str(item.get("summary", "")).strip() or len(item["summary"]) > 900:
        found.append("요약")
    if item.get("kind") not in KINDS:
        found.append("종류")
    if item.get("importance") not in LEVELS:
        found.append("중요도")
    if not str(item.get("link", "")).startswith("https://"):
        found.append("링크")
    if item.get("published") and not DATE.match(str(item["published"])):
        found.append("게시일 형식")
    return found


def _source_text(item):
    """저장소 안의 원문 글. 경로가 저장소 밖을 가리키거나 파일이 없으면 None."""
    raw = str(item.get("sourceTextPath", "")).strip()
    if not raw or raw.startswith("/") or ".." in raw:
        return None
    path = pathlib.Path(raw)
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else None


def explained(failure, note):
    """판정이 적은 표기 차이(factNote)가 이 어긋남을 설명하는가. 적힌 값과 같은 날이나 수여야 한다(다른 어긋남까지 넘기지 않는다)."""
    if failure.startswith("경계가 다름"):
        return False
    if failure in note:
        return True
    big = re.fullmatch(r"([\d,.]+)\s*[만억조].*", failure)
    if big and big[1] in fact_check.numbers(note):  # '12만'의 12를 환산이라고 적은 것
        return True
    noted, rest = dates.find(note)
    months, _ = dates.find_months(rest)
    return failure in {f"{y}-{m:02d}-{d:02d}" for y, m, d in noted} | {f"{y}-{m:02d}" for y, m in months}


def fact_problems(item, verdict, source):
    """원문 글이 있을 때 수치, 날짜, 경계(이상·초과 따위)를 대조한다. 어긋나면 사유를, 아니면 빈 목록을 돌려준다.

    판정에 표기 차이(factNote)가 적혀 있으면 거기에 적힌 값만 넘어간다. 경계가 다른 것은 표기 차이가 아니므로 넘기지 않는다.
    """
    if source is None:
        return []
    text = "\n".join(str(item.get(field, "")) for field in ("title", "summary", "impact"))
    result = fact_check.check(text, source)
    note = str(verdict.get("factNote", "")).strip()
    left = [failure for failure in fact_check.failures(result) if not (note and explained(failure, note))]
    return ["사실 대조: 원문에서 찾지 못함 " + ", ".join(left)[:120]] if left else []


def _title_text(item):
    """제목만으로 쓴 소식의 원문: 수집 프로그램이 출처 화면에서 읽은 제목들. 본문 없이 실리는 소식도 수와 경계를 대조하게 한다."""
    if not (item.get("brief") is True or item.get("tier") == "C"):
        return None
    texts = [str(entry.get("text", "")) for entry in feed_title.lookup(item)["entries"]]
    return "\n".join(texts) if any(text.strip() for text in texts) else None


def doubted_dates(item, verdict, rows=None):
    """유럽의회 절차 기록의 소식이 믿기 어려운 날짜를 옮겼으면 그 까닭. 판정의 factNote가 그 문서 번호를 대고 날짜를 확인했다고 적었으면 넘어간다."""
    if not str(item.get("sourceCode", "")).startswith("ep-oeil"):
        return []
    rows = read_json(OEIL, {}).get("entries", []) if rows is None else rows
    text = "\n".join(str(item.get(field, "")) for field in ("title", "summary", "impact"))
    said, _ = dates.find(text)
    said = {f"{y}-{m:02d}-{d:02d}" for y, m, d in said} | {str(item.get("published", ""))}
    note, found = str(verdict.get("factNote", "")), []
    for at, why in chronology.doubts(rows).items():
        row = rows[at]
        code = "ep-oeil-" + str(row.get("procedure", "")).split("(")[0].replace("/", "-")
        if item["sourceCode"] == code and row.get("date") in said and not (row.get("reference") and row["reference"] in note):
            found.append(why[:160])
    return found


def checked_excerpt(item, source):
    """실어도 되는 발췌면 그 글을, 아니면 빈 글을 돌려준다."""
    excerpt = str(item.get("excerpt", "")).strip()
    if not excerpt or item.get("tier") != "A" or source is None:
        return ""
    return excerpt if excerpt_check.check(excerpt, source)["ok"] else ""


def toolkit_fields(item, source, codes):
    """초안에 적힌 기업 활용 자료의 값 가운데 실어도 되는 것과, 빼는 것의 까닭. 원문 글이 있으면 이름과 설명, 마감일도 견준다."""
    kept, dropped = {}, []
    for key in toolkit.FIELDS:
        value = item.get(key)
        if value in (None, ""):
            continue
        found = toolkit.item_problems({key: value}, codes)
        if not found and source is not None and key not in ("use", "series"):
            found = [f"{key}: 원문에서 찾지 못함 {failure}" for failure in fact_check.failures(fact_check.check(str(value), source))]
        if found:
            dropped += found
        else:
            kept[key] = value
    return kept, dropped


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--db-dir", required=True)
    args = parser.parse_args(argv)
    items = dbdump.docs(args.db_dir, "items")
    verdicts = dbdump.docs(args.db_dir, "verdicts")
    data = read_json("data/items.json", {"items": []})
    published = {item["id"] for item in data["items"]}
    events = read_json("data/events.json", {"events": []})
    event_keys = {(event["date"], event["title"]) for event in events["events"]}

    added, rejected, without_excerpt, with_note, topic_defaulted = [], [], [], [], []
    known_topics, uses, toolkit_dropped, quote_dropped = topics.codes(), {use["code"] for use in toolkit.load().get("uses", [])}, {}, {}
    for item_id, verdict in sorted(verdicts.items()):
        item = items.get(item_id)
        if verdict.get("result") != "pass" or item is None or item_id in published:
            continue
        source = _source_text(item)
        found = format_problems(item) or fact_problems(item, verdict, source if source is not None else _title_text(item)) or doubted_dates(item, verdict)
        if found:
            rejected.append({"id": item_id, "problems": found})
            continue
        row = {field: item[field] for field in PUBLIC_FIELDS if field in item and item[field] not in (None, "")}
        row.setdefault("published", "")
        row.setdefault("impact", "")
        if item.get("brief") is True:  # 본문을 읽지 못해 제목만 옮긴 소식. 사이트가 한 줄로 보여 주고, 나중에 요약 보강(tools.publish.revise)의 대상이 된다
            row["brief"] = True
        if row.get("topic") not in known_topics:
            row["topic"] = topics.OTHER
            topic_defaulted.append(item_id)
        kept, dropped = toolkit_fields(item, source, uses)
        row.update(kept)
        if dropped:
            toolkit_dropped[item_id] = dropped
        shown, unused = quotes.accepted(item, checked_excerpt(item, source))
        row.update(shown)
        if not shown and str(item.get("excerpt", "")).strip():
            without_excerpt.append(item_id)
        if unused:
            quote_dropped[item_id] = unused
        row.update({"listed": today(), "checkedAt": verdict.get("at", stamp()), "authoring": "자동"})
        data["items"].append(row)
        added.append(item_id)
        if str(verdict.get("factNote", "")).strip():
            with_note.append(item_id)
        for event in item.get("events", []) or []:
            key = (str(event.get("date", "")), str(event.get("title", "")))
            if DATE_OR_MONTH.match(key[0]) and key[1] and key not in event_keys:
                row = {"date": key[0], "title": key[1], "note": str(event.get("note", "")), "sourceName": item.get("sourceName", ""), "link": item.get("link", "")}
                if event.get("kind") in EVENT_KINDS:
                    row["kind"] = event["kind"]
                events["events"].append(row)
                event_keys.add(key)
    if added:
        data["builtAt"] = stamp()
        write_json("data/items.json", data)
        write_json("data/events.json", events)
    print(json.dumps({"added": added, "rejected": rejected, "withoutExcerpt": without_excerpt, "withFactNote": with_note, "topicDefaulted": topic_defaulted, "toolkitDropped": toolkit_dropped, "quoteDropped": quote_dropped, "total": len(data["items"])}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
