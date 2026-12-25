"""사이트의 설명 그림(figure)이 꼴을 갖췄는지 본다. 해설서의 절(tools.publish.handbook)과 생산공정 자료(tools.publish.routes)가 부른다.

그림은 글을 한눈에 보이게 한 것이다. 글에 없는 사실을 그림에만 적지 않는다(근거는 그 글의 basis가 맡는다).
수나 날짜가 들어가는 그림은 시험(tests/test_handbook_figures.py)이 글과 다른 참고 자료에 견준다.
화면은 site/js/figure/figure.js가 그린다(종류마다 figure/kinds/의 모듈 하나).

모든 그림에 "kind", "title"(그림의 이름), 선택으로 "note"(그림 아래의 한 줄)와 "after"가 있다.
  after     그림을 놓는 자리: 그림 앞에 오는 문단의 수. 적지 않으면 문단을 모두 놓은 뒤에 그림을 놓는다.
            마지막 문단이 목록을 가리키는데('아래와 같은 …') 그림이 그 목록의 그림이 아닐 때, 그림을 그 문단 앞으로 올리는 데 쓴다.
"photo"는 실제 사진의 이름이다(site/js/photo/where.js). 사진이 그 칸의 뜻을 바로 보여 줄 때만 적는다(여섯 부문). "tone"은 칸의 뜻이다(check.TONES).

단순한 그림(simple.py)
  flow      차례나 흐름. {"steps": [{"title", "text"?, "tag"?}]}  번호는 화면이 붙인다
  timeline  때의 흐름. {"bands": [{"label", "text"?, "marks": [{"date": "2027-02-01" 또는 "when": "2027년 각 분기 말", "edge": "부터"|"까지"?, "label", "text"?}]}]}
  tiles     칸의 묶음. {"items": [{"photo"?, "title", "text"?, "href"?}]}
  matrix    넣는지 아닌지의 표. {"cols": ["칸 이름", …], "rows": [{"title", "cells": [true, false, …], "text"?}], "yes": "넣음", "no": "넣지 않음"}
  lanes     두 쪽이 하는 일과 넘겨주는 것. {"lanes": [{"title", "items": […]}, …둘], "handover": "넘겨주는 것"}
  equation  셈의 틀. {"terms": [{"label", "text"?}], "ops": ["+", "−", "×", "÷", "="]}  ops는 terms보다 하나 적다
  bars      묶음별 막대. {"unit": "%", "groups": ["2026년", …], "series": [{"name", "values": [10, 20, 30]}]}  series는 둘까지
  split     전체를 몫으로 나눈 막대. {"unit": "tCO2e", "whole": {"label", "value"}, "parts": [{"label", "value"}, …]}  parts는 둘
  factor    CBAM 계수의 연도별 값(data/factor.json의 경로 하나). {"path": "current"}

관계와 구조(maps.py)
  graph     관계도와 공정도. {"cols": 3, "nodes": [{"id", "at": [칸, 줄], "span"?: [칸 수, 줄 수], "title", "text"?, "tone"?, "href"?}],
            "wires": [{"from", "to", "text"?(번호를 달아 아래 목록에 적는 글), "word"?(선 위의 짧은 말), "dash"?, "out"?, "in"?(나가고 들어가는 쪽: l·r·t·b),
            "outAt"?, "inAt"?(그 변의 어디쯤인지 0~1), "lane"?(나란한 선의 자리), "turn"?(꺾이는 자리 0~1)}],
            "frames"?: [{"id"?(선이 묶음에 닿을 때), "title", "from": [칸, 줄], "to": [칸, 줄]}], "keys"?: [{"tone", "text"}]}
  tree      갈래. {"root": {"title", "text"?, "href"?}, "branches": [{"title", "text"?, "items": [{"title", "text"?, "tag"?(여럿이면 목록), "href"? 또는 "links"?: [{"text", "href"}]}]}]}
  decide    판단 순서. {"steps": [{"ask", "text"?, "out": "예"|"아니요"(옆으로 나가는 답), "end": {"title", "text"?, "tone"?}}], "last": {"title", "text"?, "tone"?}}
  compare   견주기. {"sides": [{"title", "text"?}], "rows": [{"name", "cells": […sides의 수만큼]}]}
  threshold 임계값의 앞과 뒤. {"mark": {"value", "text"}, "below": {"title", "items"}, "above": {"title", "items"}, "except"?: {"title", "text"?}}
  ring      해마다 되풀이되는 일. {"center": {"title", "text"?}, "marks": [{"dates": ["09-30", …], "edge"?, "when"?(날짜 대신 적는 말), "title", "text"?, "tone"?}]}
  code      코드의 자리마다의 뜻. {"parts": [{"digits": "72", "name", "text"?}]}

값(charts.py)
  waterfall 더하고 빼는 셈. {"unit", "steps": [{"label", "value"(더하거나 뺄 수) 또는 "total"(그때까지의 합), "text"?}]}
  stairs    해마다의 몫(data/factor.json의 경로 하나). {"path": "current", "free": "무상할당 쪽의 이름", "pay": "인증서 쪽의 이름"}
  spread    기본값의 분포(사이트의 data/spread.json: tools.publish.spread). {"origin": "kr", "sector"?: "steel"}
"""
from tools.publish.figures import charts, maps, simple
from tools.publish.figures.check import LIMITS, text

CHECKS = {**simple.CHECKS, **maps.CHECKS, **charts.CHECKS}
KINDS = tuple(CHECKS)
# 종류마다 그림의 바로 아래에 적을 수 있는 이름(kind, title, note, after는 어느 그림에나 있다)
PARTS = {"flow": "steps", "timeline": "bands", "tiles": "items", "matrix": "cols rows yes no", "lanes": "lanes handover", "equation": "terms ops", "bars": "unit groups series",
         "split": "unit whole parts", "factor": "path", "graph": "cols nodes wires frames keys", "tree": "root branches", "decide": "steps last", "compare": "sides rows",
         "threshold": "mark below above except", "ring": "center marks", "code": "parts", "waterfall": "unit steps", "stairs": "path free pay", "spread": "origin sector"}
GONE = {"art", "icon"}   # 예전의 삽화와 아이콘. 칸에 적어도 그려지지 않으므로 적혀 있으면 알린다
SILENT = ("kind", "photo", "href", "date", "dates", "path", "edge", "ops", "id", "at", "span", "from", "to", "in", "out", "inAt", "outAt", "lane", "turn", "tone", "origin", "sector")   # 글이 아닌 것


def problems(figure, paragraphs=None):
    """그림 하나의 꼴 문제들(글). 문제가 없으면 빈 목록. paragraphs: 그 절의 문단 수(주면 after가 그 안의 자리인지 본다)."""
    if not isinstance(figure, dict):
        return ["그림의 꼴이 다름"]
    if figure.get("kind") not in CHECKS:
        return [f"그림의 종류를 모름: {figure.get('kind')!r}"]
    found = []
    text(figure.get("title"), LIMITS["title"], "title", found)
    text(figure.get("note"), LIMITS["note"], "note", found, needed=False)
    after = figure.get("after")
    if after is not None and (isinstance(after, bool) or not isinstance(after, int) or after < 1 or (paragraphs is not None and after >= paragraphs)):
        found.append("after는 그림 앞에 오는 문단의 수로, 1부터 문단 수보다 하나 적은 수까지 적음")
    CHECKS[figure["kind"]](figure, found)
    strange = set(figure) - {"kind", "title", "note", "after", *PARTS[figure["kind"]].split()} | GONE & _names(figure)
    if strange:
        found.append(f"쓰지 않는 이름이 있음: {', '.join(sorted(strange))}")
    return found


def _names(value):
    """그림 안의 모든 이름(깊은 곳까지)."""
    if isinstance(value, dict):
        return set(value) | {name for one in value.values() for name in _names(one)}
    return {name for one in value for name in _names(one)} if isinstance(value, list) else set()


def _walk(value, visit, name=""):
    if isinstance(value, dict):
        for key, one in value.items():
            _walk(one, visit, key)
    elif isinstance(value, list):
        for one in value:
            _walk(one, visit, name)
    else:
        visit(name, value)


def texts(figure):
    """그림에 적힌 모든 글(용어집이 쓰지 말라는 표기를 보고, 글과 수를 견주는 데 쓴다)."""
    found = []
    _walk(figure if isinstance(figure, dict) else {}, lambda name, value: found.append(value) if isinstance(value, str) and name not in SILENT else None)
    return found


def hrefs(figure):
    """그림 안의 사이트 주소들(가리키는 화면이 있는지는 부르는 쪽이 본다)."""
    found = []
    _walk(figure if isinstance(figure, dict) else {}, lambda name, value: found.append(str(value)) if name == "href" and value else None)
    return found
