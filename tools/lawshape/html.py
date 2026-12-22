"""법령의 HTML 하나를 읽어 줄마다의 자리를 돌려준다. 받기와 쓰기는 하지 않는다.

줄은 받아 둔 글과 똑같이 나뉜다: tools.common.htmltext의 읽기를 그대로 이어받고, 줄이 끝날 때마다 그때 열려 있던 요소를 보고 자리를 적는다.
EU 출판국의 HTML은 세 가지다.
- 관보(oj-로 시작하는 class): 항목마다 테두리 없는 표 한 줄이고, 마지막 칸이 글, 그 앞 칸이 번호다. 값의 표에는 oj-table이 붙는다
- 통합본(title-article-norm, grid-list 같은 class): 항목은 grid-list 상자 두 개(번호, 글)이고, 값의 표에는 테두리가 있다
- 집행위원회 문서(Titrearticle, Point0 같은 class): 번호와 글이 한 문단이다. 표는 모두 값의 표다
"""
import re
from html.parser import HTMLParser

from tools.common.htmltext import SKIP_TAGS, _Collector
from tools.lawshape import code

VOID = {"br", "col", "img", "hr", "meta", "link", "input", "area", "base", "wbr"}
NUMBERED_ID = re.compile(r"^\d{3}[A-Z]*\.\d{3}[A-Z]*$")          # 관보에서 번호 붙은 항 하나를 감싼 상자의 id: "002.003"
NUMBER = re.compile(r"^(?:[A-Z]\.|(?:[A-Z]\.)?\d+(?:\.\d+)*\.?)(?=\s)")   # 제목의 번호: "A.", "B.3.1.", "3.6.2.1.", "4.3"
MARKS = {"oj-sub": "sub", "subscript": "sub", "oj-super": "sup", "superscript": "sup", "oj-italic": "i", "italics": "i", "oj-bold": "b", "boldface": "b"}   # 글자에 붙은 꼴
KINDS = {  # 문단에 붙은 class가 알려 주는 줄의 종류
    "oj-ti-art": "art", "title-article-norm": "art", "Titrearticle": "art", "oj-sti-art": "sub", "stitle-article-norm": "sub",
    "oj-ti-tbl": "cap", "oj-note": "note", "footnote": "note", "oj-doc-ti": "doc", "title-annex-1": "doc", "title-annex-2": "doc",
    "oj-ti-section-1": "doc", "oj-ti-section-2": "doc", "title-division-1": "doc", "title-division-2": "doc", "ChapterTitle": "doc", "SectionTitle": "doc", "Annexetitre": "doc", "Typeacteprincipal": "doc",
    "TableTitle": "cap",
}
BOLD = re.compile(r"font-weight:\s*bold")
HEADINGS = re.compile(r"^(?:oj-ti-grseq-\d|title-gr-seq-level-\d|ManualHeading\d|Heading\d)$")


class _Counter(HTMLParser):
    """표의 줄마다 칸이 몇 개인지 미리 센다. 항목의 줄에서 마지막 칸(글)과 그 앞 칸(번호)을 가리는 데 쓴다."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows, self._open = [], []

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self._open.append(len(self.rows))
            self.rows.append(0)
        elif tag in ("td", "th") and self._open:
            self.rows[self._open[-1]] += 1

    def handle_endtag(self, tag):
        if tag == "tr" and self._open:
            self._open.pop()


def _span(attrs, name):
    try:
        return max(1, min(400, int(attrs.get(name) or 1)))
    except ValueError:
        return 1


class Reader(_Collector):
    """읽고 나면 lines(줄), places(줄마다의 자리), marks({줄: [[시작, 끝, 꼴]]}), pictures([{"line", "at", "src", "width", "height", "alone"}])가 채워진다."""

    def __init__(self, base, cells):
        super().__init__(base)
        self.places, self.marks, self.pictures = [], {}, []
        self._cells = cells          # 표의 줄마다의 칸 수(줄이 열리는 차례)
        self._stack = []             # 열려 있는 요소
        self._pieces = []            # 지금 줄에 쌓인 조각: [(글, 꼴들, 그림)]
        self._row_no = -1
        self._table_no = 0
        self._group_no = 0
        self._numbers = []           # 지금까지 나온 제목의 번호 깊이(번호 없는 제목의 단계를 정할 때 쓴다)

    # ---- 요소를 열고 닫기 ----

    def handle_starttag(self, tag, attrs):
        given = dict(attrs)
        if tag == "img" and not self._skip:
            self._picture(given)
        super().handle_starttag(tag, attrs)      # 여기에서 앞 줄이 끝난다(그때의 자리는 이 요소를 열기 전의 것이다)
        if tag in VOID or tag in SKIP_TAGS:
            return
        self._stack.append(self._box(tag, given))

    def handle_endtag(self, tag):
        super().handle_endtag(tag)
        for at in range(len(self._stack) - 1, -1, -1):
            if self._stack[at]["tag"] == tag:
                del self._stack[at:]
                break

    def handle_data(self, data):
        if not self._skip:
            self._pieces.append((data, frozenset(box["mark"] for box in self._stack if box.get("mark")), None))
        super().handle_data(data)

    def _box(self, tag, given):
        names = (given.get("class") or "").split()
        box = {"tag": tag, "names": names, "role": ""}
        if tag == "table":
            box["role"] = "data" if "oj-table" in names or given.get("border") not in (None, "", "0") or self._is_office() else "list"
            if box["role"] == "data":
                self._table_no += 1
                box.update({"table": self._table_no, "row": 0, "column": 0, "taken": set()})
        elif tag == "tr":
            self._row_no += 1
            table = self._nearest_table()
            if table is not None:
                box["cells"], box["cell"] = self._cells[self._row_no] if self._row_no < len(self._cells) else 0, 0
                if table["role"] == "data":
                    table["row"] += 1
                    table["column"] = 0
        elif tag in ("td", "th"):
            self._open_cell(box, tag, given)
        elif tag == "div" and "grid-list-column-1" in names:
            box["role"] = "number"
        elif tag == "div" and "grid-list-column-2" in names:
            box["role"] = "item"
        elif tag == "div" and (NUMBERED_ID.match(given.get("id") or "") or (names == ["norm"] and not self._inside_group())):
            self._group_no += 1
            box["group"] = self._group_no
        for name in names:
            if name in MARKS:
                box["mark"] = MARKS[name]
        if tag == "a" and ("footnoteRef" in names or re.match(r"^#(?:ntr|E\d|footnote)", given.get("href") or "")):
            box["mark"] = "ref"      # 본문에 적힌 각주 번호
        if "oj-note-tag" in names:
            box["mark"] = "ref"
        return box

    def _is_office(self):
        """집행위원회 문서(번호와 글이 한 문단인 HTML)인가. 이 문서의 표는 모두 값의 표다."""
        return any(name in ("contentWrapper", "content") for box in self._stack for name in box["names"])

    def _inside_group(self):
        return any(box.get("group") for box in self._stack)

    def _nearest_table(self):
        return next((box for box in reversed(self._stack) if box["tag"] == "table"), None)

    def _open_cell(self, box, tag, given):
        table = self._nearest_table()
        row = next((one for one in reversed(self._stack) if one["tag"] == "tr"), None)
        if table is None or row is None:
            return
        row["cell"] = row.get("cell", 0) + 1
        if table["role"] == "list":
            total = row.get("cells", 0)
            if 2 <= total <= 3:      # [번호, 글] 또는 [빈 칸, 번호, 글]. 칸이 하나거나 넷이 넘는 줄(관보의 머리)은 항목이 아니다
                box["role"] = "item" if row["cell"] == total else ("number" if row["cell"] == total - 1 else "")
            return
        cols, rows = _span(given, "colspan"), _span(given, "rowspan")
        column = table["column"] + 1
        while (table["row"], column) in table["taken"]:
            column += 1
        table["column"] = column + cols - 1
        for down in range(1, rows):
            table["taken"] |= {(table["row"] + down, column + across) for across in range(cols)}
        box["role"] = "cell"
        box["cell"] = {"table": table["table"], "row": table["row"], "column": column, "cols": cols, "rows": rows,
                       "head": tag == "th" or bool(BOLD.search(given.get("style") or ""))}      # 통합본은 표의 머리 칸을 굵은 글씨로만 적는다

    # ---- 줄이 끝날 때 ----

    def _picture(self, given):
        source = given.get("src") or ""
        if source.startswith("data:image/"):
            self._pieces.append(("", frozenset(), {"src": source, "width": _number(given.get("width")), "height": _number(given.get("height"))}))

    def _flush(self):
        before = len(self.lines)
        super()._flush()
        pieces, self._pieces = self._pieces, []
        if len(self.lines) == before:
            # 글이 없는 줄에 든 그림은 다음 줄의 앞에 놓인 것으로 둔다. 번호 칸에 든 기호가 아니면 혼자 한 줄을 차지하는 수식이다
            alone = not any(box["role"] == "number" for box in self._stack)
            self._pieces = [(text, names, {**picture, "alone": picture.get("alone") or alone}) for text, names, picture in pieces if picture]
            return
        line = self.lines[-1]
        text, marks, pictures = _measure(pieces)
        at = len(self.lines) - 1
        self.places.append(self._place(line))
        if text == line:
            if marks:
                self.marks[at] = marks
            self.pictures += [{"line": at, "at": spot, **picture} for spot, picture in pictures]

    def _place(self, line):
        depth, group, cell, number = 0, 0, None, False
        kind = "p"
        for box in self._stack:
            if box["role"] == "cell":
                cell, depth, number = box["cell"], 0, False      # 표의 칸 안에서는 그 칸 안에서의 단계를 센다
            elif box["role"] == "item":
                depth, number = depth + 1, False
            elif box["role"] == "number":
                depth, number = depth + 1, True
            group = box.get("group") or group
            for name in box["names"]:
                if name in KINDS:
                    kind = KINDS[name]
                elif HEADINGS.match(name):
                    kind = "h"
                elif name == "oj-tbl-hdr" and cell:
                    cell = {**cell, "head": True}
        if number:
            kind = "m"
        if kind == "art" and line.startswith("Table "):      # 집행위원회 문서는 표의 번호("Table 1")를 조의 머리와 같은 꼴로 적는다
            kind = "cap"
        if kind == "h":
            return code.write(f"h{self._level(line)}", 0, 0, cell)
        return code.write(kind, depth, group, cell)

    def _level(self, line):
        """제목의 단계. 번호가 있으면 번호의 마디 수이고("B.3.1." → 3), 없으면 앞에 나온 번호 제목의 다음 단계다."""
        hit = NUMBER.match(line.lstrip("‘"))
        if hit:
            level = min(len([piece for piece in hit.group(0).split(".") if piece]), 9)
            self._numbers = [level]
            return level
        return min(self._numbers[-1] + 1, 9) if self._numbers else 1


def _number(text):
    try:
        return round(float(text or 0), 1)
    except ValueError:
        return 0


def _measure(pieces):
    """쌓인 조각을 줄 하나로 이으면서(빈칸은 하나로 줄인다) 꼴이 붙은 자리와 그림의 자리를 잰다: (글, [[시작, 끝, 꼴]], [(자리, 그림)])"""
    out, marks, pictures, open_marks, gap = [], [], [], {}, False

    def close(kept=frozenset()):
        for name in [name for name in open_marks if name not in kept]:
            start = open_marks.pop(name)
            if len(out) > start:
                marks.append([start, len(out), name])

    for text, names, picture in pieces:
        if picture:
            pictures.append((len(out) + (1 if gap and out else 0), picture))
            continue
        for char in text:
            if char.isspace():
                gap = True
                continue
            if gap and out:
                close(names & set(open_marks))
                out.append(" ")
            gap = False
            close(names)
            for name in names:
                open_marks.setdefault(name, len(out))
            out.append(char)
    close()
    line = "".join(out)
    refs = [(start, end) for start, end, name in marks if name == "ref"]
    marks = [mark for mark in marks if mark[2] == "ref" or not any(start <= mark[0] and mark[1] <= end for start, end in refs)]   # 각주 번호의 위 첨자는 각주 번호로만 적는다
    return line, sorted(marks), [(min(spot, len(line)), picture) for spot, picture in pictures]


def read(html, base=""):
    """HTML 글 하나를 읽은 것(Reader). 줄은 tools.common.htmltext.parse가 돌려주는 줄과 같다."""
    counter = _Counter()
    counter.feed(html)
    counter.close()
    reader = Reader(base, counter.rows)
    reader.feed(html)
    reader.close()
    return reader


def join(readers):
    """파일이 여럿인 문서(본문과 부속서)를 읽은 것들을 하나로 잇는다. 줄 번호와 표, 묶음의 번호가 겹치지 않게 뒤로 민다."""
    if len(readers) == 1:
        return readers[0]
    whole = Reader("", [])
    for one in readers:
        ahead, tables, groups = len(whole.lines), whole._table_no, whole._group_no
        for place in one.places:
            spot = code.read(place)
            cell = {**spot["cell"], "table": spot["cell"]["table"] + tables} if spot["cell"] else None
            whole.places.append(code.write(spot["kind"], spot["depth"], spot["group"] + groups if spot["group"] else 0, cell))
        whole.lines += one.lines
        whole.marks.update({at + ahead: rows for at, rows in one.marks.items()})
        whole.pictures += [{**picture, "line": picture["line"] + ahead} for picture in one.pictures]
        whole._table_no, whole._group_no = tables + one._table_no, groups + one._group_no
    return whole


__all__ = ["read", "join", "Reader"]
