"""안내가 설명하는 판(양식과 사용 설명서)의 원문 파일을 찾고, 새 판이 게시되었는지 본다.

guide.json의 documents에 문서 id와 판(sha256의 앞 12자)을 못박아 둔다. 저장소가 새 판을 받아도 안내와 품목 목록은 못박은 판을 따르므로,
사람이 새 판을 읽고 글을 고친 뒤에 판을 바꾼다(README '배출량 보고서 안내').
"""
import re

from tools.common.jsonio import read_json

STATE = "originals/state.json"
KINDS = {   # 새 판이 다른 id로 올라오는 일이 있어 파일 이름으로도 찾는다
    "template": re.compile(r"operators?.?s?.?emissions?.?report.?template", re.I),
    "manual": re.compile(r"user.?manual.*operators?.?s?.?emissions?.?report", re.I),
}


def _documents(state=None):
    return (state if state is not None else read_json(STATE, {})).get("docs", {})


def pinned(guide, state=None):
    """못박은 판의 기록: {"template": {file, text, url, filename, bytes, pages, date} 또는 None, "manual": …}."""
    docs, found = _documents(state), {}
    for name, want in (guide.get("documents") or {}).items():
        doc = docs.get(want.get("id")) or {}
        hit = next((one for one in doc.get("versions", []) if want.get("sha") and one["sha256"].startswith(want["sha"])), None)
        found[name] = {**hit, "url": doc.get("url", ""), "filename": doc.get("filename", "")} if hit else None
    return found


def newer(guide, state=None):
    """안내가 설명하는 판보다 뒤에 받은 판이 있으면 알릴 말들."""
    docs, found = _documents(state), []
    for name, want in (guide.get("documents") or {}).items():
        doc = docs.get(want.get("id")) or {}
        versions = doc.get("versions", [])
        if versions and not versions[-1]["sha256"].startswith(want.get("sha", "?")):
            found.append((want.get("name", name), f"새 판을 받음({versions[-1]['date']}). 안내를 새 판에 맞춰 고칠 것"))
        for other in docs.values():
            if other["id"] != want.get("id") and KINDS[name].search(other.get("filename", "")) and other.get("firstSeen", "") > doc.get("firstSeen", ""):
                found.append((want.get("name", name), f"다른 주소로 올라온 새 문서가 있음: {other['filename']}({other['firstSeen']})"))
    return found
