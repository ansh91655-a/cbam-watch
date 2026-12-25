"""CBAM 규정의 통합본, 하류제품 확대 개정안의 세 기관 문서, 심의 중인 관련 제안의 본문을 온전히 받아 둔다.

품목 코드 조회(부속서의 품목 목록)와 기관별 입장 비교의 근거로 쓴다. 다른 단계와 달리 글을 줄이지 않고 모두 남긴다.
- EU 출판국 자료 창구: CBAM 규정 통합본, 집행위 제안(본문과 부속서). 한 문서에 파일이 여럿이면 모두 받는다.
- EU 이사회 문서 등록부: 이사회 일반적 접근의 본문(PDF, pypdf가 필요하다).
- 유럽의회: 본회의가 채택한 문서.
- 유럽의회 입법 관측소: 지켜보는 입법 절차마다, 문서별 요약.
"""
import io
import re
import time

from tools.archive import fourcolumn, marked
from tools.archive.store import save_index, save_text
from tools.cn import versions
from tools.common.htmltext import decode, parse, squeeze
from tools.common.jsonio import read_json
from tools.common.net import fetch, header

CELLAR = "http://publications.europa.eu/resource/celex/{celex}"
ACCEPT = {"Accept": "application/xhtml+xml, text/html;q=0.9", "Accept-Language": "eng"}
COUNCIL = "https://data.consilium.europa.eu/doc/document/{code}/en/pdf"
PARLIAMENT = "https://www.europarl.europa.eu/doceo/document/{code}_EN.html"
RELATED = "collected/archive/eur-lex-related.json"
STORED = "collected/archive/eu-fulltext.json"
# (이름, 종류, 번호, 받은 글에 꼭 있어야 하는 말). 통합본의 번호는 돌릴 때 가장 새 판으로 바꿔 넣는다(targets).
TARGETS = [
    ("cbam-consolidated", "celex", versions.FIRST, "ANNEX I"),
    ("downstream-commission", "celex", "52025PC0989", "2023/956"),
    ("downstream-council", "council", "ST-10423-2026-INIT", "2023/956"),
    # 기관 간 협상에서 합의한 최종 타협안(2026년 12월 9일 상주대표회의가 승인한 글). 공식 채택 전의 글이므로 법률·언어 검토에서 글자가 바뀔 수 있다.
    # 지운 말에 가운데 줄을 그어 둔 글이라 지운 글자를 빼고 읽는다(tools/archive/marked.py).
    ("downstream-compromise", "marked", "ST-16912-2026-INIT", "2023/956"),
    ("downstream-parliament", "parliament", "TA-10-2026-0276", "2023/956"),
    # 기관 간 협상에 쓰는 대조 문서(집행위 제안, 유럽의회 수정안, 이사회 안을 나란히 실은 것). 이사회 문서 등록부에 공개되어 있다.
    # 유럽의회 누리집은 자동 실행에 문서를 내주지 않아, 유럽의회가 채택한 수정안의 문안은 이 문서에서 확인한다.
    # 칸이 섞이지 않게 낱말의 자리로 칸을 가려 받는다(tools/archive/fourcolumn.py).
    ("downstream-fourcolumn", "fourcolumn", "WK-14239-2026-INIT", "2025/0419"),
    # 심의 중인 다른 제안의 본문과 부속서. 법령 데이터베이스 단계가 받아 둔 글은 긴 문단이 잘려 있어, 조문의 수치를 근거로 쓰려면 온전한 글이 필요하다.
    ("ets-review-commission", "celex", "52026PC0616", "2003/87/EC"),
    ("tdf-commission", "celex", "52025PC0990", "Decarbonisation Fund"),
    # EU 배출권거래제 지침의 통합본. CBAM 대상 부문의 무상할당을 줄이는 비율(CBAM 계수)의 현행 값을 개정안과 견주는 근거로 쓴다.
    ("ets-directive-consolidated", "celex", "02003L0087-20240301", "CBAM factor"),
]
# 유럽의회 입법 관측소가 절차의 문서마다 붙인 요약(집행위 제안, 위원회 보고서, 본회의 채택 문서).
# 규제 분석 글에서 기관별 입장을 적을 때 근거로 쓴다. (이름, 절차 번호, 받은 글에 꼭 있어야 하는 말)
SUMMARIES = [
    ("downstream-oeil-summary", "2025/0419(COD)", "CBAM"),
    ("simplification-oeil-summary", "2025/0039(COD)", "CBAM"),
    ("tdf-oeil-summary", "2025/0418(COD)", "Decarbonisation"),
    ("ets-review-oeil-summary", "2026/0212(COD)", "Emissions Trading"),
    ("ets-benchmarks-oeil-summary", "2026/0211(COD)", "benchmark"),
    ("own-resources-oeil-summary", "2025/0574(CNS)", "own resources"),
]
TARGETS += [(name, "oeil", reference, must) for name, reference, must in SUMMARIES]
OEIL = "https://oeil.europarl.europa.eu/oeil/en/procedure-file?reference={reference}"
OEIL_SUMMARY = "https://oeil.europarl.europa.eu/oeil/en/document-summary?id={number}"
SUMMARY_LINK = re.compile(r"document-summary\?id=(\d+)")
CHOICE = re.compile(r"/resource/cellar/[0-9a-f\-]+\.\d+\.\d+/DOC_(\d+)$")


def _lines(body, headers, address):
    _, lines, _ = parse(decode(body, header(headers, "Content-Type")), address)
    return lines


def celex_pages(celex):
    """[(파일 이름 꼬리, 주소, HTML 글)]과 사유. 파일이 여럿이면(본문과 부속서) 차례대로 모두 받는다."""
    return resource_pages(CELLAR.format(celex=celex))


def resource_pages(address):
    """EU 출판국 자료 창구의 문서 주소 하나에서 [(파일 이름 꼬리, 주소, HTML 글)]과 사유를 받는다.

    CELEX 번호가 없는 문서(관보에 실리기 전의 법령 글)는 다른 번호의 주소로 받으므로(tools/archive/pending.py) 주소를 그대로 받는다.
    """
    status, headers, body, error = fetch(address, timeout=240, retries=1, headers=ACCEPT)
    time.sleep(1)
    if status == 200 and body:
        return [("", address, decode(body, header(headers, "Content-Type")))], ""
    if status != 300 or not body:
        return [], f"응답 {status} {error[:60]}".strip()
    links, _, _ = parse(decode(body, header(headers, "Content-Type")), address)
    choices = sorted({url for url, _ in links if CHOICE.search(url)}, key=lambda url: int(CHOICE.search(url).group(1)))
    pages = []
    for choice in choices[:8]:
        status, headers, body, error = fetch(choice, timeout=240, retries=1, headers=ACCEPT)
        time.sleep(1)
        if status == 200 and body:
            pages.append((f"-DOC_{CHOICE.search(choice).group(1)}", choice, decode(body, header(headers, "Content-Type"))))
    return pages, "" if pages else "고를 파일을 받지 못함"


def celex_parts(celex):
    """[(파일 이름 꼬리, 주소, 줄 목록)]과 사유. celex_pages가 받은 글을 줄로 편 것이다."""
    pages, why = celex_pages(celex)
    return [(tail, address, parse(html, address)[1]) for tail, address, html in pages], why


def council_parts(code):
    from pypdf import PdfReader  # 워크플로에서 따로 설치한다
    address = COUNCIL.format(code=code)
    status, _, body, error = fetch(address, timeout=180, retries=1)
    if status != 200 or not body.startswith(b"%PDF"):
        return [], f"응답 {status} {error[:60]}".strip()
    lines = []
    for number, page in enumerate(PdfReader(io.BytesIO(body)).pages, start=1):
        lines.append(f"[쪽 {number}]")
        lines += [squeeze(line) for line in (page.extract_text() or "").splitlines() if squeeze(line)]
    return [("", address, lines)], ""


def marked_lines(code, body):
    """고친 곳을 표시해 둔 이사회 문서의 줄들. 지운 말은 빠져 있다. 지운 글자를 하나도 찾지 못하면 빈 목록(읽는 법이 맞지 않는 문서다)."""
    pages, dropped = marked.read_pdf(body)
    if not dropped:
        return []
    lines = [f"[문서] {code}", "[읽는 법] 가운데 줄을 그어 지운 말은 빼고 적었다. 넣은 말(원문의 굵은 기울임)은 구별하지 않았다.", ""]
    for number, found in enumerate(pages, start=1):
        lines += [f"[쪽 {number}]"] + found
    return lines


def marked_parts(code):
    address = COUNCIL.format(code=code)
    status, _, body, error = fetch(address, timeout=180, retries=1)
    if status != 200 or not body.startswith(b"%PDF"):
        return [], f"응답 {status} {error[:60]}".strip()
    lines = marked_lines(code, body)
    return ([("", address, lines)], "") if lines else ([], "지운 글자를 찾지 못함")


def fourcolumn_parts(code):
    address = COUNCIL.format(code=code)
    status, _, body, error = fetch(address, timeout=180, retries=1)
    if status != 200 or not body.startswith(b"%PDF"):
        return [], f"응답 {status} {error[:60]}".strip()
    rows = fourcolumn.read_pdf(body)
    if len(rows) < 50 or not any("의회" in row["cells"] for row in rows):
        return [], f"네 칸 표로 읽히지 않음(행 {len(rows)}개)"
    head = [f"[문서] {code} 2025/0419(COD)", "[읽는 법] 행마다 [집행위], [의회], [이사회], [합의안] 칸을 한 줄씩 적었다. '더함'은 집행위 제안에 없던 말, '지움'은 집행위 제안에서 뺀 말이다.", ""]
    return [("", address, head + fourcolumn.text_lines(rows))], ""


def parliament_parts(code):
    address = PARLIAMENT.format(code=code)
    status, headers, body, error = fetch(address, timeout=180, retries=1)
    if status != 200 or not body:
        return [], f"응답 {status} {error[:60]}".strip()
    return [("", address, _lines(body, headers, address))], ""


def oeil_parts(reference):
    address = OEIL.format(reference=reference)
    status, headers, body, error = fetch(address, timeout=120, retries=1)
    time.sleep(1)
    if status != 200 or not body:
        return [], f"응답 {status} {error[:60]}".strip()
    numbers = list(dict.fromkeys(SUMMARY_LINK.findall(decode(body, header(headers, "Content-Type")))))
    parts = []
    for number in numbers[:10]:
        page = OEIL_SUMMARY.format(number=number)
        status, headers, body, error = fetch(page, timeout=120, retries=1)
        time.sleep(1)
        if status == 200 and body:
            parts.append((f"-{number}", page, _lines(body, headers, page)))
    return parts, "" if parts else "요약 링크를 찾지 못함"


def targets():
    """받을 문서의 목록. CBAM 규정 통합본은 법령 데이터베이스 기록에 보이는 가장 새 판을 받는다.

    새 통합본이 나왔을 때 품목 목록까지 다시 만드는 일은 날마다의 수집이 돌리는 tools.cn.refresh가 한다.
    """
    newest = versions.newer_consolidated(versions.FIRST, read_json(RELATED, {}).get("entries", [])) or versions.FIRST
    return [(name, kind, newest if name == "cbam-consolidated" else code, must) for name, kind, code, must in TARGETS]


def _keep_before(name, code):
    """받아 둔 통합본이 이번에 받는 판과 다른 판이면 앞선 판으로 남긴다."""
    from tools.archive import earlier  # 이 모듈을 earlier가 들이므로 여기서 들인다
    stored = next((row for row in (read_json(STORED, {}) or {}).get("entries", []) if row.get("name") == name), None)
    if stored and stored.get("code") and stored["code"] != code:
        earlier.keep(versions.ACT, stored["code"], stored.get("textPath", ""))


READERS = {"celex": celex_parts, "council": council_parts, "marked": marked_parts, "fourcolumn": fourcolumn_parts, "parliament": parliament_parts, "oeil": oeil_parts}


def crawl():
    entries, failures = [], []
    wanted = targets()
    for name, kind, code, must in wanted:
        try:
            parts, why = READERS[kind](code)
        except Exception as problem:
            parts, why = [], f"{type(problem).__name__}: {problem}"[:160]
        if not why and not any(must in line for _, _, lines in parts for line in lines):
            why = f"받은 글에 '{must}'가 없음(다른 문서일 수 있음)"
        if why:
            failures.append(f"{name} {code}: {why}")
            continue
        if name == "cbam-consolidated":  # 새 판으로 덮어쓰기 전에 받아 둔 판을 앞선 판으로 남긴다(개정 대조가 견줄 글)
            _keep_before(name, code)
        for tail, address, lines in parts:
            path = save_text(f"eu-fulltext/{name}{tail}.txt", [f"[주소] {address}", ""] + lines)
            entries.append({"name": f"{name}{tail}", "code": code, "url": address, "lines": len(lines), "textPath": path})
    save_index("eu-fulltext", entries, {"targets": len(wanted), "failures": failures})
    return {"stored": len(entries), "failures": failures}
