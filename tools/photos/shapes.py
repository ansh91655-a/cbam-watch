"""사진의 쓰임새와 크기, 만들 때의 값. SHAPES는 이름 → (너비, 높이), QUALITY는 이름 → 화질이다. 화면 쪽의 값은 site/js/photo/size.js에 있고 둘이 같은지는 tests/test_photos.py가 본다."""

# hero는 첫 화면의 큰 머리, tall은 그 휴대폰용과 첫 화면의 세로로 긴 칸(바로가기, 부문별 정보), band는 화면 머리 띠, card는 소식 줄과 장·부문·활용 자료의 칸
# narrow는 band의 휴대폰용이다. 휴대폰은 띠의 가운데만 보이므로 그 부분만 잘라 파일을 줄인다(따로 자리를 적지 않는다: DERIVED)
SHAPES = {"hero": (2000, 1125), "tall": (900, 1200), "band": (2000, 620), "narrow": (900, 620), "card": (720, 450)}
DERIVED = {"narrow": "band"}   # 이름 → 자리를 빌리는 쓰임새. 그 사진의 가운데를 제 너비만큼만 남긴다
# 화면 너비를 다 채우는 꼴은 짙은 면을 덮고 쓰므로 화질을 조금 낮춰 파일을 줄인다
QUALITY = {"hero": 52, "tall": 62, "band": 66, "narrow": 62, "card": 74}
WIDTH = 3000   # 원본에서 받아 오는 너비. 좁게 잘라 쓰는 사진은 그만큼 더 크게 받는다(make.py의 wanted_width)


def wanted(one):
    """사진 하나로 만들 쓰임새들: [(쓰임새, 자르는 자리를 적어 둔 쓰임새)]. 적어 둔 것과, 그것에서 저절로 따라 나오는 것(DERIVED)."""
    return [(shape, shape) for shape in one["cuts"]] + [(shape, source) for shape, source in DERIVED.items() if source in one["cuts"]]
