"""출처 후보 점검: 닿는지, robots.txt가 자동 읽기를 허용하는지, 핵심어가 든 글이 있는지만 본다.

후보는 sources/probes/korea.json에 적고 결과는 originals/_probe/korea.json에 쓴다. `python -m tools.probe.candidates`로 돌린다.
"""
import concurrent.futures
import html as entities
import json
import pathlib
import re

from tools.common import robots
from tools.common.htmltext import decode, parse_tables
from tools.common.net import fetch, header

PLAN = pathlib.Path("sources/probes/korea.json")
OUT = pathlib.Path("originals/_probe/korea.json")
FIELD = "<{0}[^>]*>(.*?)</{0}>"


def _plain(text):
    text = re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", text or "", flags=re.S)
    return re.sub(r"\s+", " ", entities.unescape(re.sub(r"<[^>]+>", " ", text))).strip()


def feed_items(body):
    """RSS의 항목들: (제목, 주소, 날짜)."""
    rows = []
    for block in re.findall(r"<item[ >].*?</item>", body, flags=re.S):
        got = {name: _plain((re.search(FIELD.format(name), block, flags=re.S) or [None, ""])[1]) for name in ("title", "link", "pubDate", "dc:date")}
        rows.append((got["title"], got["link"], got["pubDate"] or got["dc:date"]))
    return rows


def look(name, url, keywords):
    row = {"name": name, "url": url}
    try:
        allowed, why = robots.check(url)
        row["robots"] = "허용" if allowed else why[:80]
        if not allowed:
            return row
        status, headers, body, error = fetch(url, timeout=25, retries=0)
        row.update({"status": status, "bytes": len(body), "type": header(headers, "Content-Type")[:40], "error": error[:80]})
        if status != 200:
            return row
        text = decode(body, header(headers, "Content-Type"))
        found = feed_items(text)
        if not found:
            links, _, _ = parse_tables(text, url)
            found = [(label, link, "") for link, label in links if len(label) > 7]
        row["count"] = len(found)
        row["first"] = [f"{title[:50]} | {date[:25]}" for title, _, date in found[:2]]
        row["hits"] = [[title[:90], link[:160], date[:25]] for title, link, date in found if any(word.lower() in f"{title} {link}".lower() for word in keywords)][:8]
        if name == "korea-rsspage":
            row["feeds"] = sorted(set(re.findall(r"[\w./:]*?/rss/[\w-]+\.xml", text)))[:80]
    except Exception as error:  # 한 곳이 실패해도 나머지는 본다
        row["error"] = f"{type(error).__name__}: {error}"[:120]
    return row


def main():
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    with concurrent.futures.ThreadPoolExecutor(12) as pool:
        rows = list(pool.map(lambda one: look(one[0], one[1], plan["keywords"]), plan["targets"]))
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    for row in rows:
        print(row["name"], row.get("status", "-"), row.get("robots", "")[:30], row.get("count", ""), len(row.get("hits", [])))


if __name__ == "__main__":
    main()
