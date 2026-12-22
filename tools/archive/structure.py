"""규정 원문 화면에 싣는 법령마다, 원본 HTML의 짜임(단계, 표, 수식 그림)을 읽어 옆의 파일에 적는다(tools.lawshape).

쓰는 법: python -m tools.archive.structure [--all]
- 짜임이 없거나, 글이 바뀌어 맞지 않게 된 법령만 받는다(--all이면 모두 다시 받는다). 모두 맞으면 아무것도 받지 않는다.
- 날마다의 수집이 돌린다. 새 법령이나 새 통합본을 받은 날에 그 짜임까지 갖추어진다. 워크플로 '소급 수집'에서 steps = eu-structure로 따로 돌릴 수도 있다.
- 받아 둔 글과 한 줄이라도 다르면 쓰지 않는다. 화면은 짜임이 없는 법령을 문단만 늘어놓은 꼴로 보여 주므로 글이 잘못 실리지는 않는다.
결과는 collected/archive/shapes/에 두고, 실패한 것은 report로 돌려준다. EU 법령은 출처를 밝히고 다시 쓸 수 있다.
"""
import json
import pathlib
import re
import sys

from tools.archive import fulltext, pending
from tools.common.jsonio import read_json
from tools.laws import catalog
from tools.lawshape import html, side

FETCHED = re.compile(r"^\[받은 곳\] (\S+)$", re.M)
ADDRESS = re.compile(r"^\[주소\] (http://publications\.europa\.eu/\S+)$", re.M)


def address_of(act, text):
    """법령의 HTML을 받을 주소. 관보에 실리기 전의 글은 집행위원회 문서 번호로, 나머지는 글의 머리에 적힌 받은 곳으로 받는다."""
    number = next((entry.get("number", "") for entry in (read_json(catalog.PENDING, {}) or {}).get("entries", []) if entry.get("name") == act["id"]), "")
    if number:
        return pending.address_of(number)
    hit = FETCHED.search(text) or ADDRESS.search(text)
    return hit.group(1) if hit else ""


def write(act, pages, source):
    """받은 HTML([(꼬리, 주소, 글)])로 옆의 파일을 쓴다. 쓰지 못하면 사유를 돌려준다."""
    text = pathlib.Path(act["path"]).read_text(encoding="utf-8")
    reader = html.join([html.read(page, address) for _, address, page in pages])
    data, files, why = side.assemble(side.body(text)[1], reader, source)
    if not why:
        side.save(act["path"], data, files)
    return why


def crawl(everything=False, fetch_pages=None):
    """짜임이 필요한 법령을 받아 적는다. fetch_pages는 시험에서 바꿔 끼운다(tools.archive.fulltext.resource_pages와 같은 꼴)."""
    fetch_pages = fetch_pages or fulltext.resource_pages
    stored, same, failures = [], 0, []
    for act in catalog.acts():
        if not pathlib.Path(act["path"]).is_file():
            continue
        if not everything and side.load(act["path"]):
            same += 1
            continue
        address = address_of(act, pathlib.Path(act["path"]).read_text(encoding="utf-8"))
        try:
            pages, why = fetch_pages(address) if address else ([], "받은 곳이 적혀 있지 않음")
            why = why or write(act, pages, address)
        except Exception as problem:
            why = f"{type(problem).__name__}: {problem}"[:160]
        if why:
            failures.append(f"{act['id']}: {why}")
        else:
            stored.append(act["id"])
    return {"stored": len(stored), "same": same, "acts": stored, "failures": failures}


if __name__ == "__main__":
    print(json.dumps(crawl("--all" in sys.argv[1:]), ensure_ascii=False))
    sys.exit(0)   # 실패해도 날마다의 수집은 이어 간다. 짜임이 없는 법령은 다음 날 다시 받는다
