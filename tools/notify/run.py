"""알릴 것을 찾아 저장소의 '운영 보고' 이슈에 댓글로 적는다. GitHub가 그 댓글을 저장소 주인에게 메일로 알린다.

쓰는 법:
  python -m tools.notify.run --event push    보고 파일이 올라왔을 때: 문제가 있는 일일 보고와 주간 보고를 적는다
  python -m tools.notify.run --event watch   평일 오전에: 오늘 보고 파일이 없으면 적는다(Claude 쪽 실행이 멈춘 경우)
  python -m tools.notify.run --event test --message "글"   알림 시험
  python -m tools.notify.run --event tests --sha <커밋> --url <실행 주소>   도구 검사가 실패했을 때
  python -m tools.notify.run --event failed --name "<실행 이름>" --sha <커밋> --url <실행 주소>   GitHub 쪽 자동 실행(수집, 배포, 썸네일, 도구 검사)이 실패했을 때
  python -m tools.notify.run --event sitecheck --sha <커밋> --url <실행 주소> --report <결과 파일>   화면 점검이 실패했을 때
  --dry-run을 붙이면 적을 글만 출력한다.
"""
import argparse
import datetime
import hashlib
import json
import os
import sys

from tools.common.jsonio import now_kst, read_json, today
from tools.notify import github, messages, reports
from tools.run import health

WATCH_AT = datetime.time(11, 0)  # .github/workflows/notify.yml의 예약 시각(11:10)보다 조금 앞


def watch_day(moment):
    """'오늘 보고가 없는가'를 물을 날. GitHub의 예약 실행은 늦게 시작하는 일이 있다(2026-12-14 11:10의 것이 다음 날 02:16에 돌아 아직 올 때가 아닌 보고가 없다고 알렸다).

    그래서 11:10이 되기 전에 돌면 앞날의 것이 늦게 돈 것으로 본다.
    """
    late = moment.time() < WATCH_AT
    return (moment - datetime.timedelta(days=1)).date() if late else moment.date()


def pending(event, message, owner, sha="", url="", report="", name=""):
    """(표시, 글)의 목록. 표시가 이미 이슈에 있으면 다시 적지 않는다."""
    if event == "tests" or (event == "failed" and name == "도구 검사"):
        return [(messages.marker("tests", sha[:12] or "unknown"), messages.tests_failed(sha, url, owner))]
    if event == "failed":  # 실행마다 한 번(같은 커밋에서 다시 돌려 또 실패해도 다시 적지 않는다)
        code = hashlib.sha1(name.encode("utf-8")).hexdigest()[:8]
        return [(messages.marker("failed", f"{code}-{sha[:12] or 'unknown'}"), messages.workflow_failed(name or "자동 실행", sha, url, owner))]
    if event == "sitecheck":
        return [(messages.marker("sitecheck", sha[:12] or "unknown"), messages.sitecheck_failed(sha, url, owner, read_json(report, None) if report else None))]
    day = today()
    found = reports.load()
    notices = []
    if event == "test":
        key = now_kst().strftime("%Y%m%d-%H%M%S")
        return [(messages.marker("test", key), messages.test(message, owner))]
    for report in reports.recent(found, day):
        if not reports.needs_notice(report):
            continue
        body = {"daily": messages.daily, "weekly": messages.weekly}.get(report["kind"])
        text = body(report, owner) if body else messages.test(report.get("message", ""), owner)
        notices.append((messages.marker(report["kind"], report["_key"]), text))
    due = watch_day(now_kst())
    if event == "watch" and due.weekday() < 5 and not reports.has_daily(found, due.isoformat()):
        notices.append((messages.marker("watch", due.isoformat()), messages.watch(due.isoformat(), health.report(), owner)))
    return notices


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--event", choices=["push", "watch", "test", "tests", "sitecheck", "failed"], required=True)
    parser.add_argument("--name", default="")
    parser.add_argument("--message", default="")
    parser.add_argument("--sha", default="")
    parser.add_argument("--url", default="")
    parser.add_argument("--report", default="")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    owner = os.environ.get("GITHUB_REPOSITORY_OWNER", "")
    notices = pending(args.event, args.message, owner, args.sha, args.url, args.report, args.name)
    if args.dry_run:
        for mark, text in notices:
            print(text + "\n" + mark + "\n")
        print(json.dumps({"pending": len(notices), "dryRun": True}, ensure_ascii=False))
        return 0
    if not notices:
        print(json.dumps({"pending": 0, "posted": 0}, ensure_ascii=False))
        return 0
    number, error = github.ensure_issue()
    if not number:
        print(json.dumps({"error": f"이슈를 찾거나 만들지 못함: {error}"}, ensure_ascii=False))
        return 1
    already = "\n".join(github.recent_comments(number))
    posted, failed = 0, []
    for mark, text in notices:
        if mark in already:
            continue
        ok, result = github.comment(number, text + "\n\n" + mark)
        if ok:
            posted += 1
        else:
            failed.append(str(result)[:200])
    print(json.dumps({"pending": len(notices), "posted": posted, "issue": number, "failed": failed}, ensure_ascii=False))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
