"""사이트에 싣는 꼴: 근거의 영문 대목을 빼고, 어느 자료에 적힌 것인지(by)와 근거 조문(refs)만 남긴다."""
import pathlib

from tools.common.jsonio import read_json
from tools.publish import crossrefs, handbook
from tools.publish.report import versions

HIDDEN = ("template", "manual", "laws", "cells")


def _refs(laws, known):
    refs = []
    for one in laws or []:
        ref = {"act": one["act"], "part": one.get("part", "")}
        ref["label"] = crossrefs.label(known, ref["act"], ref["part"]) if ref["act"] in known["acts"] else ref["act"]
        if ref not in refs:
            refs.append(ref)
    return refs


def _clean(node, known):
    if isinstance(node, list):
        return [_clean(one, known) for one in node]
    if not isinstance(node, dict):
        return node
    # 설명 그림은 그대로 둔다(그림의 표에도 cells가 있다)
    out = {key: value if key == "figure" else _clean(value, known) for key, value in node.items() if key not in HIDDEN}
    by = [name for name in ("template", "manual") if node.get(name)]
    refs = _refs(node.get("laws"), known) if isinstance(node.get("laws"), list) else []
    if by and "cell" not in node:   # 표의 줄은 모두 양식의 칸이므로 따로 적지 않는다
        out["by"] = by
    if refs:
        out["refs"] = refs
    return out


def shaped(book, laws_dir):
    """{"guide": …, "sheets": …, "checklist": …}."""
    known = handbook.known_laws(read_json(pathlib.Path(laws_dir) / "index.json", {}))
    files = versions.pinned(book["guide"])
    out = {name: _clean({key: value for key, value in book[name].items() if key != "documents"}, known) for name in ("guide", "sheets", "checklist")}
    out["guide"]["documents"] = {name: {**{key: value for key, value in want.items() if key != "sha"}, "url": files[name]["url"], "filename": files[name]["filename"], "bytes": files[name]["bytes"], "pages": files[name]["pages"]}
                                 for name, want in book["guide"]["documents"].items()}
    return out
