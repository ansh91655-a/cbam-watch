"""지어 낸 사이트의 자료(data/**/*.json)에서 바깥 주소를 모은다.

돌려주는 것: {주소: Place}. Place.names는 그 주소가 놓인 자리(예: "소식 20261222-uk-govuk-3a7e3d")고,
Place.written은 우리가 링크로 적은 주소인지, 규정이나 안내 자료의 글에 인용된 주소인지다.
글에 인용된 주소는 원문의 것이라 열리지 않아도 고칠 수 없으므로 따로 센다.
"""
import dataclasses
import json
import pathlib
import re

ADDRESS = re.compile(r"https?://[^\s\"'<>]+\Z")
QUOTED = re.compile(r"https?://(?:[^\s()<>‘’“”\"'가-힣]|\([^\s()<>‘’“”\"'가-힣]*\))+")
MENUS = {
    "items": "소식", "regulations": "규제", "handbook": "해설서", "procedures": "입법 절차", "duties": "의무 일정", "toolkit": "기업 활용 자료",
    "events": "일정", "calc": "비용 추정", "cn": "품목 코드", "factor": "CBAM 계수", "sectors": "부문별 정보", "refs": "관련 법령",
    "documents": "문서 자료실", "laws": "규정 원문", "qa": "공식 질의응답", "prices": "인증서 가격",
    "digests": "주간 요약", "topics": "주제", "terms": "용어집", "prepare": "역할별 준비", "roadmap": "첫 신고 일정", "routes": "생산공정", "site": "사이트 정보",
}
UNSHOWN = {"fetched"}        # 화면에 나오지 않는 값(자료를 받아 온 주소)
TEXTS = {"parts"}            # 규정과 안내 자료의 본문. 여기에 적힌 주소는 원문이 인용한 것이다
SKIPPED = ("data/diffs/",)   # 개정 전후의 비교. 같은 글이 규정 원문에 있다
SAMPLE = re.compile(r"https?://(?:www\.)?(?:example\.(?:com|org|net)|localhost)\b", re.I)


@dataclasses.dataclass
class Place:
    names: list
    written: bool


def _walk(node, name, quoted):
    """(주소, 놓인 자리, 글에 인용된 것인가)를 차례로 낸다. name은 가장 가까운 항목의 이름이다."""
    if isinstance(node, dict):
        own = node.get("id") or node.get("code")
        here = f"{name} {own}" if isinstance(own, str) and own and own not in name.split() else name
        for key, value in node.items():
            if key not in UNSHOWN:
                yield from _walk(value, here, quoted or key in TEXTS)
    elif isinstance(node, list):
        for value in node:
            yield from _walk(value, name, quoted)
    elif isinstance(node, str) and "http" in node:
        if quoted:
            for hit in QUOTED.findall(node):
                yield hit.rstrip(".,;:"), name, True
        elif ADDRESS.match(node):
            yield node, name, False


def gather(root):
    root = pathlib.Path(root)
    found = {}
    for file in sorted(root.glob("data/**/*.json")):
        path = file.relative_to(root).as_posix()
        if path.startswith(SKIPPED):
            continue
        menu = path.split("/")[1].removesuffix(".json")
        try:
            body = json.loads(file.read_text(encoding="utf-8"))
        except ValueError:
            continue
        for url, name, quoted in _walk(body, MENUS.get(menu, menu), False):
            if SAMPLE.match(url) or "." not in url.split("/")[2]:
                continue
            place = found.setdefault(url.split("#")[0], Place([], False))
            place.written = place.written or not quoted
            if name not in place.names:
                place.names.append(name)
    return found
