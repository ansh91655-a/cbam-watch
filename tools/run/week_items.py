"""주간 작업이 다룰 지난주의 게시 항목을 고른다.

지난주는 오늘이 속한 주의 바로 앞 주(월요일부터 일요일, 한국 시각)다.
빠진 주(missedWeeks): 지난 몇 주 가운데 그 주에 나온 소식이 실렸는데 주간 요약이 없는 주. 주간 실행이 돌지 못한 주를 다음 주간 실행이 메우게 한다.
  메울 때는 --date에 그 주의 다음 월요일(missedWeeks의 date)을 주고 --audit-backfill 0으로 돌린다.
쓰는 법: python -m tools.run.week_items --out /tmp/run/week.json [--audit 5] [--date 2026-11-16]
- week.json: 기간, 그 주의 항목, 다시 대조할 표본(audit)
- 그 주의 항목은 그 주에 이 사이트에 오른 것이다(listed). 지난 소식을 한꺼번에 채운 항목(backfill 표시)은 오른 날이 뜻이 없으므로
  원문이 그 주에 나온 것(published)만 넣는다. 그 밖의 지난 소식은 주간 요약의 대상이 아니다.
  다시 대조할 표본은 지난 소식에서도 따로 뽑는다(--audit-backfill 10 --db-dir /tmp/run/db).
  데이터베이스에서 받아 둔 audits 기록에 있는 항목은 이미 대조한 것으로 보고 건너뛴다.
- 항목마다 late가 붙는다: 원문이 그 주가 시작되기 7일보다 더 전에 나온 것이면 참(뒤늦게 실은 소식). 주간 요약의 제목과 첫 문단에는 쓰지 않는다.
- 같은 폴더의 week.txt: 그 항목들의 제목과 요약을 이어 붙인 글. 주간 요약의 수치와 날짜를 대조하는 데 쓴다.
"""
import argparse
import datetime
import hashlib
import pathlib
import sys

from tools.common.jsonio import now_kst, read_json, write_json
from tools.run import dbdump

LONG_SUMMARY = 120  # 이보다 짧은 요약은 제목만 옮긴 한 줄짜리로 본다
MISSED_BACK = 4  # 요약이 빠졌는지 돌아보는 주의 수(바로 앞 주는 빼고)
LATE_DAYS = 7  # 원문이 그 주가 시작되기 이만큼보다 더 전에 나온 소식은 뒤늦게 실은 것으로 본다


def last_week(day):
    """그 날짜가 속한 주의 바로 앞 주의 (월요일, 일요일)."""
    monday = day - datetime.timedelta(days=day.weekday())
    return monday - datetime.timedelta(days=7), monday - datetime.timedelta(days=1)


def of_week(everything, start, end):
    """그 주의 항목. 원문이 나온 날이 늦은 것부터 놓고, 뒤늦게 실은 것(late)을 뒤로 보낸다.

    late: 원문이 그 주가 시작되기 LATE_DAYS일보다 더 전에 나온 것. 주말에 나와 월요일에 실은 소식은 뒤늦은 것이 아니다.
    """
    first, last = start.isoformat(), end.isoformat()
    old = (start - datetime.timedelta(days=LATE_DAYS)).isoformat()

    def published(item):
        return str(item.get("published", "") or "")[:10]

    rows = [item for item in everything
            if (first <= published(item) <= last if item.get("backfill") else first <= str(item.get("listed", "")) <= last)]
    rows = [{**item, "late": bool(published(item)) and published(item) < old} for item in rows]
    rows.sort(key=published, reverse=True)
    rows.sort(key=lambda item: item["late"])
    return rows


def backfill_sample(everything, week_id, size, db_dir):
    """한꺼번에 채운 지난 소식 가운데 아직 다시 대조하지 않은 것을 size건 고른다. 주마다 다르게, 같은 주에는 늘 같게 뽑는다.

    중요도가 높은 것, 요약이 긴 것(제목만 옮긴 한 줄짜리가 아닌 것)을 먼저 뽑는다.
    db_dir는 데이터베이스의 audits 컬렉션을 받아 둔 폴더다(없으면 모두 대조하지 않은 것으로 본다).
    """
    if size <= 0:
        return []
    done = {str(doc.get("itemId", "")) for doc in dbdump.docs(db_dir, "audits").values()} if db_dir else set()
    left = [item for item in everything if item.get("backfill") and item["id"] not in done and item.get("authoring") == "자동"]
    left.sort(key=lambda item: (item.get("importance") != "높음", len(item.get("summary", "")) < LONG_SUMMARY,
                                hashlib.sha1(f"{week_id}|{item['id']}".encode("utf-8")).hexdigest()))
    return left[:size]


def missed_weeks(everything, digests, day, back=MISSED_BACK):
    """요약이 빠진 주의 목록, 이른 것부터: [{"id", "from", "to", "date", "items"}]. 바로 앞 주는 지금 쓸 것이므로 넣지 않는다.

    그 주에 나온 소식이 없는 주는 요약을 쓰지 않는 것이 맞으므로 빠진 것으로 보지 않는다. 첫 요약보다 앞선 주도 보지 않는다.
    """
    have = {str(row.get("id", "")) for row in digests}
    if not have:
        return []
    first = min(str(row.get("from", "")) for row in digests)
    found = []
    for weeks in range(back, 0, -1):
        start, end = last_week(day - datetime.timedelta(days=7 * weeks))
        week_id = f"{start.isoformat()}_{end.isoformat()}"
        fresh = [item for item in of_week(everything, start, end) if not item["late"]]
        if week_id not in have and start.isoformat() >= first and fresh:
            found.append({"id": week_id, "from": start.isoformat(), "to": end.isoformat(), "date": (end + datetime.timedelta(days=1)).isoformat(), "items": len(fresh)})
    return found


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--audit", type=int, default=5)
    parser.add_argument("--audit-backfill", type=int, default=0)
    parser.add_argument("--db-dir", default="")
    parser.add_argument("--date", default="")
    args = parser.parse_args(argv)
    day = datetime.date.fromisoformat(args.date) if args.date else now_kst().date()
    start, end = last_week(day)
    everything = [item for item in read_json("data/items.json", {"items": []})["items"] if not item.get("withdrawn")]
    items = of_week(everything, start, end)
    week_id = f"{start.isoformat()}_{end.isoformat()}"
    # 표본은 주마다 달라지되 같은 주에는 늘 같게 뽑는다. 사람이 고친 항목은 빼고, 중요도가 높은 것을 먼저 넣는다.
    auto = [item for item in items if item.get("authoring") == "자동"]
    auto.sort(key=lambda item: (item.get("importance") != "높음", hashlib.sha1(f"{week_id}|{item['id']}".encode("utf-8")).hexdigest()))
    audit = [item["id"] for item in auto[:max(0, args.audit)]]
    in_week = {item["id"] for item in items}  # 그 주의 항목은 위의 표본에서 뽑으므로 지난 소식 표본에서는 뺀다
    older = backfill_sample([item for item in everything if item["id"] not in in_week], week_id, args.audit_backfill, args.db_dir)
    missed = missed_weeks(everything, read_json("data/digests.json", {"digests": []}).get("digests", []), day)
    out = pathlib.Path(args.out)
    write_json(out, {"id": week_id, "from": start.isoformat(), "to": end.isoformat(), "items": items, "audit": audit,
                     "auditBackfill": [item["id"] for item in older], "backfillItems": older, "missedWeeks": missed})
    text = "\n\n".join(f"{item.get('title', '')}\n{item.get('summary', '')}\n{item.get('impact', '')}" for item in items)
    out.with_suffix(".txt").write_text(text + "\n", encoding="utf-8")
    late = sum(1 for item in items if item["late"])
    print(f"지난주 {start} ~ {end}: 항목 {len(items)}건(뒤늦게 실은 것 {late}건), 다시 대조할 표본 {len(audit)}건, 지난 소식 표본 {len(older)}건")
    for week in missed:
        print(f"요약이 빠진 주: {week['from']} ~ {week['to']}(그 주의 소식 {week['items']}건). --date {week['date']}로 메운다")
    for item in items:
        mark = "*" if item["id"] in audit else " "
        when = str(item.get("published", "") or "날짜 없음")[:10]
        note = " (뒤늦게 실음)" if item["late"] else ""
        print(f" {mark} {item['id']} {when}{note} [{item.get('kind')}/{item.get('importance')}] {item.get('title', '')[:70]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
