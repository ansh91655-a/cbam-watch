"""등각 투영(isometric)으로 그리는 삽화. 해설서의 장, 부문, 메뉴의 머리 그림과, 그림의 칸에 놓는 작은 그림을 만든다.

- engine.py  투영과 기본 도형(상자, 원기둥, 지붕, 관, 면 위의 무늬). 색은 이름(가족)과 밝기 세 단계만 적는다.
- parts.py   여러 그림이 함께 쓰는 물건(공장, 굴뚝, 배, 컨테이너, 서류, 동전, 달력, 방패 …).
- 장면(그림 하나하나): chapters.py 해설서의 장(hb-), sectors.py 부문(sector-), menus.py 메뉴, spots.py 작은 그림(spot-), bodies.py 입법 절차의 기관(spot-).
- scenes.py  이름과 그리는 함수의 표(SCENES).
- build.py   장면을 SVG 파일로 적는다: python -m tools.art.iso.build [폴더] (기본 site/assets/art)

색은 SVG 안에 적지 않고 클래스로만 둔다(css/art.css가 색 변형마다 정한다). 그래서 화면은 SVG를 글로 읽어 끼워 넣는다(js/ui/art.js).
"""
