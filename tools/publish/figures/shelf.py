"""다른 메뉴가 불러 쓰는 해설서의 그림만 모은 목록(사이트의 data/figures.json). 해설서의 글까지 받으면 그림 하나를 보이려고 다섯 배를 받게 된다.

그림의 자료는 해설서의 절에 하나만 두고, 부르는 이름은 "장.절"이다(site/js/figure/book.js).
"""


def shelf(book):
    """사이트에 싣는 해설서(tools.publish.handbook의 public) → {"장.절": 그림}."""
    return {f"{chapter['id']}.{section['id']}": section["figure"]
            for chapter in book.get("chapters", []) for section in chapter.get("sections", []) if section.get("figure")}
