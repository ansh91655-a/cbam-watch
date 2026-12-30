"""회사 홈페이지가 받아 쓰는 자료 묶음(data/homepage/v1/)을 만든다.

홈페이지는 이 사이트의 화면이나 다른 자료 파일을 읽지 않고 이 묶음만 받는다. 그래야 이 사이트의 자료 꼴이 바뀌어도 홈페이지가 깨지지 않는다.
묶음의 꼴은 판(v1)마다 정해 두고 지킨다. 칸을 더하는 것은 같은 판에서 한다. 칸의 이름을 바꾸거나 빼는 일은 새 판(v2)을 만들어 한동안 함께 싣는다.

- manifest.json: 판, 출처를 마지막으로 확인한 날(collected, priceChecked), 파일마다의 기준일(값이 바뀐 날), 줄 수, 지문(sha256)
- prices.json, uk.json: 정해진 때마다 공표되는 수치. 홈페이지는 검사를 통과하면 바로 바꾼다.
  적용 기간을 추정한 가격(assumed)과 공표된 뒤 고쳐진 값(revisions)은 담당자가 확인한 뒤에 바꾸고, 읽지 못한 행(unparsed)이 있으면 담당자에게 알린다
- goods.json, calc.json, duties.json: 법령에서 나온 품목, 기본값, 의무 일정. 홈페이지는 담당자가 원문과 대조한 뒤에 바꾼다
- rules.json, news.json, checklist.json, precursors.json: 글. 홈페이지는 담당자가 고른 것만 옮긴다.
  옮긴 소식이 그 뒤에 고쳐졌는지는 news.json의 prints(소식마다의 지문)로 안다. 고친 날을 적지 않고 고치면 기준일(asOf)은 그대로일 수 있다

무엇을 실을지는 sources/homepage.json에서 정하고, 그 파일의 on이 true일 때만 만든다. 유료 매체와 민간 기사는 넣지 않는다(출처의 등급 A와 B만).
묶음에 문제가 있으면 묶음만 빼고 알린다. 사이트의 배포는 멈추지 않는다(홈페이지는 앞서 받아 둔 사본을 계속 보여 준다).
묶음이 빠졌거나 알릴 것이 있으면 매일 하는 상태 점검에도 나온다(tools/run/homepage_health.py).

나뉜 곳: rows.py(파일마다의 줄), days.py(기준일), check.py(꼭 있어야 할 칸과 처음 보는 칸), pack.py(파일로 쓰기, 목록, 지문 대조)
검사: python -m tools.publish.homepage [사이트 폴더]   (파일마다 지문을 대조한다. 어긋나면 0이 아닌 값으로 끝난다)
"""
import json
import pathlib

from tools.common.jsonio import read_json
from tools.publish import calc, merge, shelf, ukcalc
from tools.publish.homepage import check, days, pack, rows

SOURCE = "sources/homepage.json"
BROKEN = (KeyError, TypeError, IndexError, AttributeError, StopIteration, ValueError)  # 자료의 꼴이 다를 때 나는 오류


def settings(path=None):
    """(설정, 문제). 설정 파일이 없으면 꺼 둔 것으로 본다. 파일이 깨졌거나 칸이 틀리면 꺼 둔 것으로 보되 문제를 돌려준다."""
    path = pathlib.Path(path or SOURCE)
    if not path.exists():
        return {"on": False}, []
    try:
        choice = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        return {"on": False}, [("설정", f"{path}를 읽지 못함: {error}")]
    wrong = check.settings(choice)
    return ({"on": False}, wrong) if wrong else (choice, [])


def collect(data_out, items, choice):
    """묶음에 넣을 자료: 이름 → (본문, 기준일). data_out은 사이트의 자료 폴더(뒤에 만든 것까지 모두 있는 상태)다."""
    data_out = pathlib.Path(data_out)
    made = lambda name: read_json(data_out / name, None)
    sectors = choice["sectors"]
    price, british, values, duty, rule, route, terms = made("prices.json"), made("ukcalc.json"), read_json(ukcalc.VALUES), made("duties.json"), made("regulations.json"), made("routes.json"), read_json(calc.SOURCE)
    told = rows.news(items, choice["news"], rows.tiers(read_json(shelf.REGISTRY, {}), choice["news"]), read_json(merge.MERGED, {}).get("merged", []))
    return {
        "prices": (rows.prices(price), days.prices(price)),
        "goods": (rows.goods(read_json(calc.GOODS), sectors), days.goods()),
        "calc": (rows.rates(terms, made("factor.json")), terms["asOf"]),
        "uk": (rows.uk(british, values), days.uk(values)),
        "duties": (rows.duties(duty), duty.get("asOf")),
        "rules": (rows.rules(rule, choice["rules"]), rule.get("asOf")),
        "news": (told, days.news(told)),
        "checklist": (rows.checklist(made("report/checklist.json"), sectors), days.checklist()),
        "precursors": (rows.precursors(route, sectors), route.get("asOf")),
    }


def notes(choice, items=None):
    """묶음은 실리지만 사람이 볼 것. 저장소의 자료만 보므로 사이트를 만들지 않고도 알 수 있다."""
    lines = lambda path, key: read_json(path, {}).get(key, [])
    return check.tells({"prices": lines("data/prices.json", "prices"), "uk": lines(ukcalc.VALUES, "quarters"), "rules": lines("data/regulations.json", "regulations"), "duties": lines("data/duties.json", "duties"),
                        "items": lines("data/items.json", "items") if items is None else items, "registry": read_json(shelf.REGISTRY, {})}, choice)


def write(data_out, items, config):
    """묶음을 data_out/homepage/v1/에 쓴다. (파일 수, 알릴 것)을 돌려준다. 켜 두지 않았으면 아무것도 만들지 않는다. config는 site.json의 본문이다.
    알릴 것 가운데 묶음을 못 쓰게 하는 것(check.stops)이 하나라도 있으면 묶음을 만들지 않는다."""
    choice, told = settings()
    if not choice["on"]:
        return 0, told
    try:
        bodies = collect(data_out, items, choice)
        stops, told = check.stops(bodies), notes(choice, items)
    except BROKEN as error:
        return 0, [("묶음을 뺌", f"자료의 꼴이 달라 만들지 못함: {type(error).__name__} {error}")]
    if stops:
        return 0, [("묶음을 뺌", f"{where}: {what}") for where, what in stops] + told
    pack.save(data_out, bodies, config)
    return len(bodies), told
