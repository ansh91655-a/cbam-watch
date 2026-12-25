"""고친 곳을 표시해 둔 이사회 문서(PDF)에서 지운 글자를 빼고 읽는다.

기관 간 협상에서 합의한 글은 집행위원회 제안을 바탕으로, 지운 말에는 가운데 줄을 긋고 넣은 말은 굵은 기울임으로 적어 공개된다.
PDF에서 글만 뽑으면 지운 말과 넣은 말이 이어 붙어('resultingmay result') 뜻이 달라지고, 뺀 품목이 목록에 든 것처럼 읽힌다.
가운데 줄은 글자와 따로 그려진 가는 네모이므로, 글자의 높이 가운데를 지나는 네모가 있으면 지운 글자로 본다(밑줄과 표의 선은 글자의 아래에 있다).

표는 칸을 나누는 선을 보고 칸마다 읽는다. 한 줄에 '품목 이름'과 '온실가스'가 나란히 있어, 줄째 뽑으면 이름의 가운데에 온실가스가 끼어들기 때문이다.
"""
import io
import re

from tools.common.htmltext import squeeze

THIN = 1.2            # 줄로 보는 네모의 높이(포인트)
SHORT = 2             # 이보다 좁은 네모는 줄이 아니다
MIDDLE = (0.35, 0.80)  # 글자의 위에서 잰 비율. 이 사이를 지나는 줄이 지운 표시다
GAP = 1.5             # 낱말을 가르는 글자 사이의 빈칸
# 표의 칸 안에서 새 줄로 남기는 것: 'Except:'와 '코드 – 이름' 꼴. 나머지 줄바꿈은 칸이 좁아 생긴 것이라 이어 붙인다.
OWN_LINE = re.compile(r"^(Except\b|(ex\s*-?\s*)?\d{4}( \d{2}){0,2}(, \d{4}( \d{2}){0,2})*\s?[–-]\s)")
SPLIT_WORD = re.compile(r"[A-Za-z]-$")               # 줄 끝에서 붙임표로 나뉜 낱말
JOINED = re.compile(r"^(?!(?:or|and)\b)[a-z]")


def crosses(char, bar):
    """줄이 글자의 가운데를 지나는가."""
    height, middle = char["bottom"] - char["top"], (char["x0"] + char["x1"]) / 2
    if height <= 0 or not bar["x0"] - 0.5 <= middle <= bar["x1"] + 0.5:
        return False
    return MIDDLE[0] < ((bar["top"] + bar["bottom"]) / 2 - char["top"]) / height < MIDDLE[1]


def without_struck(page):
    """지운 글자와 그 위에 그은 줄을 뺀 쪽과, 뺀 글자의 수."""
    bars = [rect for rect in page.rects if rect["height"] < THIN and rect["width"] > SHORT]
    lines, struck = set(), 0
    for char in page.chars:
        over = [bar for bar in bars if crosses(char, bar)]
        struck += bool(over)
        lines.update((bar["x0"], bar["top"]) for bar in over)

    def keep(item):
        kind = item.get("object_type")
        if kind == "char":
            return not any(crosses(item, bar) for bar in bars)
        return not (kind == "rect" and (item["x0"], item["top"]) in lines)
    return page.filter(keep), struck


def cell_lines(text):
    """표의 칸 하나를 줄 목록으로. 칸이 좁아 생긴 줄바꿈은 잇는다."""
    found = []
    for raw in (text or "").splitlines():
        line = squeeze(raw)
        if not line:
            continue
        if found and not OWN_LINE.match(line):
            found[-1] += ("" if SPLIT_WORD.search(found[-1]) and JOINED.match(line) else " ") + line
        else:
            found.append(line)
    return [line.lstrip(", ") for line in found]


def rows_of(table):
    """표의 줄들: [[칸의 줄 목록, …], …]. 모두 지워져 빈 줄은 뺀다."""
    rows = [[cell_lines(cell) for cell in row] for row in table.extract(x_tolerance=GAP)]
    return [row for row in rows if any(row)]


def continues(row, before):
    """쪽을 넘어간 칸인가: 앞쪽 표의 마지막 줄에 이어지는 글이 첫 칸에만 있고 다음 칸(온실가스)은 비어 있다."""
    return bool(before) and len(row) > 1 and bool(row[0]) and not any(row[1:])


def outside(page, tables):
    """표 밖의 글을 위에서부터: [(높이, 줄), …]"""
    boxes = [table.bbox for table in tables]

    def free(item):
        middle = (item["top"] + item["bottom"]) / 2
        return not any(box[1] <= middle <= box[3] and box[0] <= (item["x0"] + item["x1"]) / 2 <= box[2] for box in boxes)
    rest = page.filter(lambda item: item.get("object_type") != "char" or free(item))
    return [(line["top"], squeeze(line["text"])) for line in rest.extract_text_lines(x_tolerance=GAP, return_chars=False) if squeeze(line["text"])]


def read_pdf(body):
    """(쪽마다의 줄 목록들, 뺀 글자의 수). 줄에는 지운 글자가 없다. 표는 줄마다 첫 칸의 줄들, 다음 칸의 줄들 차례로 적는다."""
    import pdfplumber  # 워크플로에서 따로 설치한다
    pages, dropped, last = [], 0, None   # last: 앞쪽 표의 마지막 줄(칸들). 다음 쪽으로 넘어간 이름을 여기에 잇는다
    with pdfplumber.open(io.BytesIO(body)) as pdf:
        for page in pdf.pages:
            clean, struck = without_struck(page)
            dropped += struck
            tables = [table for table in clean.find_tables() if len(table.rows[0].cells) > 1]
            blocks = [(top, [[line]]) for top, line in outside(clean, tables)]
            for table in tables:
                rows = rows_of(table)
                if rows and continues(rows[0], last):
                    last[0][-1:] = cell_lines("\n".join([last[0][-1], *rows.pop(0)[0]]))
                blocks += [(table.bbox[1] + index / 1000, row) for index, row in enumerate(rows)]
                last = rows[-1] if rows else last
            pages.append([cell for _, cell in sorted(blocks, key=lambda block: block[0])])
            page.close()
    return [[line for row in rows for cell in row for line in cell] for rows in pages], dropped
