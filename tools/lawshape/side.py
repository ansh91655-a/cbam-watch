"""받아 둔 글의 줄과 짜임을 맞추고, 옆의 파일을 쓰고 읽는다.

옆의 파일: collected/archive/shapes/<갈래>/<문서>.json. 짝이 되는 글은 collected/archive/pages/<갈래>/<문서>.txt다.
- places: 글의 줄(머리 뒤의 첫 줄부터, 빈 줄까지 차례대로)마다의 자리(tools.lawshape.code)
- marks: {줄: [[시작, 끝, 꼴]]}. 꼴은 sub(아래 첨자), sup(위 첨자), i(기울임), b(굵게), ref(본문에 적힌 각주 번호)
- pictures: [[줄, 글자 자리, 파일, 너비, 높이, 혼자 한 줄인지(0이나 1)]]. 수식과 기호의 그림이고, 파일은 옆의 파일과 이름이 같은 폴더에 있다
- digest: 짝이 되는 글의 지문. 글을 새로 받아 줄이 바뀌면 지문이 달라지므로, 옛 짜임을 새 글에 잘못 붙이지 않는다
"""
import base64
import hashlib
import json
import pathlib
import re

PAGES = pathlib.Path("collected/archive/pages")
SHAPES = pathlib.Path("collected/archive/shapes")
CUT = re.compile(r"^\[이 부속서의 나머지 (\d+)줄은 싣지 않음\]$")      # 받아 둘 때 뺀 줄의 수(tools/archive/acts.py의 trim)
FILE_NAME = re.compile(r"^IMMC\.\S+\.docx$")                          # 집행위원회 문서에서 뺀 파일 이름 줄(tools/archive/pending.py의 tidy)
KINDS = {"image/jpg": "jpg", "image/jpeg": "jpg", "image/png": "png", "image/gif": "gif"}
LONGEST_HEAD = 400   # 법령 앞의 설명 각서로 보고 건너뛰는 줄의 한도


def path_of(text_path):
    """글의 경로에 짝이 되는 옆의 파일. 받아 둔 글의 폴더 밖이면 None."""
    text = pathlib.Path(text_path)
    try:
        return (SHAPES / text.relative_to(PAGES)).with_suffix(".json")
    except ValueError:
        return None


def body(text):
    """(글의 줄 가운데 머리 뒤의 첫 줄이 몇 번째인지, 그 뒤의 줄들). 머리는 [주소] 같은 줄과 그 뒤의 빈 줄이다."""
    lines = text.splitlines()
    start = 0
    while start < len(lines) and (not lines[start].strip() or re.match(r"^\[[^\]]+\] ", lines[start])):
        start += 1
    return start, lines[start:]


def digest(lines):
    return hashlib.sha1("\n".join(lines).encode("utf-8")).hexdigest()


def _shift(stored, line):
    """받아 둔 줄이 읽은 줄과 같으면 0, 번호 뒤에 빈칸 하나를 넣은 것이면 그 자리(1부터), 다르면 None."""
    if stored == line:
        return 0
    at = next((spot for spot, (left, right) in enumerate(zip(stored, line)) if left != right), len(line))
    return at if at and stored[at:at + 1] == " " and stored[:at] + stored[at + 1:] == line else None


def match(stored, reader):
    """받아 둔 줄마다 읽은 줄의 번호와 자리의 밀림: ([(번호, 밀림) 또는 None], 사유). 맞지 않으면 빈 목록과 사유."""
    found, at, begun = [], 0, False
    for line in stored:
        if not line.strip():
            found.append(None)
            continue
        cut = CUT.match(line)
        if cut:
            at += int(cut.group(1))
            found.append(None)
            continue
        limit = at + (1 if begun else LONGEST_HEAD)
        while at < min(limit, len(reader.lines)) and _shift(line, reader.lines[at]) is None:
            at += 1
            if begun and FILE_NAME.match(reader.lines[at - 1]):
                limit += 1
        if at >= len(reader.lines) or _shift(line, reader.lines[at]) is None:
            return [], f"줄이 맞지 않음: 받아 둔 글의 '{line[:50]}'"
        found.append((at, _shift(line, reader.lines[at])))
        begun = True
        at += 1
    return found, ""


def _moved(spot, shift):
    return spot + 1 if shift and spot >= shift else spot


def assemble(stored, reader, source=""):
    """옆의 파일에 쓸 자료와 그림: ({...}, {파일 이름: 내용}, 사유). 줄이 맞지 않으면 (None, {}, 사유)."""
    pairs, why = match(stored, reader)
    if why:
        return None, {}, why
    where = {pair[0]: (index, pair[1]) for index, pair in enumerate(pairs) if pair}
    marks = {str(where[at][0]): [[_moved(start, where[at][1]), _moved(end - 1, where[at][1]) + 1, name] for start, end, name in rows]
             for at, rows in sorted(reader.marks.items()) if at in where}
    pictures, files, known = [], {}, {}
    for picture in reader.pictures:
        if picture["line"] not in where:
            continue
        index, shift = where[picture["line"]]
        kind, content = picture["src"].split(",", 1)
        extension = KINDS.get(kind.split(":", 1)[1].split(";", 1)[0].lower())
        if not extension:
            continue
        raw = base64.b64decode(content)
        key = hashlib.sha1(raw).hexdigest()
        if key not in known:                      # 같은 그림은 한 번만 둔다
            known[key] = f"{len(known) + 1:03d}.{extension}"
            files[known[key]] = raw
        pictures.append([index, _moved(picture["at"], shift), known[key], picture["width"], picture["height"], int(bool(picture.get("alone")))])
    return {"source": source, "digest": digest(stored), "places": [reader.places[pair[0]] if pair else "" for pair in pairs], "marks": marks, "pictures": pictures}, files, ""


def save(text_path, data, files):
    """옆의 파일과 그림을 쓴다. 앞서 둔 그림 가운데 이번에 없는 것은 지운다."""
    path = path_of(text_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    folder = path.with_suffix("")
    if folder.is_dir():
        for old in folder.iterdir():
            if old.name not in files:
                old.unlink()
    if files:
        folder.mkdir(exist_ok=True)
        for name, raw in files.items():
            (folder / name).write_bytes(raw)
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace(',"marks"', ',\n"marks"').replace(',"pictures"', ',\n"pictures"').replace(',"places"', ',\n"places"') + "\n", encoding="utf-8")
    return path


def load(text_path, text=None):
    """짜임을 읽는다: {"start", "places", "marks", "pictures", "folder"}. 옆의 파일이 없거나 글과 맞지 않으면 None.

    start는 places의 첫 자리가 글의 몇 번째 줄인지다."""
    path = path_of(text_path)
    if path is None or not path.is_file():
        return None
    text = pathlib.Path(text_path).read_text(encoding="utf-8") if text is None else text
    data = json.loads(path.read_text(encoding="utf-8"))
    start, lines = body(text)
    if data.get("digest") != digest(lines) or len(data.get("places", [])) != len(lines):
        return None
    return {"start": start, "places": data["places"], "marks": {int(at): rows for at, rows in data.get("marks", {}).items()}, "pictures": data.get("pictures", []), "folder": path.with_suffix("")}
