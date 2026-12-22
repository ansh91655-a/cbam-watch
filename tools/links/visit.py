"""주소 하나를 열어 본다. 열림(OPEN), 없어짐(GONE), 알 수 없음(UNSURE) 가운데 하나와 그 까닭을 돌려준다.

- 없어짐: 404와 410, 서버 이름이 없는 것, 200으로 답하면서 "없는 페이지"라고 적은 화면, 글의 주소인데 첫 화면으로 돌려보내는 것.
- 알 수 없음: 사람인지 확인하는 화면(202, 403, 429), 서버 오류, 시간 초과, robots.txt가 막은 주소. 열리지 않는다고 단정하지 않는다.
본문은 앞부분만 읽는다(PDF를 통째로 받지 않는다).
"""
import http.cookiejar
import re
import socket
import urllib.error
import urllib.parse
import urllib.request

from tools.common.htmltext import decode
from tools.common.net import DEFAULT_HEADERS

OPEN, GONE, UNSURE = "open", "gone", "unsure"
LIMIT = 200_000
TIMEOUT = 30

# "없는 페이지"라는 뜻의 글. 화면의 제목에 있거나, 보이는 글이 짧은 화면에 있을 때만 본다(긴 글의 한 구절일 수 있다)
MISSING = re.compile(
    r"page (?:not|cannot be|can’t be|can't be) found|page you (?:requested|are looking for|were looking for)|requested document does not exist|404 not found|"
    r"존재하지 않는 (?:게시물|게시글|페이지|글|자료|기사)|(?:게시물|게시글|페이지|기사)[이가] 존재하지 않|삭제(?:된|되었거나|되거나) |(?:페이지|게시물|게시글|기사)를 찾을 수 없", re.I)
SHORT = 1500                 # 보이는 글이 이보다 짧으면 안내만 있는 화면으로 본다
BARE = 120                   # 보이는 글이 거의 없으면 스크립트의 알림 글까지 본다("삭제된 게시물입니다"를 알리고 되돌리는 게시판)
FRONT = re.compile(r"/?(?:(?:index|main|home|default)(?:\.\w+)?|(?:kor?|eng?)/?(?:main|index)?(?:\.\w+)?/?)?/?\Z", re.I)

_opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def _open(url):
    """(상태 코드, 마지막 주소, 내용의 꼴, 본문 앞부분). 접속하지 못하면 예외를 던진다."""
    request = urllib.request.Request(urllib.parse.quote(url, safe=":/?#[]@!$&'()*+,;=%~"), headers=DEFAULT_HEADERS)
    try:
        with _opener.open(request, timeout=TIMEOUT) as response:
            return response.status, response.geturl(), response.headers.get("Content-Type", ""), response.read(LIMIT)
    except urllib.error.HTTPError as error:
        return error.code, error.geturl() or url, "", b""


def _seen_text(html):
    title = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    scripts = " ".join(re.findall(r"<script[^>]*>(.*?)</script>", html, re.S | re.I))
    body = re.sub(r"<(script|style|noscript|head)\b.*?</\1>", " ", html, flags=re.S | re.I)
    return (title.group(1).strip() if title else ""), re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body)).strip(), scripts


def _says_missing(html):
    title, text, scripts = _seen_text(html)
    if MISSING.search(title):
        return True
    return bool(len(text) < SHORT and MISSING.search(text)) or bool(len(text) < BARE and MISSING.search(scripts))


def _sent_to_front(asked, reached):
    before, after = urllib.parse.urlsplit(asked), urllib.parse.urlsplit(reached)
    deep = before.path.strip("/").count("/") >= 1 or bool(before.query)
    return deep and not after.query and bool(FRONT.match(after.path)) and not FRONT.match(before.path)


def judge(url, load=_open):
    try:
        status, reached, kind, body = load(url)
    except (TimeoutError, socket.timeout):
        return UNSURE, "시간 초과"
    except Exception as error:
        reason = getattr(error, "reason", error)
        if isinstance(reason, socket.gaierror) and reason.errno in (socket.EAI_NONAME, getattr(socket, "EAI_NODATA", socket.EAI_NONAME)):
            return GONE, "서버 이름이 없음"
        return UNSURE, f"접속 실패({type(reason).__name__})"
    if status in (404, 410):
        return GONE, str(status)
    if status != 200:
        return UNSURE, str(status)
    if _sent_to_front(url, reached):
        return GONE, "첫 화면으로 돌려보냄"
    if ("html" in kind.lower() or not kind) and _says_missing(decode(body, kind)):
        return GONE, "없는 페이지라는 안내가 나옴"
    return OPEN, ""
