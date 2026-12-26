"""사진의 쓰임새와 크기, 만들 때의 값. SHAPES는 이름 → (너비, 높이), QUALITY는 이름 → 화질이다. 화면 쪽의 값은 site/js/photo/size.js에 있고 둘이 같은지는 tests/test_photos.py가 본다."""

# hero는 첫 화면의 큰 머리, tall은 그 휴대폰용과 첫 화면의 세로로 긴 칸(바로가기, 부문별 정보), band는 화면 머리 띠, card는 소식 줄과 장·부문·활용 자료의 칸
# 큰 화면(언제 주는지는 site/js/photo/size.js의 BIG)에는 늘어나 흐려지지 않도록 더 큰 것을 준다: herobig, bandbig, 그리고 첫 화면의 주요 소식처럼 크게 놓는 소식 사진 cardbig
# 큰 화면의 첫 화면은 옆으로 길어서 herobig은 hero보다 납작하다. 보이지 않을 위아래를 빼면 원본을 덜 좁혀 자를 수 있다
# narrow는 band의 휴대폰용이다. 휴대폰은 띠의 가운데만 보이므로 그 부분만 잘라 파일을 줄인다
SHAPES = {"hero": (2000, 1125), "herobig": (2880, 1216), "tall": (900, 1200), "band": (2000, 620), "bandbig": (2880, 620), "narrow": (900, 620), "card": (720, 450), "cardbig": (1200, 750)}
DERIVED = {"narrow": "band", "herobig": "hero", "bandbig": "band"}   # 이름 → 자리를 빌리는 쓰임새. 제 자리를 따로 적어 두었으면(cuts) 그것을 쓴다
MIDDLE = {"narrow"}   # 빌린 꼴로 자른 다음 그 가운데를 제 너비만큼만 남기는 것. 나머지는 빌린 자리를 가운데에 두고 제 꼴로 자른다
# 화면 너비를 다 채우는 꼴은 짙은 면을 덮고 쓰므로 화질을 조금 낮춰 파일을 줄인다
QUALITY = {"hero": 52, "herobig": 72, "tall": 62, "band": 66, "bandbig": 66, "narrow": 62, "card": 74, "cardbig": 72}
WIDTH = 3000   # 원본에서 받아 오는 너비. 좁게 잘라 쓰는 사진은 그만큼 더 크게 받는다(make.py의 wanted_width)


def wanted(one):
    """사진 하나로 만들 쓰임새들: [(쓰임새, 자르는 자리를 적어 둔 쓰임새)]. 적어 둔 것과, 그것에서 저절로 따라 나오는 것(DERIVED)."""
    return [(shape, shape) for shape in one["cuts"]] + [(shape, source) for shape, source in DERIVED.items() if source in one["cuts"] and shape not in one["cuts"]]
