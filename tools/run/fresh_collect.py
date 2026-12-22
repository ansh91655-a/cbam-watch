"""오늘의 출처 수집이 끝났는지 보고, 아직이면 워크플로를 불러 끝날 때까지 기다린다. 수집·작성 실행(07:05)이 맨 먼저 부른다.

GitHub의 예약 실행이 07:05보다 늦게 시작하는 날에도 그날 아침까지의 소식을 다루려는 것이다. 이미 도는 실행이 있으면 새로 부르지 않고 그것을 기다린다.

쓰는 법: python3 -m tools.run.fresh_collect [--wait 540]
끝남 코드: 0 오늘의 수집이 끝났음(저장소를 다시 받고 계속한다), 3 아직 도는 중(같은 명령을 한 번 더 돌린다), 1 부르지 못했거나 실패했음(받아 둔 자료로 계속한다)
"""
import argparse
import json
import subprocess
import sys
import time

from tools.collect.gate import STATUS, collected_on
from tools.common.jsonio import now_kst

REPO = "ansh91655-a/cbam-watch"
FLOW = f"repos/{REPO}/actions/workflows/collect.yml"
PAUSE = 20       # 상태를 다시 묻기까지 쉬는 시간(초)
DONE, FAILED, RUNNING = 0, 1, 3


def _out(*command):
    done = subprocess.run(command, capture_output=True, text=True, timeout=120)
    if done.returncode:
        raise RuntimeError((done.stderr or done.stdout).strip()[-300:])
    return done.stdout


def latest_status():
    """main에 올라와 있는 수집 결과. 작업 폴더의 것은 오래된 것일 수 있다."""
    _out("git", "fetch", "-q", "origin", "main")
    return json.loads(_out("git", "show", f"FETCH_HEAD:{STATUS}"))


def newest_run():
    """가장 최근의 수집 실행: (id, 상태, 결과). 없으면 None."""
    runs = json.loads(_out("gh", "api", f"{FLOW}/runs?per_page=1")).get("workflow_runs", [])
    return (runs[0]["id"], runs[0]["status"], runs[0]["conclusion"]) if runs else None


def start():
    _out("gh", "api", "-X", "POST", f"{FLOW}/dispatches", "-f", "ref=main")


def ensure(wait, status=latest_status, run=newest_run, begin=start, day=None, sleep=time.sleep, clock=time.monotonic):
    """(끝남 코드, 알릴 글). 저장소와 GitHub를 다루는 것들은 시험에서 바꿔 끼운다."""
    day = day or now_kst().date().isoformat()
    if collected_on(status(), day):
        return DONE, "오늘의 수집이 이미 끝나 있음"
    before = run()
    asked = not before or before[1] == "completed"
    if asked:
        begin()
    limit = clock() + wait
    while clock() < limit:
        sleep(PAUSE)
        now = run()
        if asked and before and now and now[0] == before[0]:
            continue  # 방금 부른 실행이 아직 목록에 보이지 않는다
        if now and now[1] == "completed":
            if collected_on(status(), day):
                return DONE, "수집을 불러 마침" if asked else "돌던 수집이 끝남"
            return FAILED, f"수집이 끝났으나 오늘의 결과가 없음(결과 {now[2]})"
    return RUNNING, "수집이 아직 도는 중"


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--wait", type=int, default=540)
    args = parser.parse_args(argv)
    try:
        code, words = ensure(args.wait)
    except (RuntimeError, OSError, ValueError, subprocess.TimeoutExpired) as error:
        code, words = FAILED, f"수집을 부르지 못함: {error}"
    print(words)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
