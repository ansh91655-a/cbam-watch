"""머리에서 먼저 도는 보통 스크립트(js/theme.js, js/early.js)를 index.html 안에 적는다. 따로 받으면 그 파일이 올 때까지 화면이 멈추고, 먼저 받으려던 자료도 그만큼 늦어진다. early.js는 꾸밈 파일 뒤에 두었으므로 그것을 다 받은 뒤에 돈다.

파일 하나라도 줄이지 못하면 그 줄은 그대로 둔다(파일은 그 자리에 있으므로 전과 같이 돈다).
"""
import pathlib
import re

from tools.publish.bundle import tool

LINE = re.compile(r'<script src="(js/[\w-]+\.js)"></script>')


def join(out, page):
    """(고친 페이지, 적어 넣은 수, 하지 못한 까닭)."""
    count, last = 0, "보통 스크립트의 줄이 없음"
    for name in LINE.findall(page):
        file = pathlib.Path(out) / name
        body, last = tool.run(file, "--minify") if file.is_file() else ("", f"파일이 없음: {name}")
        if not last and "</script" in body.lower():
            last = f"글 안에 스크립트의 끝 표시가 있음: {name}"
        if last:
            break
        page = page.replace(f'<script src="{name}"></script>', f"<script>{body.strip()}</script>", 1)
        count += 1
    return page, count, last
