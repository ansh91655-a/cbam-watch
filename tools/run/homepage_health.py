"""회사 홈페이지가 받아 쓰는 자료 묶음(data/homepage/)의 상태.

묶음은 문제가 있으면 배포에서 빠지고 사이트는 그대로 실린다. 그 사실이 배포 기록에만 남지 않도록 배포 가지에 실린 목록을 본다.
묶음을 꺼 둔 동안(sources/homepage.json의 on이 false)에는 설정 파일이 온전한지만 본다.
"""
import json

from tools.publish import homepage
from tools.publish.homepage import pack

LISTED = f"data/{pack.FOLDER}/manifest.json"  # 배포 가지에서의 자리


def problems(shown, choice=None, told=()):
    """shown은 배포 가지에 실린 목록의 글(없으면 빈 글)이다. choice와 told를 주지 않으면 설정 파일에서 읽는다."""
    if choice is None:
        choice, told = homepage.settings()
    found = [f"홈페이지 자료 묶음의 {where}: {what}" for where, what in told]
    if not choice["on"]:
        return found
    try:
        whole = len(json.loads(shown)["files"]) == pack.FILES
    except (ValueError, KeyError, TypeError):
        whole = False
    if not whole:
        found.append("홈페이지 자료 묶음이 배포에 실리지 않음(홈페이지는 앞서 받은 사본을 보여 줌). 까닭은 배포 실행 기록의 ‘알림: 홈페이지 자료 묶음’ 줄에 있음")
    try:
        noted = homepage.notes(choice)
    except homepage.BROKEN as error:  # 여기에서 멈추면 그날의 상태 보고가 통째로 빠진다
        noted = [("점검", f"저장소의 자료에 꼴이 다른 줄이 있어 살피지 못함: {type(error).__name__} {error}")]
    return found + [f"홈페이지 자료 묶음: {where}: {what}" for where, what in noted]
