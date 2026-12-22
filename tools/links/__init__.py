"""사이트에 실린 바깥 링크가 아직 열리는지 주마다 본다(.github/workflows/links.yml).

- gather.py: 지어 낸 사이트의 자료에서 바깥 주소와 그 주소가 놓인 자리를 모은다.
- visit.py: 주소 하나를 열어 열리는지, 없어졌는지, 알 수 없는지 가른다.
- run.py: 모은 주소를 사이트마다 차례로 열어 보고 결과(collected/links.json)를 적는다.
없어진 링크는 실행 확인(tools/run/links_health.py)이 월요일에 알리고, 주간 작업이 새 주소로 고친다.
"""
