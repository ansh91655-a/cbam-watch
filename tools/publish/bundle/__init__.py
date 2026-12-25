"""지어 낸 사이트의 화면 모듈과 꾸밈 파일을 하나씩으로 묶는다. site/의 원본은 기능마다 나뉜 채로 둔다.

- 왜 묶는가: 모듈과 꾸밈 파일이 270개쯤이라, 처음 여는 사람은 그만큼 주고받은 뒤에야 첫 화면을 본다.
  휴대폰 회선을 본떠 재면(2026-12-23) 본문이 뜨기까지 6.4초이던 것이 묶으면 4.0초다.
- 묶은 파일의 주소에는 내용에서 만든 번호(?v=…)를 붙인다. 배포 직후에 받아 둔 옛 모듈과 새 모듈이 섞여 열리는 일도 없어진다.
- styles.py는 꾸밈 파일을, scripts.py는 모듈을 묶고, inline.py는 머리에서 먼저 도는 스크립트를 페이지 안에 적는다. 묶는 도구(esbuild)는 이 폴더의 package.json에 판을 못 박아 두었다(tool.py).
- 어느 한쪽을 묶지 못하면 그쪽은 나뉜 파일 그대로 둔다. 도구가 설치되지 않은 곳에서도 사이트는 전과 같이 돌아간다.
"""
import pathlib

from tools.publish.bundle import inline, scripts, styles


def run(out):
    """지어 낸 폴더의 index.html이 묶은 파일을 부르게 고친다. 돌려주는 것: (모듈을 묶었는가, 알릴 글의 목록)."""
    page = pathlib.Path(out) / "index.html"
    if not page.is_file():
        return False, ["알림: 화면 파일 묶기: index.html이 없음"]
    text, styled, no_style = styles.join(out, page.read_text(encoding="utf-8"))
    text, scripted, no_script = scripts.join(out, text)
    text, placed, no_place = inline.join(out, text)
    page.write_text(text, encoding="utf-8")
    told = [f"알림: {name} 묶기: {why}" if why else f"하나로 묶은 {name}: {count}"
            for name, count, why in (("꾸밈 파일", styled, no_style), ("화면 모듈", scripted, no_script))]
    told.append(f"알림: 먼저 도는 스크립트를 페이지에 적지 못함: {no_place}" if no_place else f"페이지에 적은 스크립트: {placed}")
    return not no_script, told
