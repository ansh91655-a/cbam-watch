"""사이트에 싣는 출처를 가린다.

출처 대장(sources/registry.json)의 listed가 거짓인 출처의 소식은 사이트 자료(목록, 검색, 건수, 피드, 관련 소식)에 넣지 않는다.
원문이 유료라 읽는 사람이 열어 볼 수 없는 매체가 그렇다. 저장소의 자료(data/items.json)는 지우지 않으므로 값을 바꾸면 다시 실린다.
"""
from tools.common.jsonio import read_json

REGISTRY = "sources/registry.json"


def listed(source):
    """그 출처를 사이트에 싣는가. 적혀 있지 않으면 싣는다."""
    return source.get("listed", True) is not False


def hidden(path=REGISTRY):
    """싣지 않는 출처의 코드들."""
    return {source["code"] for source in (read_json(path, {}) or {}).get("sources", []) if not listed(source)}


def visible(items, codes):
    """싣지 않는 출처(codes)의 소식을 뺀 새 목록. 차례는 그대로다."""
    return [item for item in items if item.get("sourceCode") not in codes]
