"""기업 활용 자료: 소식 가운데 국내 기업이 바로 쓸 수 있는 것(지원사업, 교육, 매뉴얼, 서식 따위)을 골라 묶음을 붙인다.

묶음과 규칙은 data/toolkit.json에 있다. 소식에 use가 적혀 있으면 그 값을 쓰고, 없으면 규칙을 차례대로 견준다(규칙은 sources에 적은 출처에만 쓴다).
화면(site/js/toolkit)은 여기서 붙인 값만 본다.
  use     묶음의 코드. 붙지 않은 소식은 기업 활용 자료가 아니다
  series  이어 나오는 자료의 이름. 같은 이름의 자료는 가장 새것만 앞에 두고 나머지는 '이전 판'으로 접는다
  until   신청 마감일이나 행사 날(YYYY-MM-DD). 원문에 적힌 날만 적는다. untilNote는 날짜가 아닌 마감("예산 소진 시까지")
  origin  자료를 낸 곳(국내, EU, 영국). 출처의 코드로 정한다(toolkit.json의 origins)
  maker   낸 곳의 짧은 이름(toolkit.json의 makers). 없으면 화면이 출처의 이름을 쓴다
  name    자료의 이름. 제목이 소식의 문장이거나 길 때 이 화면에서만 쓴다
  about   이름 아래에 적는 한 줄 설명. 원문이나 공식 보도자료로 확인한 사실만 적는다(없으면 화면이 요약의 앞 문장을 쓴다)
  guide   이 사이트에 그 자료를 설명하는 메뉴가 있을 때의 링크: {"href": "#report", "text": "시트별 작성 안내"}
  rank    먼저 놓을 자료의 차례(toolkit.json의 first에 적은 차례)
  past    참이면 지난 자료로 접는다(모집이 끝난 공고, 전환기간 자료)
  aside   참이면 소식 목록에는 싣지 않고 기업 활용 자료에만 싣는다(제목이 곧 내용인 한 줄 소식과 월간 동향)
쓰는 법: python -m tools.publish.toolkit   (묶음마다의 수와, 규칙이 고르지 못한 한 줄 소식을 보여 준다)
"""
import pathlib
import re
import sys

from tools.common.jsonio import read_json

SOURCE = "data/toolkit.json"
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PHOTOS = pathlib.Path("site/assets/photos")
GUIDE = re.compile(r"^#[a-z]+(-[\w.-]+)?$")   # 이 사이트의 메뉴
FIELDS = ("use", "series", "until", "untilNote", "name", "about")  # 초안에 적을 수 있는 값(tools/publish/add_items.py가 게시할 때 본다)
ALWAYS_ASIDE = {"monthly"}  # 요약이 있어도 소식 목록에는 싣지 않는 묶음(달마다 같은 제목이 이어진다)


def load(path=SOURCE):
    return read_json(path, None) or {}


def _match(rows, title):
    return next((row for row in rows if re.search(row["match"], title)), None)


def use_of(item, book):
    """그 소식이 드는 묶음의 코드. 들지 않으면 빈 글."""
    if "use" in item:
        return str(item["use"] or "")
    if item.get("sourceCode") not in set(book.get("sources", [])):
        return ""
    found = _match(book.get("rules", []), str(item.get("title", "")))
    return found["use"] if found else ""


def series_of(item, book):
    """이어 나오는 자료의 이름. 적혀 있지 않으면 제목으로 찾는다."""
    if "series" in item:
        return str(item["series"] or "")
    found = _match(book.get("series", []), str(item.get("title", "")))
    return found["code"] if found else ""


def _named(rows, item, other):
    """출처의 코드가 codes에 적은 앞부분으로 시작하는 첫 줄의 이름."""
    code = str(item.get("sourceCode", ""))
    return next((row["name"] for row in rows if code.startswith(tuple(row["codes"]))), other)


def origin_of(item, book):
    """자료를 낸 곳. 적어 둔 곳이 아니면 국내다."""
    return _named(book.get("origins", []), item, "국내")


def maker_of(item, book):
    """낸 곳의 짧은 이름. 적어 두지 않은 출처이면 빈 글."""
    return _named(book.get("makers", []), item, "")


def aside(item, use):
    """소식 목록에서 빼고 기업 활용 자료에만 실을 것인가."""
    return bool(use) and not item.get("withdrawn") and (bool(item.get("brief")) or use in ALWAYS_ASIDE)


def attach(items, book):
    """소식마다 use, series, aside, rank를 붙인 새 목록. 기업 활용 자료가 아닌 소식은 그대로 둔다."""
    rank = {name: at + 1 for at, name in enumerate(book.get("first", []))}
    rows = []
    for item in items:
        use = use_of(item, book)
        bare = {key: value for key, value in item.items() if key not in ("use", "series")}
        if not use or item.get("withdrawn"):
            rows.append(bare)
            continue
        extra = {"use": use, "origin": origin_of(item, book)}
        if maker_of(item, book):
            extra["maker"] = maker_of(item, book)
        if series_of(item, book):
            extra["series"] = series_of(item, book)
        if aside(item, use):
            extra["aside"] = True
        if item["id"] in rank:
            extra["rank"] = rank[item["id"]]
        rows.append({**bare, **extra})
    return rows


def public(book):
    """사이트에 싣는 꼴: 묶음, 상담 창구, 업무 순서."""
    return {"uses": book.get("uses", []), "contacts": book.get("contacts", []), "path": book.get("path", [])}


def path_problems(path, known=frozenset()):
    """업무 순서(path)의 꼴: 단계마다 이름, 설명, 사진과, 이 사이트의 메뉴(href)나 게시한 자료(item)를 가리키는 링크."""
    found = []
    for step in path:
        where = f"path.{step.get('code')}"
        if not all(step.get(key) for key in ("code", "name", "about", "photo", "links")):
            found.append((where, "빈 값"))
        elif not (PHOTOS / f"{step['photo']}-card.webp").is_file():
            found.append((where, f"없는 사진: {step['photo']}"))
        for link in step.get("links", []):
            if not 0 < len(str(link.get("text", ""))) <= 24 or ("href" in link) == ("item" in link):
                found.append((where, f"링크의 꼴: {link}"))
            elif "href" in link and not GUIDE.match(str(link["href"])):
                found.append((where, f"이 사이트의 메뉴가 아님: {link['href']}"))
            elif known and "item" in link and link["item"] not in known:
                found.append((where, f"없는 소식: {link['item']}"))
    return found


def item_problems(item, codes):
    """소식 하나에 적힌 use, until, untilNote의 꼴을 본다."""
    found = []
    if item.get("use") and item["use"] not in codes:
        found.append(f"use가 묶음에 없음: {item['use']}")
    if item.get("until") and not DATE.match(str(item["until"])):
        found.append(f"until의 꼴: {item['until']}")
    if len(str(item.get("untilNote", ""))) > 24:
        found.append("untilNote가 24자를 넘음")
    for key, most in (("about", 120), ("name", 60)):
        if len(str(item.get(key, ""))) > most:
            found.append(f"{key}이 {most}자를 넘음")
    guide = item.get("guide")
    if guide is not None and not (isinstance(guide, dict) and GUIDE.match(str(guide.get("href", ""))) and 0 < len(str(guide.get("text", ""))) <= 24):
        found.append(f"guide의 꼴: {guide}")
    return found


def problems(book, items=()):
    """[(자리, 까닭)]. 묶음, 규칙, 상담 창구의 꼴과, 소식에 적힌 값."""
    found = []
    codes = [use.get("code") for use in book.get("uses", [])]
    if not codes or len(codes) != len(set(codes)):
        found.append(("uses", "묶음이 없거나 코드가 겹침"))
    for use in book.get("uses", []):
        if not (use.get("code") and use.get("name") and use.get("about")):
            found.append(("uses", f"빈 값: {use}"))
    for part in ("rules", "series"):
        for row in book.get(part, []):
            try:
                re.compile(row["match"])
            except (KeyError, re.error) as error:
                found.append((part, f"{row}: {error}"))
    found += [("rules", f"묶음에 없는 코드: {row.get('use')}") for row in book.get("rules", []) if row.get("use") not in codes]
    for row in book.get("contacts", []):
        if not (row.get("name") and row.get("org") and row.get("about") and str(row.get("link", "")).startswith("https://") and DATE.match(str(row.get("checkedAt", "")))):
            found.append(("contacts", f"빈 값이나 주소의 꼴: {row.get('name')}"))
        if row.get("phone") and not re.fullmatch(r"[\d-]{8,13}", row["phone"]):
            found.append(("contacts", f"전화번호의 꼴: {row['phone']}"))
    known = {item.get("id") for item in items}
    found += [("first", f"없는 소식: {name}") for name in book.get("first", []) if known and name not in known]
    found += path_problems(book.get("path", []), known)
    for item in items:
        found += [(item.get("id", ""), what) for what in item_problems(item, codes)]
    return found


def main():
    book, items = load(), read_json("data/items.json", {"items": []})["items"]
    rows = attach(items, book)
    for use in book.get("uses", []):
        mine = [row for row in rows if row.get("use") == use["code"]]
        print(f"{use['name']}: {len(mine)}건 (소식 목록에서 뺀 것 {sum(1 for row in mine if row.get('aside'))}건)")
    for row in rows:
        if row.get("brief") and not row.get("use") and row.get("sourceCode") in set(book.get("sources", [])):
            print("묶음 없음:", row["id"], row["title"])
    bad = problems(book, items)
    for where, what in bad:
        print("문제:", where, what)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
