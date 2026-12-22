"""유럽의회 절차 기록에서 날짜를 믿기 어려운 사건을 찾는다.

입법 관측소가 날짜를 잘못 적는 일이 있다: 2026-12-15의 본회의 표결(T10-0420/2026)이 '15/09/2026'으로 올라와 2026-12-18에 틀린 날짜로 게시되었다.
유럽의회의 문서 번호(채택 문서 T10-, 위원회 보고서 A10-)는 해마다 차례로 매겨지므로, 번호가 뒤인데 날짜가 앞선 사건은 어느 한쪽의 날짜가 틀린 것이다.
어느 쪽인지는 더 많은 사건과 부딪치는 쪽, 같으면 우리 기록에 더 늦게 나타난 쪽(seenOn), 그것도 모르면 번호가 뒤인 쪽을 의심한다.
"""
import re

NUMBER = re.compile(r"\b([TA]\d{1,2})-0*(\d+)/(\d{4})\b")


def _numbered(entries):
    """{(종류, 해): [(번호, 날짜, 차례)]}"""
    found = {}
    for at, entry in enumerate(entries):
        for series, number, year in NUMBER.findall(str(entry.get("reference", ""))):
            found.setdefault((series, year), []).append((int(number), str(entry.get("date", "")), at))
    return found


def doubts(entries):
    """{사건의 차례(entries의 자리): 까닭}. 의심할 것이 없으면 비어 있다."""
    result = {}
    for rows in _numbered(entries).values():
        clashes = {}
        for one in rows:
            for other in rows:
                if one[0] < other[0] and one[1] > other[1]:  # 번호는 앞인데 날짜는 뒤다
                    clashes.setdefault(one[2], set()).add(other[2])
                    clashes.setdefault(other[2], set()).add(one[2])
        number = {at: value for value, _, at in rows}
        while any(clashes.values()):
            worst = max((at for at, others in clashes.items() if others),
                        key=lambda at: (len(clashes[at]), str(entries[at].get("seenOn", "")), number[at]))
            against = entries[min(clashes[worst])]
            result[worst] = (f"날짜를 믿기 어려움: {entries[worst].get('reference', '')}이(가) {entries[worst].get('date', '')}로 적혀 있으나 "
                             f"{against.get('reference', '')}은(는) {against.get('date', '')}임(문서 번호의 차례와 날짜가 어긋남)")
            for other in clashes.pop(worst):
                clashes.get(other, set()).discard(worst)
    return result


def first_seen(entries, previous, day):
    """사건마다 우리 기록에 처음 나타난 날(seenOn)을 붙인다. 앞의 기록에 있던 사건은 그때의 값을 잇고(없으면 비워 둔다), 새 사건은 오늘이다."""
    def key(entry):
        return tuple(str(entry.get(name, "")) for name in ("procedure", "date", "event", "reference"))

    before = {key(entry): entry.get("seenOn", "") for entry in previous or []}
    for entry in entries:
        seen = before.get(key(entry), day if before else "")
        if seen:
            entry["seenOn"] = seen
    return entries
