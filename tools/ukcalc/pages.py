"""받아 둔 영국 정부 문서를 찾아 표와 줄로 읽는다."""
import pathlib

from tools.common.htmltext import parse_tables
from tools.common.jsonio import read_json

INDEX = "collected/archive/uk-values.json"


def load(path=INDEX):
    """{이름: 기록}"""
    return {row["name"]: row for row in (read_json(path, {}) or {}).get("pages", [])}


def like(pages, prefix, holds=""):
    """이름이 prefix로 시작하고 holds가 든 문서들(이름의 차례). 문서의 이름은 주소에서 와서 뒷부분이 바뀔 수 있다."""
    return [pages[name] for name in sorted(pages) if name.startswith(prefix) and holds in name]


def read(record):
    """(줄 목록, 표 목록). 표는 { head: 머리 칸들, rows: 머리 줄을 넣은 줄들 }"""
    html = pathlib.Path(record["htmlPath"]).read_text(encoding="utf-8")
    _, lines, tables = parse_tables(html, record["url"])
    return lines, tables


def day(record):
    """문서를 마지막으로 고친 날"""
    return str(record.get("updated", ""))[:10]
