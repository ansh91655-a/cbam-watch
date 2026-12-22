"""화면 모듈을 하나로 묶는다. js/app.js에서 import로 이어진 모듈과, 그때그때 받던 모듈(import("./…"))이 모두 한 파일에 든다.

바깥 라이브러리(vendor)는 묶지 않는다. 주소를 셈해 부르므로 PDF를 볼 때만 받는다(js/pdf/sheets.js).
"""
import pathlib
import re

from tools.publish import preload
from tools.publish.bundle import tool

NAME = "js/site.js"
OPTIONS = ["--bundle", "--format=esm", "--minify", "--target=es2021"]


def join(out, page):
    """(고친 페이지, 묶은 수, 묶지 못한 까닭)."""
    if page.count(preload.MARK) != 1 or "</head>" not in page:
        return page, 0, "app.js를 부르는 줄이나 머리의 끝을 찾지 못함"
    paths, missing = preload.modules(out)
    if missing:
        return page, 0, f"이어진 모듈을 찾지 못함: {missing}"
    placed = [path for path in paths if re.search(r"\bimport\.meta\b", (pathlib.Path(out) / path).read_text(encoding="utf-8"))]
    if placed:                                        # 묶으면 모듈의 자리가 바뀌어 주소가 어긋난다
        return page, 0, f"모듈의 자리로 주소를 셈하는 모듈이 있음: {placed[0]}"
    made, why = tool.run(pathlib.Path(out) / preload.ENTRY, *OPTIONS)
    if why:
        return page, 0, why
    address = tool.save(out, NAME, made)
    page = page.replace(preload.MARK, f'<script type="module" src="{address}"></script>')
    return page.replace("</head>", preload.lines([address]) + "</head>", 1), len(paths), ""
