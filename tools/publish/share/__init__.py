"""링크를 보낼 때 뜨는 미리보기가 글마다 다르게 보이도록 공유용 쪽(s/<주소>.html)을 만든다.

이 사이트는 한 쪽(index.html) 안에서 화면을 바꾸므로, 화면의 주소(#item-…)를 보내면 어느 글이든 같은 미리보기가 뜬다(# 뒤는 서버로 가지 않는다).
그래서 글마다 제목, 한 줄 설명, 그림을 적은 작은 쪽을 만들어 두고 공유 단추(site/js/ui/share.js)가 그 주소를 준다. 쪽을 열면 곧바로 그 화면으로 옮겨 간다.
- entries.py: 어떤 화면의 쪽을 만들지, 제목과 설명과 그림을 정한다
- page.py: 쪽 하나의 글(HTML)
메뉴의 말과 그림의 이름은 sources/share.json에 있다. 검색 엔진에는 드러내지 않는다(다른 쪽과 같이 noindex).
"""
import json
import pathlib

from tools.common.jsonio import read_json
from tools.publish.share import entries, page

SOURCE = "sources/share.json"
FOLDER = "s"


def picture_path(book, key):
    """그림이 놓인 자리(사이트 폴더에서 본 경로)"""
    return f"assets/share/{book['version']}/{key}.jpg"


def problems(book, folder="site"):
    """설정의 꼴과 그림 파일을 본다. [(자리, 무엇)]"""
    if not isinstance(book, dict) or not isinstance(book.get("version"), int):
        return [("sources/share.json", "읽지 못함")]
    found, keys = [], [one.get("key") for one in book.get("pictures", [])]
    if len(keys) != len(set(keys)):
        found.append(("pictures", "같은 이름이 둘 이상 있음"))
    known = set(keys)
    for key in keys:
        if not (pathlib.Path(folder) / picture_path(book, key)).is_file():
            found.append((f"pictures/{key}", "그림 파일이 없음(node tools/art/share.mjs)"))
    used = [("default", book.get("default"))] + [(f"screens/{one.get('route')}", one.get("picture")) for one in book.get("screens", [])]
    for name in ("topics", "groups", "laws"):
        used += [(f"{name}/{code}", key) for code, key in book.get(name, {}).items()]
    found += [(where, f"없는 그림을 가리킴: {key}") for where, key in used if key not in known]
    return found


def write(out, items, rules, guide, sectors, uses, topics):
    """공유용 쪽을 out/s/에 쓴다. (만든 수, 문제) 를 돌려준다. out에는 data/laws/index.json이 이미 있어야 한다."""
    out = pathlib.Path(out)
    book = read_json(SOURCE, None)
    found = problems(book, out)
    if found:
        return 0, found
    config = read_json("site/site.config.json", {})
    base = config.get("url", "")
    if not base.startswith("https://"):
        return 0, [("site/site.config.json", "사이트 주소가 없음")]
    acts = (read_json(out / "data" / "laws" / "index.json", {}) or {}).get("acts", [])
    rows = entries.collect(book, items=items, rules=rules, guide=guide, acts=acts, sectors=sectors, uses=uses, topics=topics)
    folder = out / FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    for row in rows:
        text = page.build(row, base=base, folder=FOLDER, picture=base + picture_path(book, row["picture"]), site=config.get("name", ""))
        (folder / f"{row['route']}.html").write_text(text, encoding="utf-8")
    # 공유 단추가 볼 목록: 어느 화면에 글마다의 쪽이 있는지(없는 값은 메뉴의 쪽에 붙여 보낸다)
    listed = {}
    for row in rows:
        name, _, rest = row["route"].partition("-")
        listed.setdefault(name, [])
        if rest and name != "item":   # 소식은 수가 많고 날마다 늘어나므로 목록에 적지 않는다(요약 화면이 있는 소식은 모두 쪽이 있다)
            listed[name].append(rest)
    (out / "data" / "share.json").write_text(json.dumps({"folder": FOLDER, "pages": listed}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return len(rows), []
