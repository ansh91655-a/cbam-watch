"""사업자 배출량 보고서 안내(#report): EU 집행위원회가 게시한 양식(엑셀)을 시트별로 설명하는 자료.

원본은 data/report/에 있다.
- guide.json      개요: 어느 판을 설명하는지(documents), 전달 방식, 작성 순서, 칸의 색, 작성 전 유의 사항, 자주 묻는 질문
- sheets.json     시트 A~K의 입력 항목과 유의 사항, 요약본과 도구 시트
- checklist.json  부문별 자료 점검표
- names.json      양식의 품목 목록에 적힌 영문 이름의 국문 이름
글마다 근거(evidence)를 적는다: template(양식의 영문 대목), manual(사용 설명서의 대목), laws(규정 원문의 조각과 대목). 대목은 원문 그대로여야 한다.

모듈
  versions   안내가 설명하는 판과 그 원문 파일. 새 판이 게시되면 알린다
  evidence   근거로 적은 대목이 원문에 있는지 본다
  shape      자료의 꼴과 국문 표기를 본다
  goods      양식의 품목 목록에서 품목별 조회 자료를 만든다
  public     사이트에 싣는 꼴로 바꾼다(대목은 빼고 어느 자료에 적힌 것인지만 남긴다)

쓰는 법: build_site가 write()를 부른다. 손으로 볼 때는 python -m tools.publish.report [만든 사이트의 data 폴더]
"""
from tools.common.jsonio import read_json, write_json
from tools.publish.report import evidence, goods, public, shape, versions

FOLDER = "data/report"
PARTS = ("guide", "sheets", "checklist", "names")


def load(folder=FOLDER):
    """자료 네 벌. 읽지 못한 것은 None이다."""
    return {name: read_json(f"{folder}/{name}.json", None) for name in PARTS}


def problems(book, laws_dir=None, term_index=None, law_texts=None):
    """(막을 문제들, 알리기만 할 것들). 꼴이 다르거나 양식과 설명서에 없는 대목이면 막고, 법령이 바뀌어 어긋난 것과 새 판은 알린다.
    law_texts: 사이트의 규정 원문(laws_dir) 대신 근거를 대조할 글(상태 점검이 준다)."""
    missing = [name for name in PARTS if not isinstance(book.get(name), dict)]
    if missing:
        return [(f"data/report/{name}.json", "읽지 못함") for name in missing], []
    stop = shape.problems(book, term_index)
    files = versions.pinned(book["guide"])
    stop += [("원문", f"안내가 설명하는 판의 파일이 없음: {name}") for name, one in files.items() if one is None]
    if stop:
        return stop, []
    lines, drift = evidence.problems(book, files, laws_dir, law_texts)
    return stop + lines, drift + versions.newer(book["guide"])


def write(data_out, term_index=None):
    """사이트의 data/report/를 만든다. (시트의 수, 막을 문제들, 알릴 것들)을 돌려준다."""
    book = load()
    laws_dir = data_out / "laws"
    stop, tell = problems(book, laws_dir, term_index)
    if stop:
        return 0, stop, tell
    table, unnamed = goods.build(versions.pinned(book["guide"])["template"]["file"], book["names"])
    if unnamed:
        return 0, [("품목 목록", f"국문 이름이 없음: {one}") for one in unnamed], tell
    for name, body in public.shaped(book, laws_dir).items():
        write_json(data_out / "report" / f"{name}.json", body)
    write_json(data_out / "report" / "goods.json", table)
    return len(book["sheets"]["sheets"]), [], tell
