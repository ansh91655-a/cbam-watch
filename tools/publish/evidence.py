"""손으로 적은 자료의 근거 대목이 받아 둔 글에 그대로 있는지 본다. EU와 영국의 비용 추정(calc.py, ukcalc.py)이 함께 쓴다.

근거(evidence)는 { path, contains }이거나 그 목록이다. contains는 대목 하나나 대목의 목록이고, path는 받아 둔 글의 경로다.
주소에 분기나 초안 여부가 들어 있어 이름이 바뀌는 영국 정부 문서는 path 대신 page(문서 이름의 앞부분)로 적는다. 그 앞부분으로 시작하는 문서 가운데 하나에 대목이 있으면 된다.
"""
import pathlib
import re

from tools.ukcalc import pages

STORED = (pathlib.Path("collected/archive"), pathlib.Path("originals/text"))  # 근거로 삼을 수 있는 받아 둔 글: 모아 둔 공식 기록, EU 집행위원회 문서에서 뽑은 본문
DRIFT = "근거 어긋남"
_texts = {}


def text_of(path):
    """받아 둔 글을 빈칸을 하나로 줄여 돌려준다. 저장소의 받아 둔 자료 폴더 밖이거나 없으면 None."""
    file = pathlib.Path(str(path))
    if not any(folder in file.parents for folder in STORED) or ".." in file.parts or not file.exists():
        return None
    if str(file) not in _texts:
        _texts[str(file)] = " ".join(file.read_text(encoding="utf-8").split())
    return _texts[str(file)]


def page_text(prefix):
    """이름이 prefix로 시작하는 영국 정부 문서들의 글을 이은 것. 없으면 None"""
    found = [text_of(record["textPath"]) for record in pages.like(pages.load(), prefix)]
    return " ".join(text for text in found if text) or None


def phrases_of(evidence):
    contains = (evidence or {}).get("contains")
    return [contains] if isinstance(contains, str) else list(contains or [])


def evidence_problems(where, evidence, values=()):
    """근거 대목이 받아 둔 글에 있는지, 값들이 그 대목 안에 '10 %' 꼴로 들어 있는지 본다. 근거가 여럿이면(목록) 하나씩 본다."""
    if isinstance(evidence, list):
        return [row for one in evidence for row in evidence_problems(where, one, values)] if evidence else [(where, "근거 글의 경로나 대목이 없음")]
    phrases = phrases_of(evidence)
    if not isinstance(evidence, dict) or not (evidence.get("path") or evidence.get("page")) or not phrases:
        return [(where, "근거 글의 경로나 대목이 없음")]
    text = page_text(evidence["page"]) if evidence.get("page") else text_of(evidence["path"])
    if text is None:
        return [(where, f"{DRIFT}: 근거 글이 없음: {evidence.get('page') or evidence['path']}")]
    found = [(where, f"{DRIFT}: 글에 없는 대목 '{phrase[:60]}'") for phrase in phrases if " ".join(phrase.split()) not in text]
    joined = " ".join(phrases)
    found += [(where, f"{DRIFT}: 대목에 값 {value:g} %가 없음") for value in values if not re.search(rf"(?<![\d.,]){value:g}\s?%", joined)]
    return found


def keys_of(entry):
    """항목이 가리키는 근거 자료의 열쇠들: source(하나)나 sources(여럿)로 적는다."""
    if isinstance(entry.get("sources"), list):
        return [key for key in entry["sources"] if isinstance(key, str)]
    return [entry["source"]] if isinstance(entry.get("source"), str) else []
