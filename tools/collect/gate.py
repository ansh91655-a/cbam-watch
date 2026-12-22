"""오늘(한국 시각)의 수집이 이미 끝났는지 본다. 수집 워크플로의 예약 실행이 맨 먼저 부른다: python -m tools.collect.gate >> "$GITHUB_OUTPUT"

GitHub의 예약 실행은 몇 시간씩 늦게 시작하는 날이 있다(2026-12-14부터 여드레 동안 3~18시간). 그래서 새벽에 예약을 여러 번 걸어 두고,
그 가운데 먼저 시작한 것이 수집을 마치면 나머지는 여기에서 끝낸다. 손으로 돌린 실행과 출처 대장을 고친 실행은 이 문을 거치지 않는다.
"""
import sys

from tools.common.jsonio import now_kst, read_json

STATUS = "collected/status.json"


def collected_on(status, day):
    """status(수집 결과)가 그날(YYYY-MM-DD, 한국 시각) 것인가."""
    return str((status or {}).get("checkedAt", "")).startswith(day)


def main():
    done = collected_on(read_json(STATUS, {}), now_kst().date().isoformat())
    print(f"skip={'true' if done else 'false'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
