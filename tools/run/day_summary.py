"""그날의 실행 기록을 모아 한 줄 JSON으로 요약한다. 실행 확인과 보고에 쓴다.

데이터베이스의 runs 컬렉션을 파일로 받아 둔 폴더를 읽는다.
쓰는 법: python -m tools.run.day_summary --db-dir /tmp/run/db [--date 2026-11-10]
- problems: 사람에게 알릴 문제(실행 기록이 없음, 각 실행이 적은 문제, 저장소에 올리지 못함).
  수집·작성(collect), 검증·게시(verify), 임시 작업(adhoc), 번역(translate), 번역 검수(review) 실행이 적은 문제를 모은다.
  번역과 번역 검수, 임시 작업은 보고가 나간 뒤에도, 주말에도 돈다. 그래서 지난 보고(받아 온 기록에 있는, 오늘보다 앞선 날의 마지막 report 실행)가
  나간 뒤에 끝난 것을 모두 본다. 이미 지난 보고에 실린 문제를 다시 싣지 않고, 보고 뒤나 주말의 문제를 빠뜨리지 않는다.
  받아 온 기록에 지난 보고가 없으면 받아 온 것을 모두 본다(절차서 60은 사흘 앞부터 받는다).
  화요일에는 전날(월요일)의 주간 작업(weekly) 기록이 있는지도 본다(주간 작업은 월요일 보고보다 늦게 끝날 수 있다).
- finalHolds: 사람이 봐야 하는 보류(원문과 지금 화면이 다른 것, 세 번째 검증에서도 원문을 열지 못한 것, 다시 쓴 초안이 또 보류된 것)
- retryHolds: 다음 수집·작성 실행이 다시 쓰거나(글을 고치면 풀리는 사유) 그대로 다시 낼(원문을 열지 못한 것) 보류의 수. 알리지 않는다
"""
import argparse
import datetime
import json
import sys

from tools.common.jsonio import today
from tools.run import dbdump, rechecks

SOURCE_CHANGED = "출처"  # 저장소의 글과 지금 화면이 다르다. 다시 써도, 다시 내도 풀리지 않는다
AGAIN = "다시 쓴 초안도 보류"
NO_COLLECT = "수집·작성 실행 기록이 없음"
NO_VERIFY = "검증·게시 실행 기록이 없음"
NOT_PUSHED = "게시 데이터를 저장소에 올리지 못함"
NO_WEEKLY = "어제(월요일)의 주간 작업 실행 기록이 없음"
# 이 프로그램이 정해 둔 문구. 실행이 직접 적은 글과 달리 공개 보고 파일에 그대로 실어도 된다.
FIXED_PROBLEMS = {NO_COLLECT, NO_VERIFY, NOT_PUSHED, NO_WEEKLY}


def is_final(hold):
    """더는 자동으로 풀리지 않아 사람이 봐야 하는 보류인지."""
    if hold.get("gate") == rechecks.GATE:  # 원문을 열지 못한 것은 세 번째까지 다시 낸다
        return rechecks.is_last(hold.get("id", ""))
    return hold.get("gate") == SOURCE_CHANGED or str(hold.get("why", "")).startswith(AGAIN)


def summarize(runs, day):
    mine = [run for run in runs if str(run.get("startedAt", "")).startswith(day)]
    collect = [run for run in mine if run.get("kind") == "collect"]
    verify = [run for run in mine if run.get("kind") == "verify"]
    date = datetime.date.fromisoformat(day)
    started = lambda run: str(run.get("startedAt", ""))
    reports = sorted(started(run) for run in runs if run.get("kind") == "report" and started(run)[:10] < day)
    cut = reports[-1] if reports else ""  # 지난 보고가 나간 시각. 그 뒤에 끝난 실행의 기록은 지난 보고가 보지 못했다
    later = [run for run in runs if str(run.get("finishedAt") or started(run)) > cut and started(run)[:10] <= day]
    adhoc = [run for run in later if run.get("kind") == "adhoc"]
    translate = [run for run in later if run.get("kind") == "translate"]
    review = [run for run in later if run.get("kind") == "review"]  # 번역 검수(번역과 다른 모델이 하는 실행)
    problems = []
    if date.weekday() < 5:
        if not collect:
            problems.append(NO_COLLECT)
        if not verify:
            problems.append(NO_VERIFY)
    monday = (date - datetime.timedelta(days=1)).isoformat()
    # 월요일에 돌지 못한 주간 작업을 화요일에 늦게라도 돌렸으면 빠진 것이 아니다
    if date.weekday() == 1 and not any(run.get("kind") == "weekly" and monday <= str(run.get("startedAt", ""))[:10] <= day for run in runs):
        problems.append(NO_WEEKLY)
    for run in collect + verify + adhoc + translate + review:
        for problem in run.get("problems", []) or []:
            text = str(problem).strip()
            if text and text not in problems:
                problems.append(text)
    if any(run.get("pushed") is False for run in verify):
        problems.append(NOT_PUSHED)
    final_holds, retry = [], 0
    for run in verify:
        for hold in run.get("holds", []) or []:
            if not hold.get("id"):
                continue
            if is_final(hold):
                final_holds.append({"id": hold["id"], "gate": hold.get("gate", ""), "why": str(hold.get("why", ""))[:120]})
            else:
                retry += 1

    def total(group, key):
        return sum(int((run.get("counts") or {}).get(key, 0) or 0) for run in group)

    return {
        "date": day, "problems": problems, "finalHolds": final_holds, "retryHolds": retry,
        "counts": {"written": total(collect, "written") + total(collect, "rewritten"), "pass": total(verify, "pass"), "hold": total(verify, "hold"), "published": total(verify, "published")},
        "runs": {"collect": len(collect), "verify": len(verify), "adhoc": len(adhoc), "translate": len(translate), "review": len(review)},
    }


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--db-dir", required=True)
    parser.add_argument("--date", default="")
    args = parser.parse_args(argv)
    runs = list(dbdump.docs(args.db_dir, "runs").values())
    print(json.dumps(summarize(runs, args.date or today()), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
