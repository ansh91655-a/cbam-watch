"""배출량 보고서 안내의 꼴: 있어야 할 값, 글의 길이와 국문 표기, 시트의 이름, 그림, 점검표의 부문."""
import re

from tools.publish import figures, handbook
from tools.publish.figures.check import art_names

SHEETS = "abcdefghijk"
NEEDS = ("must", "when", "optional", "auto")
TONES = ("must", "optional", "auto", "none", "error")
SECTORS = ("steel", "aluminium", "cement", "fertilisers", "hydrogen", "electricity")
RESULT = "result"
PLACES = (*SHEETS, RESULT)   # 글이 가리킬 수 있는 화면
ID = re.compile(r"^[a-z][a-z0-9-]{1,39}$")
LIMITS = {"title": 40, "lead": 260, "note": 320, "row": 130, "unit": 90, "name": 40, "question": 80, "prepare": 90}


class Sheet:
    """글을 보며 문제를 모은다."""

    def __init__(self, terms):
        self.terms, self.found = terms, []

    def tell(self, where, what):
        self.found.append((where, what))

    def text(self, where, value, limit, sentence):
        self.found += handbook.wording(where, value, LIMITS[limit], self.terms, sentence)

    def phrase(self, where, value, limit):
        self.text(where, value, limit, False)
        if str(value or "").rstrip().endswith((".", "다", "요")):
            self.tell(where, f"명사로 끝나는 구로 적음: {value}")

    def note(self, where, value, limit="note", sentence=True):
        """근거를 댄 글 하나: {title?, text, template/manual/laws}. 점검표의 글은 자료의 이름만 적기도 한다(sentence=False)."""
        if not isinstance(value, dict):
            return self.tell(where, "글의 꼴이 다름")
        if value.get("title"):
            self.phrase(f"{where} 제목", value["title"], "title")
        self.text(where, value.get("text"), limit, sentence)
        if not any(value.get(name) for name in ("template", "manual", "laws")):
            self.tell(where, "근거(template, manual, laws)가 없음")
        self.found += handbook.basis_shape(where, value["laws"]) if value.get("laws") else []

    def figure(self, where, value):
        if value is None:
            return
        self.found += [(where, what) for what in figures.problems(value)]
        for text in figures.texts(value):
            self.found += [(where, what) for _, what in handbook.wording("그림", text, 10 ** 6, self.terms, False)]

    def icon(self, where, name):
        if art_names() and name not in art_names():
            self.tell(where, f"삽화가 없음: {name!r}")


def _guide(see, guide):
    for name in ("template", "manual"):
        document = (guide.get("documents") or {}).get(name) or {}
        if not all(document.get(key) for key in ("id", "sha", "name", "version", "date", "about")):
            see.tell(f"documents.{name}", "id, sha, name, version, date, about가 있어야 함")
    see.note("개요", guide.get("lead"), "lead")
    for at, one in enumerate(guide.get("numbers") or [], 1):
        see.phrase(f"수 {at}", one.get("label"), "name")
    see.note("전달 방식", {key: value for key, value in (guide.get("routes") or {}).items() if key != "sides"})
    for side in (guide.get("routes") or {}).get("sides", []):
        see.phrase("전달 방식의 쪽", side.get("title"), "title")
        for at, step in enumerate(side.get("steps", []), 1):
            see.note(f"{side.get('title')} {at}", step)
    see.note("작성 순서", {key: value for key, value in (guide.get("order") or {}).items() if key != "figure"})
    see.figure("작성 순서의 그림", (guide.get("order") or {}).get("figure"))
    for one in guide.get("colours") or []:
        if one.get("tone") not in TONES:
            see.tell("칸의 색", f"tone은 {', '.join(TONES)} 가운데 하나여야 함")
        see.phrase("칸의 색", one.get("name"), "name")
        see.text("칸의 색의 뜻", one.get("text"), "note", False)
    for at, one in enumerate(guide.get("before") or [], 1):
        see.note(f"유의 사항 {at}", one)
    seen = set()
    for one in guide.get("faq") or []:
        where = f"질문 {one.get('id')}"
        if not ID.match(str(one.get("id", ""))) or one["id"] in seen:
            see.tell(where, "id가 없거나 겹침")
        seen.add(one.get("id"))
        see.text(where, one.get("q"), "question", True)
        for part in one.get("a") or [None]:
            see.note(where, part)
        for sheet in one.get("sheets") or []:
            if sheet not in PLACES:
                see.tell(where, f"없는 시트: {sheet}")


def _sheets(see, body):
    listed = body.get("sheets") or []
    if "".join(one.get("id", "") for one in listed) != SHEETS:
        see.tell("시트", f"{SHEETS[0].upper()}부터 {SHEETS[-1].upper()}까지 차례대로 있어야 함")
    for one in listed:
        where = f"시트 {str(one.get('id')).upper()}"
        see.phrase(where, one.get("title"), "title")
        see.icon(where, one.get("icon"))
        see.note(where, one.get("lead"), "lead")
        see.figure(f"{where}의 그림", one.get("figure"))
        if not one.get("blocks"):
            see.tell(where, "입력 항목이 없음")
        for block in one.get("blocks") or []:
            see.phrase(f"{where} 묶음", block.get("title"), "title")
            if block.get("text"):
                see.text(f"{where} {block.get('title')}", block["text"], "note", True)
            for row in block.get("rows") or []:
                place = f"{where} {row.get('cell')}"
                see.phrase(place, row.get("ko"), "name")
                see.text(place, row.get("text"), "row", False)
                if row.get("unit"):
                    see.text(f"{place}의 단위", row["unit"], "unit", False)
                if row.get("need") not in NEEDS:
                    see.tell(place, f"need는 {', '.join(NEEDS)} 가운데 하나여야 함")
                if not row.get("en"):
                    see.tell(place, "양식의 영문 칸 이름(en)이 있어야 함")
        for text in one.get("prepare") or []:
            see.phrase(f"{where} 준비할 자료", text, "prepare")
        for at, note in enumerate(one.get("notes") or [], 1):
            see.note(f"{where} 유의 사항 {at}", note)
    result = body.get(RESULT) or {}
    see.note("요약본", result.get("lead"), "lead")
    for one in result.get("sheets") or []:
        see.note(f"요약본 {one.get('sheet')}", one)
    for at, one in enumerate(result.get("notes") or [], 1):
        see.note(f"요약본 유의 사항 {at}", one)


def _checklist(see, body):
    if tuple(key for key, _ in body.get("sectors") or []) != SECTORS:
        see.tell("점검표", f"부문은 {', '.join(SECTORS)} 차례로 있어야 함")
    seen = set()
    for group in body.get("groups") or []:
        see.phrase("점검표 묶음", group.get("title"), "title")
        for item in group.get("items") or []:
            where = f"점검표 {item.get('id')}"
            if not ID.match(str(item.get("id", ""))) or item["id"] in seen:
                see.tell(where, "id가 없거나 겹침")
            seen.add(item.get("id"))
            see.note(where, item, sentence=False)
            if any(one not in PLACES for one in item.get("sheets") or []):
                see.tell(where, "이어지는 시트(sheets)가 다름")
            if any(one not in SECTORS for one in item.get("sectors") or []):
                see.tell(where, "모르는 부문이 있음")


def problems(book, terms=None):
    see = Sheet(terms)
    _guide(see, book["guide"])
    _sheets(see, book["sheets"])
    _checklist(see, book["checklist"])
    return see.found
