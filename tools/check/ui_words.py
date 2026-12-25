"""화면 말투를 본다: 단추, 안내 글, 제목이 한 목소리로 읽히게 쓰지 않기로 한 말을 찾는다.

- 쓰지 않는 말과 대신 쓰는 말은 sources/ui-words.json에 적는다. 말투의 원칙은 README의 '화면 말투'에 있다.
- 보는 곳: 화면 코드(site/js)의 따옴표 안의 글, site/index.html과 site/404.html, 자료의 소개 글과 제목(TEXTS).
- 보지 않는 곳: 코드의 주석, 화면 찾기에 쓰는 말(nav/map.js의 words. 예전 이름으로도 찾을 수 있게 둔 것이다), 법령의 번역과 소식.

쓰는 법: python -m tools.check.ui_words
"""
import pathlib
import re
import sys

from tools.common.jsonio import read_json

SOURCE = "sources/ui-words.json"
HANGUL = re.compile(r"[가-힣]")
COMMENT = re.compile(r"/\*.*?\*/|(?:(?<=\s)|^)//[^\n]*", re.S | re.M)
STRING = re.compile(r'"(?:[^"\\\n]|\\.)*"|`(?:[^`\\]|\\.)*`')
ALIASES = re.compile(r"\bwords: \[[^\]]*\]")
MARKUP = re.compile(r"<!--.*?-->|<(style|script)\b.*?</\1>", re.S)

# 자료에서 화면의 말로 쓰이는 글: 파일마다 글이 있는 자리. '*'는 목록의 모든 것이다.
TEXTS = {
    "data/regulations.json": ["groups.*.name", "groups.*.about"],
    "data/topics.json": ["topics.*.name", "topics.*.about"],
    "data/duties.json": ["note", "roles.*.name", "roles.*.about"],
    "data/prepare.json": ["lead", "note", "roles.*.about", "roles.*.groups.*.name", "roles.*.groups.*.items.*.title"],
    "data/roadmap.json": ["lead", "note", "roles.*.prices", "periods.*.title", "periods.*.text"],
    "data/procedures.json": ["lead"],
    "data/calc.json": ["formula.text", "notes.*.text", "glossary.*.text"],
    "data/ukcalc.json": ["formula.text", "notes.*.text"],
    "data/countries.json": ["notes.*.text"],
    "data/factor.json": ["about"],
    "data/qa.json": ["roles.*.name", "roles.*.about", "items.*.short", "items.*.later.text"],
    "sources/item-sheet.json": ["basis.*.about"],
    "sources/guides.json": ["documents.*.name", "documents.*.remark"],
    "data/handbook.json": ["lead", "chapters.*.title", "chapters.*.lead", "chapters.*.sections.*.title"],
    "data/report/guide.json": ["lead.text", "numbers.*.label", "routes.title", "routes.text", "routes.sides.*.title", "routes.sides.*.steps.*.title", "routes.sides.*.steps.*.text",
                               "order.text", "order.figure.steps.*.title", "order.figure.steps.*.text", "colours.*.name", "colours.*.text", "before.*.title", "before.*.text", "faq.*.q", "faq.*.a.*.text"],
    "data/report/sheets.json": ["sheets.*.title", "sheets.*.lead.text", "sheets.*.blocks.*.title", "sheets.*.blocks.*.text", "sheets.*.blocks.*.rows.*.ko", "sheets.*.blocks.*.rows.*.text",
                                "sheets.*.prepare.*", "sheets.*.notes.*.title", "sheets.*.notes.*.text", "result.title", "result.lead.text", "result.sheets.*.title", "result.sheets.*.text", "result.notes.*.text"],
    "data/report/checklist.json": ["lead", "groups.*.title", "groups.*.items.*.title", "groups.*.items.*.text"],
}


def _blank(match):
    return "\n" * match.group(0).count("\n")


def script_texts(code):
    """코드에서 따옴표 안의 국문 글: [(줄 번호, 글)]"""
    code = ALIASES.sub(_blank, COMMENT.sub(_blank, code))
    found = [(code.count("\n", 0, hit.start()) + 1, hit.group(0)[1:-1]) for hit in STRING.finditer(code) if HANGUL.search(hit.group(0))]
    left = STRING.sub(_blank, code).split("\n")   # 겹쳐 적은 글틀(`… ${a ? ` …` : ""}`)은 위의 식으로 다 읽지 못하므로, 남은 줄에 국문이 있으면 그것도 본다
    return sorted(found + [(at, line.strip()) for at, line in enumerate(left, 1) if HANGUL.search(line)])


def page_texts(page):
    """HTML에서 국문이 든 줄: [(줄 번호, 글)]"""
    lines = MARKUP.sub(_blank, page).split("\n")
    return [(at, line.strip()) for at, line in enumerate(lines, 1) if HANGUL.search(line)]


def _reach(node, path):
    """자리(path)에 있는 글들: [(글이 있는 곳, 글)]"""
    if not path:
        return [("", node)] if isinstance(node, str) else []
    head, rest = path[0], path[1:]
    pairs = enumerate(node) if head == "*" and isinstance(node, list) else [(head, node[head])] if isinstance(node, dict) and head in node else []
    return [(f"{key}.{where}".rstrip("."), text) for key, value in pairs for where, text in _reach(value, rest)]


def find(text, words):
    """글에 든 쓰지 않는 말: [(그 말, 대신 쓰는 말)]"""
    return [(hit.group(0).strip(), word["use"]) for word in words for hit in [re.search(word["avoid"], text)] if hit]


def problems(root=".", words=None):
    """[(파일과 자리, 쓰지 않는 말, 대신 쓰는 말, 글)]"""
    root = pathlib.Path(root)
    words = words if words is not None else read_json(root / SOURCE, {}).get("words", [])
    rows = []
    for path in sorted((root / "site" / "js").rglob("*.js")):
        rows += [(f"{path.relative_to(root)}:{line}", text) for line, text in script_texts(path.read_text(encoding="utf-8"))]
    for name in ("site/index.html", "site/404.html"):
        if (root / name).is_file():
            rows += [(f"{name}:{line}", text) for line, text in page_texts((root / name).read_text(encoding="utf-8"))]
    for name, places in TEXTS.items():
        body = read_json(root / name, None)
        rows += [(f"{name} {where}", text) for place in places for where, text in _reach(body, place.split("."))]
    return [(where, avoid, use, text) for where, text in rows for avoid, use in find(text, words)]


if __name__ == "__main__":
    found = problems()
    for where, avoid, use, text in found:
        print(f"{where}: '{avoid}' 대신 '{use}' ({text[:80]})")
    print(f"쓰지 않는 말 {len(found)}곳")
    sys.exit(1 if found else 0)
