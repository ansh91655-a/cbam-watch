"""하류제품 확대 개정안의 합의 문안(이사회 문서 16912/26)에서 더해지는 품목과, 협상에서 빠진 품목을 가려낸다.

합의 문안의 부속서 I은 철강과 알루미늄의 표를 통째로 바꾸고 복합 금속 제품의 표를 새로 더한다. 그래서 지금의 품목도 함께 적혀 있다.
- 더해지는 품목(added): 합의 문안에는 있고 지금의 부속서 I에는 없는 줄
- 빠진 품목(dropped): 집행위원회 제안이나 EU 이사회의 안에는 있었으나 합의 문안에는 없는 코드.
  8자리 코드가 6자리로 묶이거나 더 잘게 나뉜 것은 빠진 것으로 보지 않는다(앞 6자리가 같은 줄이 있으면 남은 것이다).
"""
from tools.cn import annex

RULE = "cbam-downstream"  # 규제 자료(data/regulations.json)에서 이 개정안의 번호
LEAST = 300  # 합의 문안의 표가 이보다 짧게 읽히면 잘못 읽은 것이다
LOST = 0.2   # 지금의 철강·알루미늄 품목 가운데 합의 문안의 표에 없는 것이 이 비율을 넘으면 잘못 읽은 것이다
SAME = 6     # 코드의 앞자리가 이만큼 같으면 같은 품목으로 본다


def rows(lines):
    """합의 문안의 부속서 I에 적힌 모든 줄."""
    return annex.replaced_tables(annex.between(lines, "ANNEX I", "ANNEX II"))


def _codes(entries):
    return {code for entry in entries for code in entry["codes"]}


def added(agreed, current):
    have = _codes(current)
    return [entry for entry in agreed if not any(code in have for code in entry["codes"])]


def dropped(agreed, current, drafts):
    """협상에서 빠진 줄들. drafts는 [(기관, 그 기관의 안에 적힌 줄들), …]. 여러 안에 함께 있던 코드는 한 줄로 적는다."""
    kept = {code[:SAME] for code in _codes(agreed) | _codes(current)}
    found = {}
    for party, entries in drafts:
        for entry in entries:
            code = entry["codes"][0]
            if any(have.startswith(code[:SAME]) or code.startswith(have) for have in kept):
                continue
            row = found.setdefault(code, {"codes": entry["codes"], "shown": entry["shown"], "ex": entry["ex"], "text": entry["text"], "from": []})
            row["from"].append(party)
    return [found[code] for code in sorted(found)]


def problems(agreed, current):
    """합의 문안을 제대로 읽었는지."""
    found = []
    if len(agreed) < LEAST or not any(entry["sector"] == "combined" for entry in agreed):
        found.append("합의 문안의 부속서 I에서 품목 표를 제대로 읽지 못함")
    if any(not entry["gases"] or not entry["text"] for entry in agreed):
        found.append("합의 문안의 품목 가운데 온실가스나 이름을 읽지 못한 것이 있음")
    have = _codes(agreed)
    replaced = [entry for entry in current if entry["sector"] in ("steel", "aluminium")]
    lost = [entry["shown"] for entry in replaced if not any(code in have for code in entry["codes"])]
    if len(lost) > len(replaced) * LOST:   # 한둘은 그 뒤의 다른 개정이 더한 품목일 수 있다(새 통합본). 여럿이면 표를 잘못 읽은 것이다
        found.append(f"지금의 품목이 합의 문안의 표에 없음: {', '.join(lost[:5])}")
    return found
