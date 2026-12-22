"""사이트에 실린 바깥 링크 가운데 없어진 것을 알린다. 실행 확인과 보고(tools.run.health)가 불러 쓴다.

점검(tools.links.run)은 주마다 한 번 돌고, 월요일에만 알린다(주간 작업이 새 주소를 찾아 고친다).
한 번의 실패는 그 사이트의 잠깐의 사정일 수 있으므로 두 번 이어서 없어진 것으로 나온 링크만 알린다.
규정이나 안내 자료의 글에 인용된 주소는 원문의 것이라 알리지 않는다.
"""
import datetime

from tools.common.jsonio import read_json
from tools.links.run import BOOK

REPEAT = 2
SHOWN = 8
QUIET_DAYS = 15   # 점검이 이만큼 돌지 않으면 알린다


def problems(day, book=None):
    book = read_json(BOOK, {}) if book is None else book
    today = datetime.date.fromisoformat(day)
    if today.weekday() != 0 or not book.get("checkedAt"):
        return []
    lines = []
    waited = (today - datetime.date.fromisoformat(book["checkedAt"][:10])).days
    if waited > QUIET_DAYS:
        lines.append(f"바깥 링크 점검이 {waited}일째 돌지 않음(.github/workflows/links.yml)")
    gone = [row for row in book.get("gone", []) if row.get("written") and int(row.get("times", 0)) >= REPEAT]
    if gone:
        listed = "; ".join(f"{', '.join(row['places'][:2])}: {row['url']} ({row['why']})" for row in gone[:SHOWN])
        more = f" 외 {len(gone) - SHOWN}건" if len(gone) > SHOWN else ""
        lines.append(f"열리지 않는 바깥 링크 {len(gone)}건: {listed}{more}")
    return lines
