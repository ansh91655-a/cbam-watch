"""안내의 글에 적은 근거가 원문에 있는지 본다.

- template: 양식의 글(받아 둔 본문, 칸 하나가 한 줄)에 있는 대목
- manual: 사용 설명서의 본문에 있는 대목(PDF의 붙은 글자 ﬁ 등은 풀어서 견준다)
- laws: 규정 원문의 조각에 있는 대목. 법령은 바뀔 수 있으므로 어긋나면 막지 않고 알린다(해설서와 같은 기준)
표의 줄(rows)에 적은 영문 칸 이름(en)은 양식의 한 줄과 통째로 같아야 한다.
"""
import pathlib
import re
import unicodedata

from tools.common.jsonio import read_json
from tools.common.xlsx import Workbook
from tools.publish import handbook

SOURCES = ("template", "manual", "laws")
EXAMPLE_SHEET = "B_EmInst"   # 양식에 미리 적힌 예시가 있는 시트


def squeeze(text):
    return " ".join(unicodedata.normalize("NFKC", str(text)).split())


def _label(text):
    return re.sub(r"\s*:$", "", squeeze(text))


def walk(node, visit, where=""):
    """자료 안의 모든 묶음(dict)을 자리의 이름과 함께 방문한다."""
    if isinstance(node, dict):
        here = f"{where}.{node['id']}" if node.get("id") else where
        visit(here, node)
        for key, value in node.items():
            walk(value, visit, f"{here}.{key}" if isinstance(value, (dict, list)) else here)
    elif isinstance(node, list):
        for at, value in enumerate(node, 1):
            walk(value, visit, f"{where}[{at}]")


class Texts:
    """못박은 판의 본문."""

    def __init__(self, files):
        self.lines = [squeeze(line) for line in pathlib.Path(files["template"]["text"]).read_text(encoding="utf-8").splitlines()]
        self.template = "\n".join(self.lines)
        self.labels = {_label(line) for line in self.lines}
        self.manual = squeeze(pathlib.Path(files["manual"]["text"]).read_text(encoding="utf-8"))


def _quoted(book, texts):
    found = []

    def visit(where, node):
        found.extend((where, f"양식에 없는 대목 '{squeeze(one)[:60]}'") for one in node.get("template") or [] if squeeze(one) not in texts.template)
        found.extend((where, f"사용 설명서에 없는 대목 '{squeeze(one)[:60]}'") for one in node.get("manual") or [] if squeeze(one) not in texts.manual)
        if node.get("cell"):
            found.extend((where, f"양식에 없는 칸 이름 '{one}'") for one in node.get("en") or [] if _label(one) not in texts.labels)

    for name in ("guide", "sheets", "checklist"):
        walk({key: value for key, value in book[name].items() if key != "documents"}, visit, name)
    return found


def _examples(book, path):
    """양식에 미리 적힌 예시의 수가 원본 파일의 칸과 같은지."""
    rows = [row for sheet in book["sheets"]["sheets"] for row in (sheet.get("examples") or {}).get("rows", [])]
    if not rows:
        return []
    numbers = [row["cells"]["row"] for row in rows]
    with Workbook(path) as workbook:
        cells = dict(workbook.rows(EXAMPLE_SHEET, min(numbers), max(numbers)))
    found = []
    for row in rows:
        have = cells.get(row["cells"]["row"], {})
        for column, value in row["cells"].items():
            if column != "row" and abs(float(have.get(column, "nan")) - value) > 0.005 + abs(value) * 1e-9:
                found.append((f"예시 {row['name']}", f"양식의 {column}{row['cells']['row']} 칸이 {have.get(column)}인데 {value}로 적음"))
            elif column != "row" and column not in have:
                found.append((f"예시 {row['name']}", f"양식의 {column}{row['cells']['row']} 칸이 비어 있음"))
    return found


def _laws(book, laws_dir, texts=None):
    index = read_json(pathlib.Path(laws_dir) / "index.json", None) if laws_dir else None
    if not index and texts is None:
        return []
    known, cache, found = (handbook.known_laws(index), {}, []) if index else (handbook.known_texts(texts), dict(texts), [])

    def visit(where, node):
        if isinstance(node.get("laws"), list):
            found.extend(handbook.basis_evidence(where, node["laws"], known, laws_dir, cache))

    for name in ("guide", "sheets", "checklist"):
        walk(book[name], visit, name)
    return found


def problems(book, files, laws_dir=None, law_texts=None):
    """(막을 문제들, 알리기만 할 것들). law_texts는 사이트의 규정 원문(laws_dir) 대신 대조할 글이다(handbook.corpus_texts가 만든다)."""
    texts = Texts(files)
    return _quoted(book, texts) + _examples(book, files["template"]["file"]), _laws(book, laws_dir, law_texts)
