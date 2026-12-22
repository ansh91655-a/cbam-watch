"""모은 주소를 열어 보고 결과를 적는다.

쓰는 법: python -m tools.links.run <지어 낸 사이트의 폴더> [--minutes 25]
결과(collected/links.json):
  checkedAt, total(본 주소의 수), open(열린 수), left(시간이 모자라 보지 못한 수)
  unsure: {사이트: {"count": 수, "why": 까닭}}        사람인지 확인하는 화면이나 서버 오류로 알 수 없는 것
  gone:   [{url, why, places, written, since, times}]  없어진 것. times는 이어서 없어짐으로 본 횟수다
한 사이트에는 한 번에 하나씩, 사이를 두고 연다. 여러 사이트는 함께 연다. robots.txt가 막은 주소는 열지 않는다.
"""
import argparse
import collections
import concurrent.futures
import threading
import time
import urllib.parse

from tools.common import robots
from tools.common.jsonio import read_json, stamp, today, write_json
from tools.links.gather import gather
from tools.links.visit import GONE, OPEN, UNSURE, judge

BOOK = "collected/links.json"
PAUSE = 1.0        # 한 사이트의 주소와 주소 사이에 쉬는 시간(초)
WORKERS = 12
PLACES = 6         # 한 주소가 놓인 자리를 이만큼까지 적는다


def look(urls, minutes, visit=judge, allowed=None, pause=PAUSE):
    """{주소: (판정, 까닭)}. 시간이 다 되면 남은 주소는 보지 않고 뺀다."""
    gate, lock, until = robots.Gate(cache=""), threading.Lock(), time.monotonic() + minutes * 60
    hosts = collections.defaultdict(list)
    for url in urls:
        hosts[urllib.parse.urlsplit(url).netloc.lower()].append(url)

    def permitted(url):
        with lock:                                    # robots.txt는 사이트마다 한 번만 받는다
            return (allowed or gate.check)(url)

    def one_host(rows):
        seen = {}
        for url in rows:
            if time.monotonic() > until:
                break
            ok, why = permitted(url)
            seen[url] = visit(url) if ok else (UNSURE, why)
            time.sleep(pause)
        return seen

    found = {}
    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        for seen in pool.map(one_host, sorted(hosts.values(), key=len, reverse=True)):
            found.update(seen)
    return found


def book(places, found, before=None, day=None):
    """본 결과를 앞의 기록과 이어 적는다. 이번에 알 수 없던 주소는 앞에서 없어졌다고 본 횟수를 그대로 둔다."""
    day = day or today()
    old = {row["url"]: row for row in (before or {}).get("gone", [])}
    unsure, gone = {}, []
    for url, place in places.items():
        state, why = found.get(url, (None, ""))
        kept = old.get(url)
        if state == UNSURE:
            host = unsure.setdefault(urllib.parse.urlsplit(url).netloc, {"count": 0, "why": why})
            host["count"] += 1
        if state == GONE:
            since, times = (kept["since"], kept["times"] + 1) if kept else (day, 1)
        elif state != OPEN and kept:
            since, times, why = kept["since"], kept["times"], kept["why"]
        else:
            continue
        gone.append({"url": url, "why": why, "places": place.names[:PLACES], "written": place.written, "since": since, "times": times})
    gone.sort(key=lambda row: (not row["written"], row["url"]))
    return {
        "checkedAt": stamp(), "total": len(places), "open": sum(1 for state, _ in found.values() if state == OPEN),
        "left": len(places) - len(found), "unsure": dict(sorted(unsure.items())), "gone": gone,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("site")
    parser.add_argument("--minutes", type=float, default=25)
    options = parser.parse_args()
    places = gather(options.site)
    if not places:
        print("바깥 주소를 하나도 찾지 못함(지어 낸 사이트의 폴더가 맞는지 볼 것)")
        return 1
    result = book(places, look(places, options.minutes), read_json(BOOK, {}))
    write_json(BOOK, result)
    print(f"주소 {result['total']}개: 열림 {result['open']}, 없어짐 {len(result['gone'])}, 보지 못함 {result['left']}, "
          f"알 수 없음 {sum(row['count'] for row in result['unsure'].values())}")
    for row in result["gone"]:
        print(f"- {row['why']} | {row['url']} | {', '.join(row['places'])}{'' if row['written'] else ' (글에 인용된 주소)'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
