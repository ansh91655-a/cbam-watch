"""공유용 쪽 하나. 미리보기를 만드는 프로그램은 머리(head)의 og: 값을 읽고, 사람이 열면 곧바로 사이트의 그 화면으로 옮겨 간다.

주소의 # 뒤에 적힌 것은 그 화면 안의 자리로 넘긴다: s/law-32023R0956.html#art-7 → #law-32023R0956.art-7, s/cn.html#72081000 → #cn-72081000
"""
import json
from html import escape

PAGE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#101d31">
<title>{title} - {site}</title>
<meta name="description" content="{text}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{site}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{text}">
<meta property="og:url" content="{address}">
<meta property="og:locale" content="ko_KR">
<meta property="og:image" content="{picture}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{title}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="../assets/icon/favicon.svg">
<script>
(function () {{
  var more = location.hash.slice(1);
  location.replace("../#" + {route} + (more ? {joint} + more : ""));
}})();
</script>
<style>
body {{ margin: 0; min-height: 100vh; display: grid; place-content: center; gap: 14px; padding: 24px; background: #101d31; color: #ffffff; font-family: "Pretendard Variable", Pretendard, -apple-system, "Apple SD Gothic Neo", "Malgun Gothic", sans-serif; word-break: keep-all; }}
h1 {{ margin: 0; font-size: 1.4rem; }}
p {{ margin: 0; line-height: 1.6; color: #ccd5e1; }}
a {{ color: #cfdcec; }}
</style>
</head>
<body>
<h1>{title}</h1>
<p>{text}</p>
<p><a href="../#{plain}">{site}에서 보기</a></p>
</body>
</html>
"""


def build(row, base, folder, picture, site):
    """row: { route, title, text }. base: 사이트의 주소(/로 끝난다), picture: 그림의 온전한 주소"""
    route = row["route"]
    script = lambda value: json.dumps(value, ensure_ascii=True).replace("<", "\\u003c")   # 스크립트 안에 넣는 글
    return PAGE.format(title=escape(row["title"]), text=escape(row["text"]), site=escape(site), address=escape(f"{base}{folder}/{route}.html"), picture=escape(picture),
                       route=script(route), joint=script("." if "-" in route else "-"), plain=escape(route))
