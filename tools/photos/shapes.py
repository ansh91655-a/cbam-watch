"""사진의 쓰임새와 크기, 만들 때의 값. SHAPES는 이름 → (너비, 높이), QUALITY는 이름 → 화질이다. 화면 쪽의 값은 site/js/photo/size.js에 있고 둘이 같은지는 tests/test_photos.py가 본다."""

# hero는 첫 화면의 큰 머리, tall은 그 휴대폰용과 첫 화면의 세로로 긴 칸(바로가기, 부문별 정보), band는 화면 머리 띠, card는 소식 줄과 장·부문·활용 자료의 칸
SHAPES = {"hero": (2000, 1125), "tall": (900, 1200), "band": (2000, 620), "card": (720, 450)}
# 화면 너비를 다 채우는 두 꼴은 짙은 면을 덮고 쓰므로 화질을 조금 낮춰 파일을 줄인다
QUALITY = {"hero": 52, "tall": 74, "band": 66, "card": 74}
WIDTH = 3000   # 원본에서 받아 오는 너비. 좁게 잘라 쓰는 사진은 그만큼 더 크게 받는다(make.py의 wanted_width)
