"""하위 법령(이행규정, 위임규정)의 통합본을 찾는다. 통합본은 개정한 내용을 이어 붙여 지금 적용되는 글 하나로 만든 것이다.

하위 법령이 개정되면 EU 출판국이 통합본을 낸다. 번호는 '02025R0486-20251225'처럼 법령 번호의 첫 글자를 0으로 바꾸고 기준일을 붙인 꼴이다.
통합본이 나와 있는데 처음 관보에 실린 글을 그대로 실으면, 이미 바뀐 조문을 지금의 조문으로 잘못 읽게 된다.
통합본이 나왔는지는 EU 법령 데이터베이스의 연관 문서 기록(collected/archive/eur-lex-related.json, 날마다의 수집이 갱신한다)에서 안다.
CBAM 규정(2023/956)의 통합본은 tools.cn.refresh와 tools.archive.fulltext가 따로 다룬다.
"""
import re

from tools.cn import versions
from tools.common.jsonio import read_json

RELATED = "collected/archive/eur-lex-related.json"
PUBLISHED = re.compile(r"^(\d{1,2})\.(\d{1,2})\.(\d{4})$")  # 관보에 실린 글의 머리에 적힌 날(18.3.2025)
HEAD = 20                                                  # 그 날을 찾아 볼 줄 수


def related():
    return (read_json(RELATED, {}) or {}).get("entries", [])


def newest(celex, entries=None):
    """법령(32025R0486)의 가장 새 통합본의 번호(02025R0486-20251225). 통합본이 없으면 빈 글."""
    return versions.newer_consolidated(f"0{celex[1:]}-", related() if entries is None else entries)


def code_of(celex, entries=None):
    """그 법령에서 받을 글의 번호: 통합본이 있으면 가장 새 통합본, 없으면 관보에 실린 글."""
    return newest(celex, entries) or celex


def published_on(lines):
    """관보에 실린 글의 머리에 적힌 날을 '2025-03-18' 꼴로. 없으면 빈 글(통합본에는 이 줄이 없다)."""
    hit = next((match for match in map(PUBLISHED.match, (line.strip() for line in lines[:HEAD])) if match), None)
    return f"{hit.group(3)}-{int(hit.group(2)):02d}-{int(hit.group(1)):02d}" if hit else ""


def behind(stored, entries=None):
    """받아 둔 글보다 새 통합본이 나온 법령: [(법령 번호, 받아 둔 글의 번호, 새 통합본의 번호)]. stored는 eu-acts.json의 entries다."""
    entries = related() if entries is None else entries
    rows = [(row.get("celex", ""), row.get("code") or row.get("celex", ""), newest(row.get("celex", ""), entries)) for row in stored if row.get("celex")]
    return [(celex, code, new) for celex, code, new in rows if new and new != code and ("-" not in code or new > code)]
