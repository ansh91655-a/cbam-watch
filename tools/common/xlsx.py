"""엑셀 파일(xlsx)의 시트를 표준 라이브러리만으로 읽는다. 적힌 값과 저장된 계산 결과만 읽고, 서식과 수식은 보지 않는다.

    book = Workbook(path)
    book.names                                   # 시트 이름들(숨긴 시트도 들어 있다)
    for number, cells in book.rows("시트", 8, 580):
        cells["C"]                               # 칸의 값: 글(str), 수(float), 참·거짓(bool). 빈 칸은 없다
"""
import posixpath
import re
import zipfile
from xml.etree import ElementTree

MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RELATION = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
_CELL = re.compile(r"([A-Z]+)(\d+)$")


def _said(node):
    """글 한 덩이(<si>나 <is>). 여러 서식으로 나뉜 글은 이어 붙이고, 읽는 소리(<rPh>)는 뺀다."""
    parts = []
    for child in node:
        if child.tag == MAIN + "t":
            parts.append(child.text or "")
        elif child.tag == MAIN + "r":
            parts.extend(one.text or "" for one in child.iter(MAIN + "t"))
    return "".join(parts)


class Workbook:
    def __init__(self, path):
        self._zip = zipfile.ZipFile(path)
        links = {one.get("Id"): one.get("Target") for one in ElementTree.fromstring(self._zip.read("xl/_rels/workbook.xml.rels"))}
        sheets = ElementTree.fromstring(self._zip.read("xl/workbook.xml")).iter(MAIN + "sheet")
        self._parts = {}
        for one in sheets:
            target = links.get(one.get(RELATION)) or ""
            self._parts[one.get("name")] = target.lstrip("/") if target.startswith("/") else posixpath.normpath("xl/" + target)
        self.names = list(self._parts)
        self._strings = None

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self._zip.close()

    def _shared(self):
        if self._strings is None:
            has = "xl/sharedStrings.xml" in self._zip.namelist()
            root = ElementTree.fromstring(self._zip.read("xl/sharedStrings.xml")) if has else ()
            self._strings = [_said(one) for one in root]
        return self._strings

    def _value(self, cell):
        kind = cell.get("t") or "n"
        if kind == "inlineStr":
            inner = cell.find(MAIN + "is")
            return _said(inner) if inner is not None else None
        node = cell.find(MAIN + "v")
        if node is None or node.text is None:
            return None
        if kind == "s":
            return self._shared()[int(node.text)]
        if kind == "b":
            return node.text == "1"
        if kind == "n":
            return float(node.text)
        return node.text   # 수식의 글 결과(str)와 오류 표시(e)

    def rows(self, name, first=1, last=None):
        """시트의 줄마다 (줄 번호, {칸의 글자: 값}). 빈 줄은 건너뛴다. 없는 시트를 부르면 KeyError."""
        with self._zip.open(self._parts[name]) as source:
            for _, node in ElementTree.iterparse(source):
                if node.tag != MAIN + "row":
                    continue
                number = int(node.get("r") or 0)
                if last is not None and number > last:
                    return
                if number >= first:
                    cells = {}
                    for cell in node.iter(MAIN + "c"):
                        place = _CELL.match(cell.get("r") or "")
                        value = self._value(cell) if place else None
                        if value is not None and value != "":
                            cells[place.group(1)] = value
                    if cells:
                        yield number, cells
                node.clear()
