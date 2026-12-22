"""RSS로 새 글을 알려 주는 출처(국내 전문지)를 읽는다. 제목, 주소, 게시일만 쓰고 본문은 다루지 않는다.

목록 화면을 긁지 않고 그 매체가 공개한 RSS를 쓰므로, 화면 구조가 바뀌어도 읽을 수 있고 메뉴 이름이 섞이지 않는다.
RSS는 최근 글 수십 건만 담으므로 날마다 돌아야 빠지지 않는다. 출처 설정의 watch에 "rss"를 적으면 이 모듈이 맡는다.
"""
import html
import re

MAX_TEXT = 300
ITEM = re.compile(r"<item[\s>].*?</item>", re.S)
CDATA = re.compile(r"<!\[CDATA\[(.*?)\]\]>", re.S)
DATE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
MONTHS = {name: at for at, name in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), start=1)}
RFC_DATE = re.compile(r"(\d{1,2}) ([A-Z][a-z]{2})[a-z]* (\d{4})")


def _field(block, name):
    hit = re.search(rf"<{name}(?:\s[^>]*)?>(.*?)</{name}>", block, re.S)
    text = CDATA.sub(r"\1", hit[1]) if hit else ""
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", html.unescape(text))).split())


def day(text):
    """RSS의 날짜 글을 YYYY-MM-DD로. "2026-12-22 15:22:09"와 "Tue, 22 Dec 2026 …" 두 꼴을 읽고, 모르는 꼴이면 빈 글."""
    hit = DATE.search(text)
    if hit:
        return hit[0]
    hit = RFC_DATE.search(text)
    return f"{hit[3]}-{MONTHS[hit[2]]:02d}-{int(hit[1]):02d}" if hit and hit[2] in MONTHS else ""


def secure(url):
    """기사 주소를 https로 맞춘다(같은 글이 http와 https 두 주소로 두 번 잡히지 않게)."""
    return re.sub(r"^http://", "https://", url)


def entries(source, body, keywords):
    """핵심어가 제목에 든 글만 항목으로 만든다: ({key, kind, text, url, published} 목록, 세어 본 수)."""
    found, total = {}, 0
    for block in ITEM.findall(body):
        total += 1
        title, url = _field(block, "title"), secure(_field(block, "link"))
        if not title or not url.startswith("https://"):
            continue
        if source.get("filter") and not any(word.lower() in title.lower() for word in keywords):
            continue
        entry = {"key": "u:" + url, "kind": "link", "text": title[:MAX_TEXT], "url": url}
        published = day(_field(block, "pubDate") or _field(block, "dc:date"))
        found[entry["key"]] = {**entry, "published": published} if published else entry
    return list(found.values()), {"links": total, "lines": 0, "rows": 0}
