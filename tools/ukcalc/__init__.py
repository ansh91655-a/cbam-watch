"""영국 CBAM 비용 추정의 자료를 만든다: 품목별 기본값, 분기별 요율, 탄소가격 경감에 쓰는 고시 환율.

모두 받아 둔 영국 정부 문서(tools/archive/ukvalues.py가 collected/archive/pages/uk-values/에 받는다)에서 읽는다.
- pages.py: 받아 둔 문서를 찾아 표와 줄로 읽는다
- defaults.py: 품목별 기본값(안내 문서의 표를 고시의 표와 견준다)
- scope.py: 2026년 재정법 부칙 16의 적용 대상 품목(기본값 표의 품목이 모두 그 안에 있는지 본다)
- rates.py: 부문별 요율(분기마다 새로 공표된다)
- exchange.py: 고시 환율(분기마다 새로 공표된다)
- run.py: 위의 것을 모아 data/ukvalues.json에 적는다. 출처 수집 뒤에 날마다 돈다
화면에 싣는 설명과 근거는 data/ukcalc.json에 있고, 사이트에 싣는 꼴은 tools/publish/ukcalc.py가 만든다.
"""

# 문서에 적힌 부문의 이름 → 자료에서 쓰는 열쇠(EU 비용 추정과 같다)
SECTORS = {"aluminium": "aluminium", "cement": "cement", "fertiliser": "fertilisers", "fertilisers": "fertilisers", "hydrogen": "hydrogen", "iron and steel": "steel"}
KEYS = ("cement", "fertilisers", "steel", "aluminium", "hydrogen")


class Unreadable(Exception):
    """문서의 꼴이 바뀌어 읽지 못한 것"""
