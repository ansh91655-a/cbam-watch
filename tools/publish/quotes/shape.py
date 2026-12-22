"""quote의 꼴. 화면(site/js/news/quote.js)이 그릴 수 있는지 본다."""
KINDS = {"p", "h", "li"}
KEYS = {"title", "facts", "parts", "table", "note"}
MAX_ROWS, MAX_COLUMNS, MAX_CELL = 14, 5, 140


def _value(value):
    """글이거나 [국문, 원문]인가."""
    if isinstance(value, list):
        return len(value) == 2 and all(isinstance(piece, str) and piece.strip() for piece in value)
    return isinstance(value, str) and bool(value.strip())


def problems(quote):
    """꼴에 맞지 않는 곳들. 비어 있으면 그릴 수 있다."""
    if not isinstance(quote, dict):
        return ["quote가 객체가 아님"]
    found = [f"모르는 값 {key}" for key in quote if key not in KEYS]
    found += [f"{key}이(가) 글이 아님" for key in ("title", "note") if key in quote and not isinstance(quote[key], str)]
    found += ["facts는 [이름, 값]의 줄" for row in quote.get("facts", []) if not (isinstance(row, list) and len(row) == 2 and all(_value(cell) for cell in row))]
    found += ["parts는 kind(p, h, li)와 text의 줄" for part in quote.get("parts", []) if not (isinstance(part, dict) and part.get("kind") in KINDS and _value(part.get("text")))]
    table = quote.get("table")
    if table is not None:
        head, rows = (table.get("head"), table.get("rows")) if isinstance(table, dict) else (None, None)
        if not isinstance(head, list) or not isinstance(rows, list) or not rows or not 2 <= len(head) <= MAX_COLUMNS or len(rows) > MAX_ROWS:
            return found + [f"table은 머리글 2~{MAX_COLUMNS}칸과 {MAX_ROWS}줄까지의 표"]
        for row in [head, *rows]:
            if len(row) != len(head):
                found.append("표의 줄마다 칸 수가 같아야 함")
            found += [f"표의 칸이 비었거나 긺: {str(cell)[:40]}" for cell in row
                      if cell != "" and not (_value(cell) and max(map(len, cell if isinstance(cell, list) else [cell])) <= MAX_CELL)]
    return found
