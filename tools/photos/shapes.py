"""사진의 쓰임새와 크기, 만들 때의 값: 이름 → (너비, 높이). 화면 쪽의 값은 site/js/photo/size.js에 있고 둘이 같은지는 tests/test_photos.py가 본다."""

# hero는 첫 화면의 큰 머리, tall은 그 휴대폰용, band는 화면 머리 띠, card는 부문·장·길잡이의 칸
SHAPES = {"hero": (2000, 840), "tall": (900, 760), "band": (1500, 480), "card": (720, 450)}
QUALITY = 74
WIDTH = 3000   # 원본에서 받아 오는 너비
