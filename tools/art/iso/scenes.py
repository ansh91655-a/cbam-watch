"""삽화 하나하나. 이름마다 그리는 함수가 있고, 함수는 다 그린 캔버스를 돌려준다.

사실을 전하는 그림이 아니라 그 장이나 메뉴가 무엇에 관한 것인지 알리는 꾸밈이다. 글자, 깃발, 기관의 표장은 넣지 않는다.
"""
from tools.art.iso import bodies, chapters, menus, sectors, spots

SCENES = {**chapters.SCENES, **sectors.SCENES, **menus.SCENES, **spots.SCENES, **bodies.SCENES}
