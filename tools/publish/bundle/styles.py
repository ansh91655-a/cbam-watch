"""꾸밈 파일(css/*.css)을 index.html에 적힌 차례대로 이어 하나로 만든다.

뒤에 적은 규칙이 앞의 것을 이기므로 차례를 그대로 지킨다. 이은 파일도 css/에 두므로 규칙 안의 상대 주소는 그대로 맞는다.
글꼴의 꾸밈 파일(assets/fonts)은 그대로 둔다.
묶는 도구가 있으면 주석과 빈칸을 걷어 낸다. 규칙의 꼴은 바꾸지 않는다(--minify-whitespace).
"""
import pathlib
import re

from tools.publish.bundle import tool

NAME = "css/site.css"
LINK = re.compile(r'<link rel="stylesheet" href="(css/[\w-]+\.css)">\n?')
FIRST_ONLY = re.compile(r"@import|@charset")   # 파일의 맨 앞에서만 듣는 규칙. 이으면 뜻이 달라진다


def join(out, page):
    """(고친 페이지, 묶은 수, 묶지 못한 까닭)."""
    names = LINK.findall(page)
    if len(names) < 2 or len(set(names)) != len(names):
        return page, 0, "꾸밈 파일의 줄을 찾지 못했거나 같은 파일이 두 번 적혀 있음"
    parts = []
    for name in names:
        file = pathlib.Path(out) / name
        if not file.is_file():
            return page, 0, f"꾸밈 파일이 없음: {name}"
        body = file.read_text(encoding="utf-8")
        plain = re.sub(r"/\*.*?\*/", "", body, flags=re.S)
        if FIRST_ONLY.search(plain):
            return page, 0, f"맨 앞에서만 듣는 규칙이 있어 잇지 않음: {name}"
        if plain.count("{") != plain.count("}"):
            return page, 0, f"괄호가 맞지 않아 잇지 않음: {name}"
        parts.append(body)
    address = tool.save(out, NAME, "\n".join(parts))
    smaller, why = tool.run(pathlib.Path(out) / NAME, "--minify-whitespace")
    if not why:
        address = tool.save(out, NAME, smaller)
    first = LINK.search(page)
    rest = page[:first.start()] + f'<link rel="stylesheet" href="{address}">\n' + LINK.sub("", page[first.start():])
    return rest, len(names), ""
