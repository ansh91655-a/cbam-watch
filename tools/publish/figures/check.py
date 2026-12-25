"""그림의 꼴을 볼 때 함께 쓰는 도구: 글의 길이, 줄의 수, 수, 주소, 사진의 이름."""
import functools
import pathlib
import re

LIMITS = {"title": 40, "note": 200, "label": 44, "text": 110, "tag": 30, "cell": 30, "value": 14}
ID = re.compile(r"[a-z][a-z0-9-]{0,29}$")
HREF = re.compile(r"#[a-z][A-Za-z0-9.\-]*$")
PLACES = "site/js/photo/where.js"   # 사진의 이름을 정해 둔 곳
TONES = ("key", "good", "raw", "opt", "stop", "go")   # key 눈여겨볼 것, good CBAM 제품, raw 내재배출량이 0인 것, opt 쓸 때만, stop 적용되지 않음, go 적용됨


def text(value, limit, name, found, needed=True):
    if value in (None, "") and not needed:
        return
    if not isinstance(value, str) or not value.strip():
        found.append(f"{name}이 빔")
    elif value != value.strip() or "\n" in value:
        found.append(f"{name}의 앞뒤에 빈칸이나 줄바꿈이 있음")
    elif len(value) > limit:
        found.append(f"{name}이 너무 김({len(value)}자, {limit}자까지)")


def rows(value, name, low, high, found):
    if not isinstance(value, list) or not low <= len(value) <= high:
        found.append(f"{name}은 {low}~{high}개여야 함")
        return []
    return value


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def href(value, name, found):
    if value and not HREF.match(str(value)):
        found.append(f"{name}의 href는 사이트 안의 주소(#…)여야 함")


def tone(value, name, found):
    if value is not None and value not in TONES:
        found.append(f"{name}의 tone은 {', '.join(TONES)} 가운데 하나여야 함")


@functools.lru_cache(maxsize=1)
def photo_names():
    """화면에서 부를 수 있는 사진의 이름들(site/js/photo/where.js의 WHERE). 파일이 없으면 빈 묶음이고, 그때는 이름의 꼴만 본다."""
    path = pathlib.Path(PLACES)
    return frozenset(re.findall(r'^  "?([a-z][a-z-]*)"?: "', path.read_text(encoding="utf-8"), re.M)) if path.is_file() else frozenset()


def photo(value, name, found):
    if value is None:
        return
    if not isinstance(value, str) or not re.match(r"[a-z][a-z-]{1,40}$", value) or (photo_names() and value not in photo_names()):
        found.append(f"{name}의 사진이 없음: {value!r}({PLACES})")
