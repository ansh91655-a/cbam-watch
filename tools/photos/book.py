"""사진의 장소와 내용, 찍은 사람, 게시 페이지를 화면이 읽는 꼴(site/js/photo/book.js)로 옮긴다.

쓰는 법: python3 -m tools.photos.book   (sources/photos.json을 고친 뒤에 한 번)
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOOK = ROOT / "sources" / "photos.json"
OUT = ROOT / "site" / "js" / "photo" / "book.js"
HEAD = "// 사진의 장소와 내용, 찍은 사람, 게시 페이지. sources/photos.json에서 옮긴 것이다(python3 -m tools.photos.book).\n"


def text(photos):
    rows = [f"  {json.dumps(p['id'])}: {json.dumps({'place': p['place'], 'shows': p['shows'], 'by': p['author'], 'page': p['page']}, ensure_ascii=False)},\n"
            for p in photos]
    return f"{HEAD}export const PHOTOS = {{\n{''.join(rows)}}};\n"


if __name__ == "__main__":
    OUT.write_text(text(json.loads(BOOK.read_text(encoding="utf-8"))["photos"]), encoding="utf-8")
