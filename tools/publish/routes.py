"""부문별 생산공정의 자료(data/routes.json)를 검사하고 사이트에 실을 모양으로 바꾼다. 부문별 정보의 '생산공정과 전구물질'이 쓴다.

공정과 산정 범위는 이행규정 (EU) 2025/2547 부속서 I 제3호와 EU 집행위원회의 부문별 가이던스에서 옮겨 적은 것이다. 손으로 적고, 부문마다 근거가 된 대목을 가리킨다.

꼴
  {"asOf": "2026-12-22", "common": ["모든 부문에 함께 적용되는 점 한 문장", …],
   "commonBasis": [근거, …],
   "sectors": [{"sector": "steel", "lead": "흐름을 설명하는 한두 문장", "figure": {"kind": "graph", …}(꼴은 tools/publish/figures),
                "steps": [{"name": "품목군이나 공정의 이름", "cn": "CN 코드", "route"?: "생산경로", "from"?: "전구물질", "count": "직접배출량에 넣는 것", "out"?: "빼는 것"}, …],
                "note"?: "이 부문에만 해당하는 점", "basis": [근거, …]}]}
  근거는 해설서와 같다: {"act": "32025R2547", "part": "annex-i", "contains": ["원문의 영문 대목", …]}

검사 둘(해설서와 같은 방식)
- 꼴: 글의 길이와 표기, 용어집이 쓰지 말라는 표기, 그림의 꼴, 여섯 부문이 하나씩 있는지. 어긋나면 사이트 만들기를 멈춘다.
- 근거: contains의 영문 대목이 그 조각의 원문에 있는지. 어긋나면 '근거 어긋남'으로 알리기만 한다.

검사: python -m tools.publish.routes [--laws <사이트의 data/laws 폴더>]
"""
import argparse
import sys

from tools.check import term_check
from tools.common.jsonio import read_json
from tools.publish import crossrefs, figures, handbook

SOURCE = "data/routes.json"
SECTORS = "sources/sectors.json"
LIMITS = {"lead": 260, "common": 200, "note": 260, "name": 40, "cn": 90, "route": 60, "from": 90, "count": 220, "out": 90}
SENTENCES = ("lead", "common", "note")


def _worded(where, value, name, terms, needed=True):
    if value in (None, "") and not needed:
        return []
    return [(where, f"{name}: {what}") for _, what in handbook.wording(name, value, LIMITS[name], terms, name in SENTENCES)]


def _basis(where, refs, known, laws_dir, cache):
    """근거의 꼴과, 규정 원문이 있으면 그 대목이 실제로 있는지."""
    return handbook.basis_problems(where, refs, known, laws_dir, cache)


def problems(body, terms=None, laws_dir=None):
    """[(어디, 무엇)]"""
    if not isinstance(body, dict) or not isinstance(body.get("sectors"), list):
        return [("생산공정", "sectors가 없음")]
    known = handbook.known_laws(read_json(f"{laws_dir}/index.json", None)) if laws_dir else None
    cache, found = {}, []
    for text in body.get("common") or [""]:
        found += _worded("공통", text, "common", terms)
    found += _basis("공통", body.get("commonBasis"), known, laws_dir, cache)
    keys = [one.get("sector") for one in body["sectors"] if isinstance(one, dict)]
    wanted = [one["key"] for one in read_json(SECTORS, {}).get("sectors", [])]
    if sorted(map(str, keys)) != sorted(wanted):
        found.append(("생산공정", f"여섯 부문이 하나씩 있어야 함: {', '.join(wanted)}"))
    for one in body["sectors"]:
        where = str(one.get("sector"))
        found += _worded(where, one.get("lead"), "lead", terms) + _worded(where, one.get("note"), "note", terms, False)
        found += [(f"{where} 그림", what) for what in figures.problems(one.get("figure"))]
        for text in figures.texts(one.get("figure")):
            found += [(f"{where} 그림", what) for _, what in handbook.wording("그림", text, 10 ** 6, terms, False)]
        steps = one.get("steps")
        if not isinstance(steps, list) or not steps:
            found.append((where, "steps가 없음"))
            continue
        for at, step in enumerate(steps, 1):
            here = f"{where} 공정 {at}"
            for name in ("name", "cn", "count"):
                found += _worded(here, step.get(name), name, terms)
            for name in ("route", "from", "out"):
                found += _worded(here, step.get(name), name, terms, False)
        found += _basis(where, one.get("basis"), known, laws_dir, cache)
    return found


def _named(refs, known):
    return [{"act": one["act"], "part": one.get("part", ""), "label": crossrefs.label(known, one["act"], one.get("part", "")) if known else one["act"]}
            for one in refs or [] if not known or one["act"] in known["acts"]]


def public(body, known=None):
    """사이트에 싣는 모양: 근거의 영문 대목을 빼고 이름을 붙인다. 공통으로 적용되는 점은 부문마다 함께 싣는다."""
    common = {"common": body.get("common") or [], "commonBasis": _named(body.get("commonBasis"), known)}
    return {"asOf": body.get("asOf", ""), "sectors": [{**{key: one[key] for key in ("sector", "lead", "figure", "steps", "note") if one.get(key)}, **common, "basis": _named(one.get("basis"), known)} for one in body.get("sectors", [])]}


def main(argv=None):
    parser = argparse.ArgumentParser(description="부문별 생산공정의 자료를 검사한다")
    parser.add_argument("--laws", default="", help="사이트의 data/laws 폴더(근거 대목까지 보려면)")
    args = parser.parse_args(argv)
    body = read_json(SOURCE, None)
    found = problems(body, term_check.load(), args.laws or None)
    for where, what in found:
        print(f"{where}: {what}")
    stopping = handbook.blocking(found)
    print(f"부문 {len((body or {}).get('sectors', []))}개, 문제 {len(stopping)}건, 근거 어긋남 {len(found) - len(stopping)}건")
    return 1 if stopping else 0


if __name__ == "__main__":
    sys.exit(main())
