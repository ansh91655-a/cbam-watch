"""묶음을 파일로 쓰고, 쓴 파일이 온전한지 본다."""
import hashlib
import json
import pathlib

from tools.publish.homepage import check

VERSION = 1
FOLDER = f"homepage/v{VERSION}"
FILES = len(check.NEED) + 1  # 묶음의 파일 수: 줄로 된 파일과 calc. 목록(manifest)은 세지 않는다


def text(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=False) + "\n"


def count(name, body):
    return len(body if name == "calc" else check.lines(name, body))


def manifest(bodies, config):
    """받은 쪽이 파일이 온전한지 보는 표. 만든 시각은 적지 않는다(적으면 바뀐 것이 없는 날에도 사이트를 다시 싣게 된다).
    collected와 priceChecked는 출처와 가격표를 마지막으로 확인한 날이다. 홈페이지가 화면에 적고, 오래되면 담당자에게 알린다."""
    day = lambda name: str(config.get(name) or "")[:10]
    return {"version": VERSION, "site": config.get("url", ""), "collected": day("lastCollected"), "priceChecked": day("priceChecked"), "files": {
        name: {"asOf": str(as_of or "")[:10], "rows": count(name, body), "sha256": hashlib.sha256(text(body).encode("utf-8")).hexdigest()} for name, (body, as_of) in bodies.items()}}


def save(data_out, bodies, config):
    folder = pathlib.Path(data_out) / FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    for name, (body, _) in bodies.items():
        (folder / f"{name}.json").write_text(text(body), encoding="utf-8")
    (folder / "manifest.json").write_text(text(manifest(bodies, config)), encoding="utf-8")


def verify(folder):
    """(파일마다의 말, 문제). 목록에 적힌 파일이 모두 있고 지문과 줄 수가 같은지 본다."""
    folder = pathlib.Path(folder)
    try:
        listed = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))["files"]
    except (OSError, ValueError, KeyError, TypeError) as error:
        return [], [("manifest", f"읽지 못함: {type(error).__name__}")]
    told, found = [], []
    for name, info in listed.items():
        try:
            raw = (folder / f"{name}.json").read_bytes()
            body = json.loads(raw)
        except (OSError, ValueError) as error:
            found.append((name, f"읽지 못함: {type(error).__name__}"))
            continue
        if hashlib.sha256(raw).hexdigest() != info["sha256"]:
            found.append((name, "지문이 목록과 다름"))
        elif count(name, body) != info["rows"]:
            found.append((name, f"목록은 {info['rows']}줄인데 {count(name, body)}줄임"))
        else:
            told.append(f"{name}: {info['rows']}줄, 기준일 {info['asOf']}")
    return told, found if listed else [("manifest", "파일이 하나도 적혀 있지 않음")]
