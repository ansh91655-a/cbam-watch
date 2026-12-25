"""만들어 둔 사진 파일의 표(sources/photos-made.json): 파일마다 무엇으로 만들었는지(원본의 주소, 자른 자리, 크기, 화질)와 파일의 지문을 적는다.

sources/photos.json만 고치고 사진을 다시 만들지 않으면 화면에는 예전 사진이 남고, 적어 둔 작가와 이용 조건은 다른 사진의 것이 된다.
파일의 이름과 크기만으로는 그것을 알 수 없으므로, make.py가 적은 이 표를 시험(tests/test_photos.py)이 견준다.
"""
import hashlib
import json
from pathlib import Path

from tools.photos.shapes import DERIVED, QUALITY, SHAPES, WIDTH

TABLE = Path("sources/photos-made.json")


def recipe(one, shape):
    """그 파일을 만드는 데 쓰는 값들. 하나라도 바뀌면 다시 만들어야 한다."""
    return {"file": one["file"], "cut": one["cuts"][DERIVED.get(shape, shape)], "size": list(SHAPES[shape]), "quality": QUALITY[shape], "width": WIDTH}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read():
    return json.loads(TABLE.read_text(encoding="utf-8")) if TABLE.is_file() else {}


def write(table):
    rows = [f"  {json.dumps(name)}: {json.dumps(table[name])}" for name in sorted(table)]
    TABLE.write_text("{\n" + ",\n".join(rows) + "\n}\n", encoding="utf-8")
