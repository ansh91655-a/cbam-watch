"""공개 사이트 폴더(_site)를 만든다: 화면 파일, 게시 데이터, 수집 결과에서 만든 데이터.

저장소 맨 위에서 `python -m tools.publish.build_site [출력 폴더]`로 돌린다. 데이터 파일이 깨져 있으면 0이 아닌 값으로 끝난다.
"""
import json
import pathlib
import shutil
import sys

from tools.check import term_check
from tools.common.jsonio import read_json, today, write_json
from tools.laws import build as laws
from tools.pdfko import site as pdf_site
from tools.cn import korean
from tools.publish.figures import shelf as figure_shelf
from tools.publish import bundle, calc, countries, crossrefs, derive, duties, event_merge, factor, feed, gloss, handbook, homepage, item_sheet, merge, passages, preload, prepare, procedures, qa, quotes, regulations, report, roadmap, routes, rule_steps, rule_turn, sectors, share, shelf, source_names, spread, thumbs, toolkit, ukcalc

DATA_FILES = ["items", "events", "digests", "terms", "topics", "prices"]
LIST_KEY = {"items": "items", "events": "events", "digests": "digests", "terms": "terms", "topics": "topics", "prices": "prices"}


def main(argv):
    out = pathlib.Path(argv[0] if argv else "_site")
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree("site", out, ignore=shutil.ignore_patterns("site.config.json"))
    data_out = out / "data"
    data_out.mkdir(parents=True, exist_ok=True)

    counts, problems, bodies = {}, [], {}
    for name in DATA_FILES:
        source = pathlib.Path(f"data/{name}.json")
        body = read_json(source, None) if source.exists() else {LIST_KEY[name]: []}
        if body is None or not isinstance(body.get(LIST_KEY[name]), list):
            problems.append(f"data/{name}.json 을 읽지 못함")
            body = {LIST_KEY[name]: []}
        if name == "items":  # 싣지 않기로 한 출처(원문이 유료인 매체)의 소식은 여기에서 빠진다. 뒤의 모든 것은 남은 소식만 본다
            body = {**body, "items": shelf.visible(body["items"], shelf.hidden())}
        counts[name] = len(body[LIST_KEY[name]])
        bodies[name] = body
    # 출처의 이름을 화면에 적는 국문 이름으로 바꾼다(저장소의 자료는 그대로다). 뒤의 모든 것(소식, 일정, 가격, 피드)이 바꾼 이름을 쓴다
    shown = source_names.labels()
    named = source_names.by_name(shown, bodies["items"]["items"])
    bodies["items"] = {**bodies["items"], "items": source_names.rename_items(bodies["items"]["items"], shown)}
    bodies["events"] = {**bodies["events"], "events": source_names.rename_rows(bodies["events"]["events"], named)}
    if "source" in bodies["prices"]:
        bodies["prices"] = {**bodies["prices"], "source": source_names.rename_source(bodies["prices"]["source"], shown)}
    # 규제별 진행 상황: 연혁의 근거를 다시 맞춰 보고, 안에서만 쓰는 값을 뺀 뒤 관련 소식을 붙여 싣는다
    rules = read_json("data/regulations.json", None)
    if rules is None:
        problems.append("data/regulations.json 을 읽지 못함")
        rules = {"groups": [], "regulations": []}
    rule_found = regulations.problems(rules, kinds=("format",))
    problems += [f"규제 자료: {where}: {what}" for where, what in rule_found if not what.startswith(rule_steps.GAP)]
    for where, what in rule_found:  # 큰 단계와 세부 단계가 어긋난 것은 알리기만 한다(상태 점검이 따로 알린다)
        if what.startswith(rule_steps.GAP):
            print(f"알림: 규제 자료: {where}: {what}")
    for where, what in regulations.problems(rules, kinds=("evidence",)):  # 근거가 달라진 것은 알리기만 한다
        print(f"규제 자료 점검: {where}: {what}")
    rules = rule_turn.book_on(rules, today())   # 시행일이 지난 규제는 바뀐 모습으로 싣는다(아래의 일정과 검색도 같다)
    write_json(data_out / "regulations.json", regulations.public(rules, bodies["items"]["items"]))
    counts["regulations"] = len(rules.get("regulations", []))

    # 일정에는 가격표에 적힌 게시일과 규제의 다음 일정을 더한다(가격표나 규제 자료가 바뀌면 일정도 따라 바뀐다)
    bodies["events"] = {**bodies["events"], "events": derive.events(bodies["events"]["events"], bodies["prices"], rules)}
    # 실무 달력(법령에 날짜가 적힌 의무)을 일정에 더한다. 같은 일을 가리키는 게시 데이터의 일정은 의무 쪽을 남긴다.
    # 꼴이 깨졌으면 멈추고, 법령 글과 달라진 것은 알리기만 한다
    duty_book = read_json(duties.SOURCE, None)
    duty_found = duties.problems(duty_book)
    duty_broken = [row for row in duty_found if not row[1].startswith("근거 어긋남")]
    problems += [f"실무 달력: {where}: {what}" for where, what in duty_broken]
    for where, what in duty_found:
        if what.startswith("근거 어긋남"):
            print(f"알림: 실무 달력: {where}: {what}")
    if not duty_broken:
        kept = [event for event in bodies["events"]["events"] if not duties.superseded(event, duty_book)]
        bodies["events"] = {**bodies["events"], "events": sorted(kept + duties.events(duty_book), key=lambda row: (str(row.get("date", "")), str(row.get("title", ""))))}
        write_json(data_out / "duties.json", duties.public(duty_book))
    # 여러 소식이 알린 같은 일은 하나로 묶는다(출처는 모두 남는다)
    merged, folded = event_merge.merge(bodies["events"]["events"])
    bodies["events"] = {**bodies["events"], "events": merged}
    if folded:
        print(f"일정: 같은 일을 적은 {folded}건을 묶음")
    counts["events"] = len(bodies["events"]["events"])
    # 기업 활용 자료: 국내 기업이 바로 쓸 수 있는 소식에 묶음(use)과 자료를 낸 곳(origin)을 붙인다
    kit = toolkit.load()
    problems += [f"기업 활용 자료: {where}: {what}" for where, what in toolkit.problems(kit, bodies["items"]["items"])]
    bodies["items"] = {**bodies["items"], "items": toolkit.attach(bodies["items"]["items"], kit)}
    write_json(data_out / "toolkit.json", toolkit.public(kit))
    counts["toolkit"] = sum(1 for item in bodies["items"]["items"] if item.get("use"))
    # 원문 발췌를 제목, 문장, 목록, 표로 나눈 꼴(quote)로 바꾼다. 읽을 꼴이 되지 않는 발췌는 싣지 않고 알린다
    for where, what in quotes.problems(bodies["items"]["items"]):
        print(f"알림: 원문 발췌: {where}: {what}")
    bodies["items"] = {**bodies["items"], "items": quotes.attach(bodies["items"]["items"])}
    # 미리보기 그림이 있는 소식에는 그림의 주소를 붙인다
    bodies["items"] = {**bodies["items"], "items": thumbs.attach(bodies["items"]["items"])}
    for name, body in bodies.items():  # 소식은 안에서만 쓰는 값(출처의 안쪽 이름 등)을 빼고 싣는다. 뒤의 단계들은 빼지 않은 자료를 쓴다
        write_json(data_out / f"{name}.json", derive.public_items(body) if name == "items" else body)
    # 하나로 묶은 소식의 옛 번호가 어디로 갔는지(옛 주소로 온 사람을 남긴 소식으로 넘긴다)
    records = read_json(merge.MERGED, {"merged": []}).get("merged", [])
    write_json(data_out / "moved.json", {"moved": merge.moved(records, {item["id"] for item in bodies["items"]["items"]})})

    # CBAM 계수(그림과 비용 추정이 쓴다). 꼴이 깨졌으면 멈추고, 법령 글과 달라진 것은 알리기만 한다
    book = read_json(factor.SOURCE, None)
    drift = [row for row in factor.problems(book) if row[1].startswith("근거 어긋남")]
    broken = [row for row in factor.problems(book) if not row[1].startswith("근거 어긋남")]
    problems += [f"CBAM 계수: {where}: {what}" for where, what in broken]
    for where, what in drift:
        print(f"알림: CBAM 계수: {where}: {what}")
    if not broken:
        write_json(data_out / "factor.json", factor.public(book))

    # 품목명의 국문 참고 번역. 품목 코드 조회와 비용 추정의 자료에 붙인다. 번역이 없는 품목은 영문만 보이므로 알리기만 한다
    korean_book, codes = korean.load(), read_json("data/cn.json", None)
    korean_found = korean.problems(korean_book, codes or {}, (read_json(calc.GOODS, None) or {}).get("goods", []))
    problems += [f"국문 품목명: {where}: {what}" for where, what in korean.blocking(korean_found)]
    lacking = [where for where, what in korean_found if what == korean.MISSING]
    if lacking:
        print(f"알림: 국문 품목명이 없는 품목 {len(lacking)}개: {', '.join(lacking[:5])}")

    # 인증서 비용 추정의 자료(법령의 표에서 만든 품목별 벤치마크와 기본값). 꼴이 깨졌으면 멈추고, 받아 둔 글과 달라진 것은 알리기만 한다
    terms, goods = read_json(calc.SOURCE, None), read_json(calc.GOODS, None)
    calc_found = calc.problems(terms, goods)
    problems += [f"비용 추정: {where}: {what}" for where, what in calc.blocking(calc_found)]
    for where, what in calc_found:
        if what.startswith(calc.DRIFT):
            print(f"알림: 비용 추정: {where}: {what}")
    if not calc.blocking(calc_found):
        (data_out / "calc.json").write_text(calc.dump(korean.for_goods(calc.public(terms, goods, (read_json(ukcalc.VALUES, None) or {}).get("exchange") or []), korean_book, 6)), encoding="utf-8")
        counts["calc"] = len(goods["goods"])
        # 기본값의 분포(해설서와 부문별 정보의 그림이 쓴다). 위의 자료에서 부문과 품목 묶음마다 모은다
        spread_body, spread_problems = spread.load()
        problems += spread_problems
        write_json(data_out / "spread.json", spread_body)

    # 영국 CBAM 비용 추정의 자료(영국 정부가 공표한 기본값, 분기별 요율, 고시 환율). 위와 같이 본다
    terms, values = read_json(ukcalc.SOURCE, None), read_json(ukcalc.VALUES, None)
    uk_found = ukcalc.problems(terms, values)
    problems += [f"영국 비용 추정: {where}: {what}" for where, what in ukcalc.blocking(uk_found)]
    for where, what in uk_found:
        if what.startswith(ukcalc.DRIFT):
            print(f"알림: 영국 비용 추정: {where}: {what}")
    if not ukcalc.blocking(uk_found):
        (data_out / "ukcalc.json").write_text(calc.dump(korean.for_goods(ukcalc.public(terms, values), korean_book, 5, remarks=False)), encoding="utf-8")
        counts["ukcalc"] = len(values["goods"])

    # 국가별 기본값 비교의 자료(법령의 나라별 표에서 만든 값과 설명 글). 위와 같이 본다
    terms, values, names = read_json(countries.SOURCE, None), read_json(countries.VALUES, None), read_json(countries.NAMES, None)
    country_found = countries.problems(terms, values, names)
    problems += [f"국가별 기본값: {where}: {what}" for where, what in countries.blocking(country_found)]
    for where, what in country_found:
        if what.startswith(countries.DRIFT):
            print(f"알림: 국가별 기본값: {where}: {what}")
    if not countries.blocking(country_found):
        (data_out / "countries.json").write_text(calc.dump(countries.public(terms, values, names)), encoding="utf-8")
        counts["countries"] = len(names["countries"])

    # 품목 코드 조회의 목록(법령 원문에서 뽑은 것)
    if codes is None or not codes.get("current"):
        problems.append("data/cn.json 을 읽지 못함")
    else:
        write_json(data_out / "cn.json", korean.with_names(codes, korean_book))
        counts["cn"] = len(codes["current"])

    # 규정 원문과 국문 번역, 전체 규정 검색에 쓰는 글(받아 둔 법령의 글에서 만든다)
    counts["laws"] = laws.write(data_out)
    counts["pdfs"] = pdf_site.write(out)  # 원문과 같은 자리에 번역을 앉힌 국문 PDF(도구가 없는 환경에서는 싣지 않는다)
    # CBAM 해설서: 꼴이 깨졌으면 멈추고, 근거로 적은 대목이 규정 원문이나 받아 둔 글과 달라진 것은 알리기만 한다
    guide = read_json(handbook.SOURCE, None)
    plan = read_json(prepare.SOURCE, None)   # 역할별 준비 목록(해설서의 '함께 보기'가 가리키는 곳이 있는지 보는 데 쓴다)
    guide_found = handbook.problems(guide, term_check.load(), data_out / "laws", rules={rule.get("id") for rule in rules.get("regulations", [])},
                                    prepared=prepare.listed(plan) if plan else None) if guide else [("해설서", "data/handbook.json 을 읽지 못함")]
    problems += [f"해설서: {where}: {what}" for where, what in handbook.blocking(guide_found)]
    for where, what in guide_found:
        if what.startswith(handbook.DRIFT):
            print(f"알림: 해설서: {where}: {what}")
    if guide and not handbook.blocking(guide_found):
        known = handbook.known_laws(read_json(data_out / "laws" / "index.json", None))
        found_passages = passages.write(data_out, guide, known)   # 근거로 댄 규정 원문의 문단(장마다 한 파일. 화면은 펼칠 때 읽는다)
        counts["passages"] = sum(found_passages.values())
        book = handbook.public(guide, known, found_passages)
        write_json(data_out / "handbook.json", book)
        write_json(data_out / "figures.json", figure_shelf.shelf(book))   # 다른 메뉴가 부르는 그림만
        counts["handbook"] = sum(len(chapter.get("sections", [])) for chapter in guide.get("chapters", []))
    # EU 공식 질의응답: 질문마다의 한 줄 답과 역할, 부문. 꼴이 깨졌으면 멈추고, 문서가 새로 나와 답이 달라진 것은 그 질문의 한 줄 답만 빼고 알린다
    counts["qa"], qa_found = qa.write(data_out, {rule.get("id"): rule.get("name") for rule in rules.get("regulations", [])})
    problems += [f"질의응답: {where}: {what}" for where, what in qa.blocking(qa_found)]
    for where, what in qa_found:
        if what.startswith(qa.DRIFT):
            print(f"알림: 질의응답: {where}: {what}")
    # 입법 절차: EU 기관의 역할과 법이 만들어지는 절차의 단계. 꼴이 깨졌으면 멈추고, 근거로 적은 말이 받아 둔 글과 달라진 것은 알리기만 한다.
    # 규제마다 지금 어느 단계인지는 위에서 규제 자료를 실을 때 함께 셈해 실었다(regulations.public의 progress)
    steps_book = read_json(procedures.SOURCE, None)
    steps_found = procedures.problems(steps_book, term_check.load())
    problems += [f"입법 절차: {where}: {what}" for where, what in procedures.blocking(steps_found)]
    for where, what in steps_found:
        if what.startswith(procedures.DRIFT):
            print(f"알림: 입법 절차: {where}: {what}")
    if isinstance(steps_book, dict) and not procedures.blocking(steps_found):
        write_json(data_out / "procedures.json", procedures.public(steps_book))
        counts["procedures"] = len(steps_book.get("kinds", []))
    # 소식, 의무 일정, 용어집에 적힌 법령과 조문을 규정 원문으로 잇는다(글에 또렷이 적힌 곳만). 근거 칸에 적힌 조각이 글에 없으면 알리기만 한다
    guide_terms = procedures.gloss_terms(steps_book) if counts.get("procedures") else []   # 입법 절차 화면이 풀이한 용어(용어집과 글 속 용어 풀이가 그 화면으로 잇는다)
    linked, unlinked = crossrefs.write(data_out, bodies["items"]["items"], read_json(data_out / "duties.json", {}).get("duties", []),
                                       bodies["terms"].get("terms", []), today(), {rule.get("id") for rule in rules.get("regulations", [])}, guide_terms)
    # 부문별 모아 보기: 부문마다 대상 품목, 안내 문서, 기본값·벤치마크, 소식을 모은다(무엇을 모을지는 sources/sectors.json)
    counts["sectors"], sector_problems = sectors.write(data_out, bodies["items"]["items"])
    problems += [f"부문별 모아 보기: {where}: {what}" for where, what in sector_problems]
    # 부문별 생산공정: 공정도와 공정마다의 산정 범위. 꼴이 깨졌으면 멈추고, 근거로 적은 대목이 원문과 달라진 것은 알리기만 한다
    routes_book = read_json(routes.SOURCE, None)
    routes_found = routes.problems(routes_book, term_check.load(), data_out / "laws")
    problems += [f"생산공정: {where}: {what}" for where, what in handbook.blocking(routes_found)]
    for where, what in routes_found:
        if what.startswith(handbook.DRIFT):
            print(f"알림: 생산공정: {where}: {what}")
    if not handbook.blocking(routes_found):
        write_json(data_out / "routes.json", routes.public(routes_book, handbook.known_laws(read_json(data_out / "laws" / "index.json", None))))
        counts["routes"] = len(routes_book["sectors"])
    # 글 속 용어 풀이: 소식, 규제, 해설서의 글에서 표시할 용어와 풀이(해설서가 풀이한 용어, 입법 절차의 용어, 용어집의 약어. 무엇을 빼는지는 sources/gloss.json)
    counts["gloss"], gloss_problems = gloss.write(data_out, bodies["terms"], read_json(data_out / "handbook.json", {}), rules, bodies["items"]["items"], guide_terms)
    problems += [f"글 속 용어 풀이: {where}: {what}" for where, what in gloss_problems]
    # 품목 한 장 보기가 품목마다 잇는 근거 조문과 해설서의 절(무엇을 이을지는 sources/item-sheet.json)
    counts["sheet"], sheet_problems = item_sheet.write(data_out)
    problems += [f"품목 한 장 보기: {where}: {what}" for where, what in sheet_problems]
    documents, diffs = derive.documents()
    # 역할별 준비 목록: 역할마다 챙길 일을 해설서의 절과 의무 일정에서 골라 놓은 것(data/prepare.json). 글의 날짜와 수가 기대는 글에 있는지도 본다
    counts["prepare"], prepare_problems = prepare.write(data_out, {rule.get("id") for rule in rules.get("regulations", [])}, documents["documents"])
    problems += [f"준비 목록: {where}: {what}" for where, what in prepare_problems]
    # 첫 신고 일정: 역할마다의 목표가 되는 신고와, 그림에 띠로 놓는 기간(data/roadmap.json). 날짜마다의 할 일은 의무 일정에서 온다
    counts["roadmap"], roadmap_found = roadmap.write(data_out)
    problems += [f"첫 신고 일정: {where}: {what}" for where, what in roadmap.blocking(roadmap_found)]
    for where, what in roadmap_found:   # 법령이 바뀌어 어긋난 근거는 알리기만 한다
        if what.startswith(roadmap.DRIFT):
            print(f"첫 신고 일정 점검: {where}: {what}")

    # 사업자 배출량 보고서 안내: 양식을 시트별로 설명하는 글, 부문별 자료 점검표, 양식의 품목 목록에서 뽑은 조회 자료(data/report/)
    counts["report"], report_stop, report_tell = report.write(data_out, term_check.load())
    problems += [f"배출량 보고서 안내: {where}: {what}" for where, what in report_stop]
    for where, what in report_tell:   # 법령이 바뀌어 어긋난 근거와 새 판은 알리기만 한다
        print(f"배출량 보고서 안내 점검: {where}: {what}")
    # 글마다의 공유용 쪽(s/<주소>.html): 링크를 보내면 그 글의 제목과 설명, 그림이 뜬다
    counts["share"], share_problems = share.write(out, bodies["items"]["items"], rules, guide, read_json("sources/sectors.json", {}).get("sectors", []), kit.get("uses", []), bodies["topics"].get("topics", []))
    problems += [f"공유용 쪽: {where}: {what}" for where, what in share_problems]
    print("규정 원문으로 이은 것:", linked)
    for where, what in unlinked:
        print(f"알림: 조문 잇기: {where}: {what}")

    counts.update({"documents": len(documents["documents"])})
    write_json(data_out / "documents.json", documents)
    for diff_path in diffs:
        source = pathlib.Path(diff_path)
        if source.exists():
            target = data_out / "diffs" / diff_path.split("originals/diffs/", 1)[1]
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
    for source, target in derive.stored_files():  # 문서 사본(원문 대장이 화면에서 보여 주고 내려받게 하는 파일)
        if pathlib.Path(source).exists():
            (out / target).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, out / target)
    config = derive.site(counts, rules, bodies["events"]["events"], bodies["items"]["items"], bodies["topics"].get("topics", []),
                         guide if counts.get("handbook") else None, kit.get("uses"))
    write_json(data_out / "site.json", config)
    # 회사 홈페이지가 받아 쓰는 자료 묶음(sources/homepage.json에서 켠 동안에만 만든다). 문제가 있으면 묶음만 빼고 알린다. 사이트는 그대로 싣는다
    counts["homepage"], homepage_told = homepage.write(data_out, bodies["items"]["items"], config)
    for where, what in homepage_told:
        print(f"알림: 홈페이지 자료 묶음: {where}: {what}")
    if feed.wanted(config):  # 구독 피드(새 소식 받아 보기를 열어 둔 동안에만 만든다)
        (out / "feed.xml").write_text(feed.news(bodies["items"]["items"], bodies["topics"].get("topics", []), config["url"], config["builtAt"]), encoding="utf-8")
        (out / "rules.xml").write_text(feed.rules(rules, config["url"], config["builtAt"]), encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    # 화면 모듈과 꾸밈 파일을 하나씩으로 묶는다(처음 여는 사람의 첫 화면이 빨리 뜬다). 모듈을 묶지 못하면 나뉜 모듈을 한꺼번에 받게 하는 줄을 넣는다.
    # 둘 다 하지 못해도 사이트는 그대로 돌아가므로 알리기만 한다
    bundled, told = bundle.run(out)
    print("\n".join(told))
    if not bundled:
        preloaded, why = preload.inject(out)
        print(f"알림: 화면 모듈 미리 받기: {why}" if why else f"한꺼번에 받게 한 화면 모듈: {preloaded}")

    for path in data_out.rglob("*.json"):  # 만든 파일이 모두 JSON으로 풀리는지 확인
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except Exception as error:
            problems.append(f"{path}: {error}")
    print("사이트 폴더:", out, counts)
    for problem in problems:
        print("문제:", problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
