"""보도자료와 안내문의 발췌: 제목, 문장, 목록을 가린다. 게시일만 적힌 줄은 화면의 다른 곳에 있으므로 뺀다."""
import re

from tools.publish.quotes.lines import date_of, is_sentence

LABEL = re.compile(r"^\[(제목|날짜)\]\s*")        # 수집 프로그램이 원문의 머리에 붙인 이름
MORE = re.compile(r"(?<=[.!?])\s*(?:Read more|Find out more|here:?)\.?$", re.I)  # 문장 뒤에 붙은 링크의 글
POINTER = re.compile(r"\s+(?:here|below)\s?:$", re.I)            # 링크를 가리키며 끝난 문장. 뒤에 목록이 오지 않는다
CARRY = re.compile(r";(?:\s(?:and|or))?$")                       # 목록이 다음 줄로 이어진다
FIELD = re.compile(r"^(?:When|Where|Who|Date|Time|Venue|Place|Deadline): ")  # 행사 안내의 '이름: 값' 줄
QUESTION = re.compile(r"\?[\"'”’]?$")
LONG = 200                                                       # 이보다 긴 줄은 마침표가 없어도 문장이다(각주 번호 따위가 떨어져 나간 것)


def _whole(text):
    """문장으로 읽히는 줄인가."""
    return is_sentence(text) or len(text) > LONG or bool(FIELD.match(text))


def _parts(rows):
    """줄마다 [종류, 글]. ':'로 끝난 줄의 뒤에는 목록이 온다: 바로 다음 줄, 문장으로 끝나지 않는 줄, ';'로 끝난 줄의 다음 줄까지가 목록이다."""
    found, listing, first, carry = [], False, False, False
    for row in rows:
        text = MORE.sub("", row).strip()
        if not text:
            continue
        if POINTER.search(text):
            found.append(["p", POINTER.sub(" …", text)])
            listing = carry = False
            continue
        if listing and (first or carry or not _whole(text)) and not text.endswith(":"):
            found.append(["li", text])
            carry = bool(CARRY.search(text))
            first = False
            listing = carry or not is_sentence(text)
            continue
        listing = first = text.endswith(":")
        carry = False
        found.append(["p" if listing or _whole(text) else "h", text])
    return found


def _tidy(parts):
    """뒤에 글이 따르지 않는 소제목과, 목록이 따르지 않는 ':' 문장의 짝을 맞춘다."""
    kept = []
    for at, (kind, text) in enumerate(parts):
        after = parts[at + 1][0] if at + 1 < len(parts) else ""
        if kind == "h" and after not in ("p", "li"):
            continue
        kept.append({"kind": kind, "text": text})
    while kept and kept[-1]["kind"] == "p" and kept[-1]["text"].endswith(":"):  # 목록을 잘라 온 자리에서 말이 끊긴다
        kept.pop()
    return kept


def _titled(text):
    """본문의 첫 줄이 제목인가: 문장으로 끝나지 않는 짧은 줄이거나, 물음으로 된 짧은 줄이다."""
    return len(text) <= LONG and not FIELD.match(text) and not text.endswith(":") and (not is_sentence(text) or bool(QUESTION.search(text)))


def read(rows):
    title, body = "", []
    for row in rows:
        label = LABEL.match(row)
        text = LABEL.sub("", row).strip()
        if label and label.group(1) == "제목":
            title = title or text
        elif label or (date_of(text) and not (body and body[-1].endswith(":"))):
            continue
        else:
            body.append(text)
    if not title and body and _titled(body[0]):
        title = body.pop(0)
    quote = {"parts": _tidy(_parts([text for text in body if text != title]))}
    return {"title": title, **quote} if title else quote
