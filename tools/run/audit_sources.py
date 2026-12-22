"""게시한 소식을 다시 대조할 근거를 저장소에서 찾고, 수치·날짜·경계를 프로그램으로 견준다.

웹 화면은 예약 실행의 검색 결과에 주소가 그대로 나올 때만 열려서, 다시 대조한 것의 절반이 '확인 불가'로 끝났다.
그런데 원문은 대부분 저장소에 있다: 받아 둔 글(collected/archive의 기록이 가리키는 파일), 수집 프로그램이 읽은 원문 제목(collected/feed), 실은 발췌.

쓰는 법:
  python -m tools.run.audit_sources --id <항목 id> [<항목 id> …]   항목마다 찾은 근거(글 전체)와 프로그램 대조의 결과
  python -m tools.run.audit_sources --all                        게시한 소식을 모두 훑어, 원문과 다른 것이 있는 항목만
출력은 JSON이다. 항목마다
- kind: 저장소 글(본문이 있음), 수집 기록(원문 제목과 올라온 날만 있음), 발췌(실은 발췌만 있음), 없음
- texts: [{"path", "text"}] (--id로 물었을 때만)
- mismatches: 원문과 다르거나 원문에서 찾지 못한 날짜·수·경계. 본문이 있는 것만 어긋남으로 볼 수 있다
  (제목이나 발췌만 있으면 요약의 다른 사실은 본문에 있었을 수 있다. 그때는 경계가 다른 것만 적는다)
"""
import argparse
import difflib
import json
import pathlib
import sys

from tools.check import fact_check
from tools.collect.feed import FEED_DIR
from tools.common.jsonio import read_json

ARCHIVE = pathlib.Path("collected/archive")
BODY, TITLE, EXCERPT, NONE = "저장소 글", "수집 기록", "발췌", "없음"
ALIKE = 0.5  # 게시판의 글 제목이 이만큼은 비슷해야 같은 글로 본다
FIELDS = ("title", "summary", "impact")


def _same(url):
    """주소를 견주는 꼴. 끝의 빗금과 #뒤는 같은 화면을 가리킨다."""
    return str(url or "").split("#")[0].rstrip("/")


def _alike(one, other):
    return difflib.SequenceMatcher(None, "".join(str(one).split()), "".join(str(other).split())).ratio()


class Library:
    """저장소에 있는 원문을 주소로 찾는 표. 한 번 만들어 여러 항목에 쓴다."""

    def __init__(self, archive=ARCHIVE, feed=FEED_DIR):
        self.bodies, self.listed, self.titles = {}, {}, {}
        for index in sorted(pathlib.Path(archive).glob("*.json")):
            for entry in (read_json(index, {}) or {}).get("entries", []) or []:
                if not isinstance(entry, dict) or not entry.get("url"):
                    continue
                if entry.get("textPath"):
                    self.bodies.setdefault(_same(entry["url"]), set()).add(entry["textPath"])
                elif entry.get("title"):  # 국내 기관의 게시판: 글의 제목과 올라온 날, 때로 첫머리(lead)
                    self.listed.setdefault(_same(entry["url"]), []).append((str(index), entry))
        for path in sorted(pathlib.Path(feed).glob("*.json")):
            for row in (read_json(path, {}) or {}).get("items", []) or []:
                if str(row.get("text", "")).strip():
                    self.titles.setdefault(_same(row.get("url")), {})[str(row["text"])] = f"{path}(기록 {row.get('id')})"

    def _read(self, path):
        file = pathlib.Path(str(path))
        return file.read_text(encoding="utf-8", errors="replace") if path and not file.is_absolute() and file.is_file() else ""

    def _board(self, item, link):
        """게시판 기록. 여러 글이 목록 화면의 주소 하나를 함께 쓰는 곳은 올라온 날이 같고 제목이 가장 비슷한 것을 고른다."""
        rows = self.listed.get(link, [])
        if len(rows) > 1:
            rows = [row for row in rows if row[1].get("date") == item.get("published")]
            rows = sorted(rows, key=lambda row: _alike(row[1]["title"], item.get("title")), reverse=True)[:1]
            rows = [row for row in rows if _alike(row[1]["title"], item.get("title")) >= ALIKE]
        return rows

    def evidence(self, item):
        """(종류, [{"path", "text"}]). 본문이 있으면 본문을, 없으면 원문 제목이나 발췌를 준다."""
        link = _same(item.get("link"))
        found = [{"path": path, "text": self._read(path)} for path in sorted(self.bodies.get(link, ()))]
        found = [one for one in found if one["text"].strip()]
        if found:
            return BODY, found
        board = self._board(item, link)
        if board:
            return TITLE, [{"path": path, "text": "\n".join(str(entry.get(name) or "") for name in ("date", "title", "lead")).strip()} for path, entry in board]
        # 목록 화면의 주소만 아는 소식은 주소로 가릴 수 없다(여러 소식이 같은 주소를 쓴다). 그 주소의 기록이 하나뿐일 때만 쓴다
        titles = self.titles.get(link, {})
        if len(titles) == 1:
            return TITLE, [{"path": path, "text": text} for text, path in titles.items()]
        if str(item.get("excerpt", "")).strip():
            return EXCERPT, [{"path": "data/items.json", "text": item["excerpt"]}]
        return NONE, []


def compare(item, kind, texts):
    """원문과 다른 것의 목록."""
    if not texts:
        return []
    sources = [one["text"] for one in texts] + ([str(item["excerpt"])] if item.get("excerpt") else [])
    result = fact_check.check("\n".join(str(item.get(field) or "") for field in FIELDS), sources)
    return fact_check.failures(result) if kind == BODY else [f"경계가 다름 {row}" for row in result["boundMismatch"]]


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", nargs="*", default=[])
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args(argv)
    items = [item for item in read_json("data/items.json", {"items": []})["items"] if not item.get("withdrawn")]
    wanted = items if args.all else [item for item in items if item["id"] in set(args.id)]
    library, rows, counts = Library(), [], {}
    for item in wanted:
        kind, texts = library.evidence(item)
        counts[kind] = counts.get(kind, 0) + 1
        row = {"id": item["id"], "kind": kind, "mismatches": compare(item, kind, texts)}
        if not args.all:
            row["texts"] = texts
        if row["mismatches"] or not args.all:
            rows.append(row)
    print(json.dumps({"checked": len(wanted), "evidence": counts, "items": rows}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
