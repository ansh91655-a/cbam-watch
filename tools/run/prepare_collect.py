"""수집·작성 실행이 다룰 후보를 고른다.

저장소의 collected/feed 에서 최근 며칠의 새 항목을 읽고, 데이터베이스에 이미 기록된 후보(candidates)를 뺀다.
쓰는 법: python -m tools.run.prepare_collect --db-dir /tmp/run/db --out /tmp/run/candidates.json [--days 14] [--limit 25]

며칠을 볼지(DAYS): 수집은 저장소의 워크플로가 날마다 하지만 후보를 다루는 예약 실행은 며칠씩 돌지 못할 수 있다
(2026-11-20~24에 사용량 한도로 닷새 동안 돌지 못했다). 닷새만 보던 때에는 그 사이에 모인 항목이 창 밖으로 나가 다시는 후보가 되지 못했다.
이미 다룬 후보는 기록으로 걸러지므로 길게 봐도 다시 다루지 않는다.
"""
import argparse
import datetime
import sys

from tools.common.jsonio import now_kst, read_json, write_json
from tools.publish import shelf
from tools.run import dbdump

DAYS = 14


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--db-dir", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--days", type=int, default=DAYS)
    parser.add_argument("--limit", type=int, default=25)
    args = parser.parse_args(argv)

    registry = read_json("sources/registry.json", {"sources": []})["sources"]
    by_code = {source["code"]: source for source in registry}
    by_code["ec-documents"] = {"code": "ec-documents", "name": "EC CBAM 문서(원문 대장)", "tier": "A", "group": "EU 공식",
                               "url": "https://taxation-customs.ec.europa.eu/carbon-border-adjustment-mechanism/cbam-legislation-and-guidance_en"}
    known = dbdump.ids(args.db_dir, "candidates")
    today = now_kst().date()
    fresh, waiting = [], 0
    for back in range(args.days - 1, -1, -1):  # 오래된 날부터
        date = (today - datetime.timedelta(days=back)).isoformat()
        feed = read_json(f"collected/feed/{date}.json", None)
        for item in (feed or {}).get("items", []):
            if item["id"] in known or not shelf.listed(by_code.get(item["source"], {})):
                continue  # 이미 다룬 후보이거나, 사이트에 싣지 않기로 한 출처(sources/registry.json의 listed)의 옛 수집분
            if len(fresh) >= args.limit:
                waiting += 1
                continue
            source = by_code.get(item["source"], {})
            item.update({"feedDate": date, "sourceName": source.get("name", item["source"]), "tier": source.get("tier", "C"), "sourceUrl": source.get("url", "")})
            fresh.append(item)
    # 직접 여는 출처. find는 그 화면을 찾는 검색어다(웹 읽기는 검색 결과에 나온 주소만 사람 없이 열 수 있다)
    claude_sources = [{"code": s["code"], "name": s["name"], "url": s["url"], "find": s.get("find", ""), "tier": s["tier"], "note": s.get("note", ""), "ops": s.get("ops", "")}
                      for s in registry if s.get("collector") == "claude"]
    status = read_json("collected/status.json", {})
    write_json(args.out, {"today": today.isoformat(), "candidates": fresh, "waiting": waiting, "claudeSources": claude_sources, "collectCheckedAt": status.get("checkedAt", "")})
    print(f"새 후보 {len(fresh)}건(다음으로 미룬 것 {waiting}건), 직접 열 출처 {len(claude_sources)}곳, 자동 수집 시각 {status.get('checkedAt', '없음')}")
    for item in fresh:
        print(f"  {item['id']} [{item['source']}/{item['kind']}/{item['tier']}] {item['text'][:80]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
