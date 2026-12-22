"""적용 대상 품목: 2026년 재정법 부칙 16의 표(품목 코드와 제외하는 코드). 기본값 표의 품목이 모두 그 안에 있는지, 표의 품목에 기본값이 다 있는지 본다."""
import pathlib
import re

SCHEDULE = "collected/archive/pages/uk-legislation/ukpga-2026-11-schedule-16.txt"
CODE = re.compile(r"^(Except:?\s*)?(\d{2,4}(?: \d{2}){0,2})$")
HEADINGS = {"Aluminium goods": "aluminium", "Cement": "cement", "Fertilisers": "fertilisers", "Hydrogen": "hydrogen", "Iron and steel goods": "steel"}


def read(path=SCHEDULE):
    """{ 부문: { "in": [코드], "out": [코드] } }. 코드는 빈칸 없이, 앞자리(2~8자리)만 적혀 있다."""
    lines = pathlib.Path(path).read_text(encoding="utf-8").splitlines()
    start = next((at for at, line in enumerate(lines) if line == "Commodity code"), None)
    if start is None:
        return {}
    found, sector, except_ = {}, None, False
    for line in lines[start + 1:]:
        line = line.strip()
        if re.match(r"^2\s*\(1\)", line):      # 표 다음의 문단
            break
        if line in HEADINGS and HEADINGS[line] not in found:
            sector, except_ = HEADINGS[line], False
            found[sector] = {"in": [], "out": []}
            continue
        code = CODE.match(line)
        if sector and code:
            found[sector]["out" if code.group(1) or except_ else "in"].append(code.group(2).replace(" ", ""))
        else:
            except_ = line == "Except:"
    return found


def problems(goods, book=None):
    """기본값의 품목과 부칙의 표가 맞지 않는 곳"""
    book = read() if book is None else book
    if set(book) != set(HEADINGS.values()):
        return [f"부칙 16의 표를 읽지 못함(부문 {sorted(book)})"]
    found = []
    for code, good in goods.items():
        scope = book[good["sector"]]
        inside = any(code.startswith(head) for head in scope["in"])
        if not inside or any(code.startswith(head) for head in scope["out"]):
            found.append(f"부칙 16의 {good['sector']} 품목이 아님: {code}")
    for sector, scope in book.items():
        for head in scope["in"]:
            if not any(code.startswith(head) and good["sector"] == sector for code, good in goods.items()):
                found.append(f"부칙 16의 {sector} 품목인데 기본값이 없음: {head}")
    return found
