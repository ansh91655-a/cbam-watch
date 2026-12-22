"""링크를 공유할 때 뜨는 미리보기 그림과 아이콘: 화면의 머리가 가리키는 파일이 있고 크기가 맞는지 본다.

카카오톡은 주소가 같은 그림을 다시 받지 않는다. 그림을 고치면서 이름을 그대로 두면 옛 그림이 계속 보이므로, 화면의 머리와 그림을 찍는 도구가 같은 이름을 쓰는지도 본다.
"""
import json
import pathlib
import re
import struct
import unittest

SITE = pathlib.Path("site")
HOME = "https://ansh91655-a.github.io/cbam-watch/"


def png_size(path):
    head = path.read_bytes()[:24]
    return struct.unpack(">II", head[16:24]) if head[:8] == b"\x89PNG\r\n\x1a\n" else None


class ShareCard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.head = (SITE / "index.html").read_text(encoding="utf-8").split("</head>")[0]
        cls.meta = dict(re.findall(r'<meta property="(og:[\w:]+)" content="([^"]*)">', cls.head))

    def test_the_picture_exists_and_has_the_name_the_export_tool_writes(self):
        address = self.meta["og:image"]
        self.assertTrue(address.startswith(HOME), address)
        path = SITE / address[len(HOME):]
        self.assertTrue(path.is_file(), path)
        self.assertLess(path.stat().st_size, 500_000)
        tool = pathlib.Path("tools/art/export.mjs").read_text(encoding="utf-8")
        self.assertEqual(path.name, re.search(r'SHARE = "([^"]+)"', tool)[1])
        self.assertEqual((self.meta["og:image:width"], self.meta["og:image:height"]), ("1200", "630"))

    def test_the_words_match_the_page_description(self):
        self.assertEqual(self.meta["og:description"], re.search(r'<meta name="description" content="([^"]*)">', self.head)[1])
        self.assertEqual(self.meta["og:url"], HOME)

    def test_every_icon_exists_in_the_size_it_claims(self):
        links = re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*href="([^"]+)"', self.head)
        self.assertGreaterEqual(len(links), 3)
        for link in links:
            self.assertTrue((SITE / link).is_file(), link)
        manifest = json.loads((SITE / "site.webmanifest").read_text(encoding="utf-8"))
        for icon in manifest["icons"]:
            wide, high = map(int, icon["sizes"].split("x"))
            self.assertEqual(png_size(SITE / icon["src"]), (wide, high), icon["src"])


if __name__ == "__main__":
    unittest.main()
