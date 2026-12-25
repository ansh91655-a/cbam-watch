"""EU 공식 질의응답 찾기(#qa): EU 집행위원회가 낸 질의응답 문서(규정 원문의 'qa')의 질문마다 한 문장의 답과, 어느 역할과 부문의 질문인지를 붙인 것.

원본은 data/qa.json이다. 질문과 답의 전문은 규정 원문의 것을 그대로 쓰고, 여기에는 줄인 답만 적는다.
- roles: 찾는 사람의 역할(차례대로): key, name(표의 머리에 적는 이름), about(그 역할의 설명)
- sectors: 부문의 key와 이름(부문별 정보 화면과 같은 key)
- names: 문서의 장 번호마다 화면에 적는 짧은 이름. 없으면 문서의 국문 제목을 쓴다
- first: 아무것도 고르지 않았을 때 보여 줄 질문(번호)
- items: 질문마다
  sec      질문의 번호("4-12"). 규정 원문의 조각 sec-4-12
  of       그 답의 영문을 줄여 적은 값(stamp). 문서가 새로 나와 답이 바뀌면 이 값이 달라진다
  short    답을 줄인 한두 문장. 답에 있는 사실만 적는다
  roles    그 질문이 주로 관련되는 역할. 누구에게나 관련되면 빈 목록
  sectors  한 부문에만 관련될 때 그 부문
  later    그 뒤에 나온 법령으로 달라진 점 {text, rule, basis}. rule은 규제의 id, basis는 확인한 곳(화면에는 싣지 않는다)
검사는 다음을 본다.
- 꼴: 역할, 부문, 규제의 이름이 실제로 있는지, 글이 표기 규칙(높임말, 용어집)에 맞는지, 권유나 전망의 말이 없는지
- 사실: 줄인 답에 적힌 날짜와 수가 그 질문의 답에 적혀 있는지
- 어긋남(DRIFT): 문서가 새로 나와 답의 영문이 달라졌거나, 새 질문이 생겼거나, 있던 질문이 없어진 것. 사이트 만들기는 멈추지 않는다.
  달라진 질문은 줄인 답을 빼고 질문과 답의 전문만 싣는다.
만드는 것: 사이트의 data/qa.json(장마다의 질문, 줄인 답, 역할과 부문). 답의 전문은 화면이 규정 원문의 자료(data/laws/qa.json)에서 읽는다.

검사: python -m tools.publish.qa <만든 사이트의 data 폴더>
답을 다시 읽고 줄인 답을 고친 뒤에는 --stamp <번호…>를 붙여 그 질문의 of를 지금의 글로 고친다(번호를 적지 않으면 of가 비어 있는 것만).
"""
import hashlib
import json
import pathlib
import re
import sys

from tools.check import term_check
from tools.common.jsonio import read_json, write_json
from tools.laws import corpus
from tools.publish import analysis, prepare, regulations

SOURCE = "data/qa.json"
DRIFT = "질의응답의 글이 달라짐"
SEC = re.compile(r"^\d+-\d+$")
LIMITS = {"short": 130, "later": 130, "about": 90}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
UPDATED = re.compile(r"(\d{1,2}) (" + "|".join(MONTHS) + r") (\d{4})")


def stamp(part):
    """질문과 답의 영문을 줄여 적은 값. 띄어쓰기만 달라진 것은 같은 것으로 본다."""
    text = " ".join([str(part.get("title", "")), *[str(block[0]) for block in part.get("blocks", [])]])
    return hashlib.sha1(" ".join(text.split()).encode("utf-8")).hexdigest()[:10]


def questions(act):
    """문서의 질문: {"4-12": 조각}. 장(1단계)은 뺀다."""
    return {part["id"].removeprefix("sec-"): part for part in (act or {}).get("parts", []) if part.get("kind") == "section" and part.get("level") == 2 and part.get("blocks")}


def updated(act):
    """문서의 표지에 적힌 갱신일(YYYY-MM-DD). 찾지 못하면 빈 글."""
    cover = next((part for part in (act or {}).get("parts", []) if part.get("kind") == "cover"), {})
    for block in cover.get("blocks", []):
        hit = UPDATED.search(str(block[0]))
        if hit:
            return f"{hit[3]}-{MONTHS.index(hit[2]) + 1:02d}-{int(hit[1]):02d}"
    return ""


def _wording(where, text, limit, term_index):
    text = str(text or "")
    if not text.strip() or text != text.strip() or "\n" in text:
        return [(where, "글이 비었거나 앞뒤에 빈칸, 줄바꿈이 있음")]
    found = [(where, f"글이 김({len(text)}자, 한도 {limit}자)")] if len(text) > limit else []
    found += [(where, problem) for problem in regulations.text_problems(text, term_index)]
    if analysis.ADVICE.search(text):
        found.append((where, "권유나 전망의 말이 있음(답에 있는 사실만 적는다)"))
    return found


def _missing_facts(short, part):
    """줄인 답에 적힌 날짜와 수 가운데 그 질문의 답(국문, 영문)에 없는 것. 뒤에 붙은 말만 다른 것("10퍼센트"와 "10%")은 수가 있으면 된 것으로 본다."""
    body = " ".join([str(part.get("titleKo", "")), *[" ".join(str(text or "") for text in block[:2]) for block in part.get("blocks", [])]])
    known, plain = prepare.source_facts(body), "".join(body.split())
    lost = []
    for fact in prepare.facts(short.replace("제3국", "")):   # '제3국'의 3은 수가 아니다
        if fact in known:
            continue
        number = re.match(r"\d[\d,.]*\d|\d", fact)[0] if fact[0].isdigit() else ""
        dated = "년" in fact or "월" in fact
        if number and not dated and (re.search(rf"(?<![\d.,]){re.escape(number)}(?![\d,]*\d)", plain) or number == "0" and "zero" in plain):
            continue
        lost.append(fact)
    return lost


def stored():
    """받아 둔 문서의 영문만 담은 조각들. 사이트를 만들지 않고 어긋남을 볼 때 쓴다(상태 점검). 문서가 없으면 None."""
    act = next((entry for entry in corpus.documents() if entry["id"] == "qa"), None)
    return {"parts": [{**part, "blocks": [[text, ""] for text in part["blocks"]]} for part in corpus.read(act)]} if act else None


def drifted(body, act):
    """문서가 새로 나와 달라진 것만: [(자리, 문제)]. 줄인 답이 빠진 질문, 새 질문, 없어진 질문이다."""
    return [row for row in problems(body, act) if row[1].startswith(DRIFT)]


def problems(body, act=None, rules=None, term_index=None):
    """[(자리, 문제)]. act는 규정 원문의 질의응답(없으면 꼴만 본다), rules는 규제의 id 묶음."""
    if not isinstance(body, dict) or not isinstance(body.get("items"), list):
        return [("질의응답", f"{SOURCE}을 읽지 못함")]
    term_index = term_index or term_check.load()
    found, seen = [], set()
    roles, sectors = [{one.get("key") for one in body.get(name, [])} for name in ("roles", "sectors")]
    for role in body.get("roles", []):
        found += _wording(f"역할 {role.get('key')}", role.get("about"), LIMITS["about"], term_index)
    asked = questions(act)
    for item in body["items"]:
        sec = str(item.get("sec", ""))
        where = f"질문 {sec.replace('-', '.')}"
        if not SEC.match(sec) or sec in seen:
            found.append((where, "번호가 없거나 겹침"))
            continue
        seen.add(sec)
        for key, known in (("roles", roles), ("sectors", sectors)):
            values = item.get(key)
            if not isinstance(values, list) or len(set(values)) != len(values) or not set(values) <= known:
                found.append((where, f"{key}가 목록에 없는 것임: {values}"))
        found += _wording(where, item.get("short"), LIMITS["short"], term_index)
        later = item.get("later")
        if later is not None:
            found += _wording(f"{where} 이후", later.get("text"), LIMITS["later"], term_index)
            if rules is not None and later.get("rule") not in rules:
                found.append((where, f"없는 규제: {later.get('rule')}"))
            if not str(later.get("basis", "")).strip():
                found.append((where, "이후 바뀐 내용을 확인한 곳(basis)이 없음"))
        if not act:
            continue
        part = asked.get(sec)
        if part is None:
            found.append((where, f"{DRIFT}: 문서에 없는 질문"))
        elif item.get("of") != stamp(part):
            found.append((where, f"{DRIFT}: 줄인 답을 다시 확인할 때까지 싣지 않음"))
        else:
            lost = _missing_facts(item.get("short", ""), part)
            if lost:
                found.append((where, f"답에 없는 날짜나 수: {', '.join(lost)}"))
    found += [("먼저 볼 질문", f"목록에 없는 번호: {sec}") for sec in body.get("first", []) if sec not in seen]
    found += [(f"질문 {sec.replace('-', '.')}", f"{DRIFT}: 줄인 답이 없는 새 질문") for sec in asked if sec not in seen]
    return found


def blocking(found):
    """사이트 만들기를 멈출 문제. 문서가 새로 나와 어긋난 것은 알리기만 한다."""
    return [row for row in found if not row[1].startswith(DRIFT)]


def public(body, act, rules=None):
    """사이트에 싣는 모양: 장마다의 질문. rules는 {규제의 id: 이름}."""
    held = {item["sec"]: item for item in body["items"]}
    sections = []
    for part in act["parts"]:
        if part.get("kind") == "section" and part.get("level") == 1:
            sections.append({"no": part["label"], "key": f"s{part['label']}", "name": body.get("names", {}).get(part["label"], part.get("titleKo") or part["title"]), "items": []})
        sec = part["id"].removeprefix("sec-")
        if part.get("level") != 2 or not part.get("blocks") or not sections:
            continue
        item = held.get(sec, {})
        fresh = item.get("of") == stamp(part)
        row = {"id": sec, "no": part["label"], "q": part.get("titleKo") or part["title"], "en": part["title"], "roles": item.get("roles", []), "sectors": item.get("sectors", [])}
        if fresh:
            row["short"] = item["short"]
            later = item.get("later")
            if later:
                row["later"] = {"text": later["text"], "href": f"#rules-{later['rule']}", "name": (rules or {}).get(later["rule"], "관련 규제")}
        sections[-1]["items"].append(row)
    sections = [section for section in sections if section["items"]]
    return {"updated": updated(act), "size": sum(len(section["items"]) for section in sections), "roles": body["roles"], "sectors": body["sectors"], "first": body.get("first", []), "sections": sections}


def write(data_out, rules):
    """사이트의 data/qa.json을 쓰고 (질문의 수, 문제)를 돌려준다. 규정 원문이 먼저 만들어져 있어야 한다. rules는 {규제의 id: 이름}."""
    data_out = pathlib.Path(data_out)
    body, act = read_json(SOURCE, None), read_json(data_out / "laws" / "qa.json", None)
    if not act:
        return 0, [("질의응답", "규정 원문에 질의응답 문서가 없음")]
    found = problems(body, act, set(rules))
    if blocking(found):
        return 0, found
    made = public(body, act, rules)
    write_json(data_out / "qa.json", made)
    return made["size"], found


def restamp(body, act, picked=()):
    """질문마다의 of를 지금의 글로 고친다. picked가 없으면 비어 있는 것만. 고친 번호의 목록을 돌려준다."""
    asked, done = questions(act), []
    for item in body["items"]:
        part = asked.get(item["sec"])
        if part and (item["sec"] in picked if picked else not item.get("of")):
            item["of"] = stamp(part)
            done.append(item["sec"])
    return done


def save(body):
    """원본을 질문마다 한 줄로 적는다(고친 곳이 비교에서 바로 보이게)."""
    head = {key: value for key, value in body.items() if key != "items"}
    lines = json.dumps(head, ensure_ascii=False, indent=1)[:-2]
    rows = ",\n".join("  " + json.dumps(item, ensure_ascii=False) for item in body["items"])
    pathlib.Path(SOURCE).write_text(f'{lines},\n "items": [\n{rows}\n ]\n}}\n', encoding="utf-8")


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    folder, options = pathlib.Path(argv[0]), argv[1:]
    body, act = read_json(SOURCE, None), read_json(folder / "laws" / "qa.json", None)
    if options[:1] == ["--stamp"]:
        done = restamp(body, act, [sec.replace(".", "-") for sec in options[1:]])
        save(body)
        print(f"of를 고친 질문 {len(done)}개: {', '.join(done)}")
    rules = {rule["id"] for rule in (read_json(folder / "regulations.json", {}) or {}).get("regulations", [])}
    found = problems(body, act, rules or None)
    for where, what in found:
        print(f"{'알림' if what.startswith(DRIFT) else '문제'}: {where}: {what}")
    print(f"질의응답: 질문 {len(body['items'])}개, 문제 {len(blocking(found))}건, 어긋남 {len(found) - len(blocking(found))}건")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
