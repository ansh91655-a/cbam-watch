"""삽화를 SVG 파일로 적는다: python -m tools.art.iso.build [폴더] [이름 …]   (기본 폴더 site/assets/art)

파일에는 모양과 클래스만 있고 색은 없다(site/css/art.css). 화면은 js/ui/art.js가 이 파일을 읽어 끼워 넣는다.
장면을 고치거나 더할 때만 손으로 돌린다. 평소의 자동 실행은 이 프로그램을 쓰지 않는다.
"""
import pathlib
import sys

from tools.art.iso.scenes import SCENES

FOLDER = "site/assets/art"


def text(name):
    box, body = SCENES[name]().svg()
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}" aria-hidden="true">{body}</svg>\n'


def main(argv):
    folder = pathlib.Path(argv[0] if argv else FOLDER)
    folder.mkdir(parents=True, exist_ok=True)
    names = argv[1:] or list(SCENES)
    for name in names:
        body = text(name)
        (folder / f"{name}.svg").write_text(body, encoding="utf-8")
        print(f"{name}.svg {len(body.encode()):,}바이트")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
