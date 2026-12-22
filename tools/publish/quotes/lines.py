"""발췌의 줄을 가리는 것: 날짜만 적힌 줄, 문장으로 끝나는 줄, 국문 날짜 표기."""
import re

from tools.check.excerpt_check import squeeze

MONTHS = {name: at + 1 for at, name in enumerate(
    ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"))}
MONTHS.update({name[:3]: number for name, number in list(MONTHS.items())})
WORDED = re.compile(r"^(?:[A-Z][a-z]+day,? )?(\d{1,2})(?:st|nd|rd|th)?\s?([A-Z][a-z]{2,8})\s?(\d{4})$")  # 30Sep2026, 7 April 2026, Monday 7 December 2026
SLASHED = re.compile(r"^(\d{1,2})\s?/\s?(\d{1,2})\s?/\s?(\d{4})$")                                      # 15/10/2026
DOTTED = re.compile(r"^(\d{1,2})\.(\d{1,2})\.(\d{4})$")                                                # 31.7.2026(관보)
ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
SENTENCE = re.compile(r"[.!?][\"'”’)\]]*$")


def split(text):
    """발췌의 줄들. 빈 줄은 빼고 줄 안의 겹친 공백은 하나로 줄인다."""
    return [squeeze(line) for line in str(text or "").splitlines() if squeeze(line)]


def date_of(text):
    """날짜만 적힌 글이면 (해, 달, 날), 아니면 None."""
    text = str(text).strip()
    if WORDED.match(text):
        day, month, year = WORDED.match(text).groups()
        return (int(year), MONTHS[month], int(day)) if month in MONTHS else None
    for pattern in (SLASHED, DOTTED):
        if pattern.match(text):
            day, month, year = (int(part) for part in pattern.match(text).groups())
            return year, month, day
    if ISO.match(text):
        return tuple(int(part) for part in ISO.match(text).groups())
    return None


def korean(date):
    """(해, 달, 날) → '2026년 7월 20일'"""
    return f"{date[0]}년 {date[1]}월 {date[2]}일" if date else ""


def iso(date):
    return f"{date[0]}-{date[1]:02d}-{date[2]:02d}" if date else ""


def is_sentence(text):
    return bool(SENTENCE.search(text))
