"""해설서의 근거 문장: 절마다 근거로 댄 영문 대목(data/handbook.json의 basis.contains)이 규정 원문의 어느 문단에 있는지 찾아, 그 문단의 영문과 국문을 함께 싣는다.

화면은 절의 '근거 문장 보기'를 누를 때 그 장의 파일 하나만 읽는다(site/js/views/handbook/passages.js).
만드는 것: data/passages/<장>.json  { 절: [{ act, part, at, label, en, ko, marks }] }
  at     조각 안에서 몇 번째 문단인지(1부터). 화면의 주소는 #law-<문서>.<조각>.<at>이다(site/js/laws/cite.js의 address와 같다).
  marks  영문에서 근거로 댄 대목의 자리 [[처음, 끝], …]
  ko     국문 번역이 없는 문단이면 적지 않는다.
표의 칸(td, th)에 있는 대목과, 여러 문단에 걸친 대목은 싣지 않는다: 칸 하나나 잘린 문단만 보여서는 읽을 수 없다. 그 근거는 지금처럼 조문 링크로 간다.
근거가 원문에 있는지는 handbook.problems가 이미 보았으므로, 여기에서는 찾지 못한 것을 건너뛰기만 한다.
"""
import pathlib

from tools.common.jsonio import read_json, write_json
from tools.publish import crossrefs

FOLDER = "passages"


def _squeezed(text):
    """빈칸을 모두 뺀 글과, 그 글자마다 원래 글에서의 자리."""
    kept = [(char, at) for at, char in enumerate(str(text)) if not char.isspace()]
    return "".join(char for char, _ in kept), [at for _, at in kept]


def spot(phrase, blocks, shapes):
    """대목이 든 첫 문단: (문단의 차례, 처음, 끝). 표의 칸이거나 한 문단 안에 없으면 None. 빈칸의 차이는 보지 않는다."""
    wanted = _squeezed(phrase)[0]
    if not wanted:
        return None
    for index, block in enumerate(blocks):
        if not block or (index < len(shapes) and str(shapes[index]).startswith(("td", "th"))):
            continue
        squeezed, places = _squeezed(block[0])
        start = squeezed.find(wanted)
        if start >= 0:
            return index, places[start], places[start + len(wanted) - 1] + 1
    return None


def merged(marks):
    """겹치거나 맞닿은 자리를 합친 것(차례대로)."""
    found = []
    for start, end in sorted(marks):
        if found and start <= found[-1][1] + 1:
            found[-1][1] = max(found[-1][1], end)
        else:
            found.append([start, end])
    return found


def rows_of(section, laws, known):
    """절 하나의 근거 문장들. 같은 문단에 댄 대목은 한 줄에 모으고, 근거를 적은 차례(법령, 조각)와 문단의 차례대로 놓는다."""
    rows = []
    for one in section.get("basis", []):
        part = (laws(one["act"]) or {}).get(one.get("part", "")) if one.get("act") else None
        if not part:
            continue
        spots = {}
        for phrase in [one["contains"]] if isinstance(one.get("contains"), str) else one.get("contains") or []:
            hit = spot(phrase, part.get("blocks", []), part.get("shapes") or [])
            if hit:
                spots.setdefault(hit[0], []).append(hit[1:])
        for index in sorted(spots):
            english, *korean = part["blocks"][index]
            row = {"act": one["act"], "part": one["part"], "at": index + 1, "label": crossrefs.label(known, one["act"], one["part"]), "en": english, "marks": merged(spots[index])}
            if korean and korean[0] and korean[0] != english:
                row["ko"] = korean[0]
            rows.append(row)
    return rows


def write(data_out, guide, known):
    """장마다의 파일을 쓰고 절마다의 근거 문장 수를 돌려준다: {"장.절": 수}. 규정 원문의 자료(laws/)가 먼저 만들어져 있어야 한다."""
    data_out, held = pathlib.Path(data_out), {}

    def laws(act):
        if act not in held:
            body = read_json(data_out / "laws" / f"{act}.json", None) if act in known["acts"] else None
            held[act] = {part["id"]: part for part in body.get("parts", [])} if body else None
        return held[act]

    counts = {}
    for chapter in guide.get("chapters", []):
        made = {section["id"]: rows_of(section, laws, known) for section in chapter.get("sections", [])}
        made = {key: rows for key, rows in made.items() if rows}
        if made:
            write_json(data_out / FOLDER / f"{chapter['id']}.json", made)
        counts.update({f"{chapter['id']}.{key}": len(rows) for key, rows in made.items()})
    return counts
