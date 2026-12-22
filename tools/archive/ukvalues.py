"""영국 CBAM의 요율과 기본값 표를 영국 정부 누리집(GOV.UK)에서 그대로 받아 둔다. 비용 추정(영국)이 이 자료로 계산한다.

GOV.UK의 내용 자료(JSON)에서 문서의 본문 HTML을 읽어 collected/archive/pages/uk-values/에 둘씩 쓴다:
<이름>.html은 표를 읽는 프로그램(tools/ukcalc)이 쓰고, <이름>.txt는 사람이 찾아보고 근거를 대조할 때 쓴다.
간행물(publication)은 겉장만 날마다 읽고, 겉장의 고친 시각이 달라졌을 때에만 그 안의 문서들을 다시 읽는다.
고시의 겉장은 그 글도 cover-notice로 받아 둔다. 고시가 초안인지, 언제부터 효력이 있는지는 겉장에만 적혀 있다.
문서를 읽지 못한 날에는 앞서 받아 둔 것을 그대로 두고, 까닭을 report의 failures에 적는다.
"""
import html
import re

from tools.archive import govuk
from tools.archive.store import ROOT, save_text
from tools.common.htmltext import parse
from tools.common.jsonio import read_json, stamp, write_json

SITE = "https://www.gov.uk"
INDEX = "uk-values.json"
FOLDER = "uk-values"
# 문서 하나로 된 것: 이름, 경로
SINGLE = [("rates", "/guidance/rates-for-the-carbon-border-adjustment-mechanism-cbam"),
          ("relief", "/guidance/work-out-your-carbon-price-relief"),
          ("intensity", "/guidance/getting-the-emissions-intensity-when-importing-carbon-border-adjustment-mechanism-cbam-goods")]
# 안에 문서(HTML 첨부)가 여럿 든 간행물: 이름 앞에 붙일 말, 경로
BOOKS = [("defaults", "/government/publications/check-the-default-values-for-the-carbon-border-adjustment-mechanism-cbam"),
         ("goods", "/government/publications/check-which-goods-are-in-scope-of-carbon-border-adjustment-mechanism-cbam"),
         ("example", "/government/publications/illustrative-cbam-rates-and-worked-example-for-carbon-border-adjustment-mechanism-cbam"),
         ("schemes", "/government/publications/uk-cbam-current-qualifying-carbon-pricing-schemes"),
         ("exchange", "/government/publications/currency-exchange-rates-when-claiming-carbon-price-relief-on-carbon-border-adjustment-mechanism-cbam-goods"),
         ("notice", "/government/publications/carbon-border-adjustment-mechanism-force-of-law-notice-and-reference-document"),
         ("policy", "/government/publications/carbon-border-adjustment-mechanism-cbam-policy-summary")]
COVERED = ("notice",)  # 겉장의 글도 받아 둘 간행물
SHORT = 200  # 본문이 이보다 짧으면 받지 못한 것으로 본다


def updated(document):
    """문서를 마지막으로 고친 시각(공개된 것)"""
    return str(document.get("public_updated_at") or document.get("updated_at") or "")


def attachments(document):
    """간행물 안의 HTML 문서들의 경로. 겉장에 적힌 차례 그대로, 겹치지 않게."""
    found = []
    for row in (document.get("details") or {}).get("attachments") or []:
        path = str(row.get("url") or "")
        if row.get("attachment_type") == "html" and path.startswith("/government/"):
            found.append(path)
    for row in (document.get("links") or {}).get("children") or []:
        if row.get("document_type") == "html_publication" and row.get("base_path"):
            found.append(row["base_path"])
    return list(dict.fromkeys(found))


def name_of(prefix, path):
    """저장할 이름: 간행물의 이름 뒤에 문서 주소의 마지막 조각을 붙인다."""
    tail = re.sub(r"[^a-z0-9]+", "-", path.rstrip("/").rsplit("/", 1)[-1].lower()).strip("-")
    return f"{prefix}-{tail[:80].strip('-')}"


def with_lead(cover):
    """겉장의 소개 글(description)을 본문 앞에 붙인 문서. 소개 글은 본문 HTML에 들어 있지 않다."""
    details = cover.get("details") or {}
    return {**cover, "details": {**details, "body": f"<p>{html.escape(str(cover.get('description') or ''))}</p>\n{details.get('body') or ''}"}}


def store(name, path, document):
    """문서 하나를 두 파일로 쓰고 목록에 넣을 기록을 돌려준다. 본문이 없으면 None."""
    body = str((document.get("details") or {}).get("body") or "")
    if len(body) < SHORT:
        return None
    url = SITE + path
    _, lines, _ = parse(body, url)
    save_text(f"{FOLDER}/{name}.html", [body.strip()])
    text = save_text(f"{FOLDER}/{name}.txt", [f"[주소] {url}", f"[제목] {document.get('title', '')}", f"[고친 시각] {updated(document)}", ""] + lines)
    return {"name": name, "url": url, "title": document.get("title", ""), "updated": updated(document),
            "firstPublished": str(document.get("first_published_at") or "")[:10], "textPath": text, "htmlPath": text[:-4] + ".html"}


def _stored(old):
    """받아 둔 문서의 기록: {이름: 기록}. 파일이 없어진 것은 뺀다(다시 받게)."""
    return {row["name"]: row for row in old.get("pages", []) if (ROOT.parent.parent / row["htmlPath"]).is_file()}


def crawl():
    old = read_json(ROOT / INDEX, {}) or {}
    pages, books, failures, reread = _stored(old), dict(old.get("books", {})), [], []

    def take(name, path, document=None):
        if document is None:
            document, error = govuk._read(path)
            if document is None:
                failures.append(f"{path} ({error})")
                return False
        before = pages.get(name)
        if before and before["updated"] == updated(document) and before["url"] == SITE + path:
            return True
        row = store(name, path, document)
        if row is None:
            failures.append(f"{path} (본문이 없음)")
            return False
        pages[name] = row
        reread.append(name)
        return True

    for name, path in SINGLE:
        take(name, path)
    for prefix, path in BOOKS:
        cover, error = govuk._read(path)
        if cover is None:
            failures.append(f"{path} ({error})")
            continue
        if prefix in COVERED:
            take(f"cover-{prefix}", path, with_lead(cover))
        inside = {name_of(prefix, child): child for child in attachments(cover)}
        have = {name for name in pages if name.startswith(prefix + "-")}
        if books.get(prefix) == updated(cover) and set(inside) == have:
            continue
        if all([take(name, child) for name, child in inside.items()]):  # 하나라도 읽지 못하면 겉장의 시각을 적지 않아 다음 날 다시 읽는다
            books[prefix] = updated(cover)
        for gone in have - set(inside):  # 간행물에서 빠진 문서는 목록에서 뺀다(파일은 저장소의 기록에 남는다)
            pages.pop(gone)
    body = {"source": FOLDER, "books": books, "pages": [pages[name] for name in sorted(pages)], "failures": failures}
    if any(old.get(key) != body[key] for key in body):
        write_json(ROOT / INDEX, {**body, "fetchedAt": stamp()})
    return {"pages": len(pages), "reread": reread, "failures": failures}
