"""화면 모듈과 꾸밈 파일을 하나씩으로 묶는 것(tools/publish/bundle). 묶는 도구는 시늉만 하는 작은 프로그램으로 바꿔 돌린다.
실제로 묶은 사이트가 도는지는 화면 점검(tools/sitecheck)이 브라우저로 본다."""
import os
import pathlib
import re
import stat
import sys
import tempfile
import unittest
from unittest import mock

from tools.publish import bundle, preload
from tools.publish.bundle import styles

PAGE = ('<!doctype html>\n<html><head>\n<link rel="stylesheet" href="assets/fonts/f.css">\n<script src="js/theme.js"></script>\n'
        '<link rel="stylesheet" href="css/tokens.css">\n<link rel="stylesheet" href="css/base.css">\n</head>\n<body>\n'
        '<script type="module" src="js/app.js"></script>\n</body></html>\n')
FILES = {"css/tokens.css": ":root { --a: 1; }", "css/base.css": "/* { */ p { color: red; }", "js/app.js": 'import { a } from "./a.js";\n', "js/a.js": "export const a = 1;\n"}
FAKE = "#!{python}\nimport sys, pathlib\nprint('/*' + ' '.join(sys.argv[2:]) + '*/' + pathlib.Path(sys.argv[1]).read_text())\n"


def site(folder, page=PAGE, **files):
    root = pathlib.Path(folder)
    for path, text in {**FILES, "index.html": page, **files}.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8")
    return root


def tool(folder, text=FAKE):
    file = pathlib.Path(folder) / "tool.py"
    file.write_text(text.format(python=sys.executable), encoding="utf-8")
    file.chmod(file.stat().st_mode | stat.S_IXUSR)
    return mock.patch.dict(os.environ, {"ESBUILD": str(file)})


class BundleTest(unittest.TestCase):
    def test_page_calls_one_script_and_one_style_with_versions(self):
        with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryDirectory() as other, tool(other):
            root = site(folder)
            self.assertEqual(bundle.run(root), (True, ["하나로 묶은 꾸밈 파일: 2", "하나로 묶은 화면 모듈: 2"]))
            text = (root / "index.html").read_text(encoding="utf-8")
            style, script = re.search(r'href="(css/site\.css\?v=[0-9a-f]{10})"', text)[1], re.search(r'<script type="module" src="(js/site\.js\?v=[0-9a-f]{10})"></script>', text)[1]
            self.assertEqual(text, PAGE.replace('<link rel="stylesheet" href="css/tokens.css">\n<link rel="stylesheet" href="css/base.css">\n', f'<link rel="stylesheet" href="{style}">\n')
                             .replace("</head>", f'<link rel="modulepreload" href="{script}">\n</head>').replace('src="js/app.js"', f'src="{script}"'))
            joined = (root / "css/site.css").read_text(encoding="utf-8")
            self.assertLess(joined.index("--a"), joined.index("color: red"))          # 적힌 차례대로
            self.assertIn("--minify-whitespace", joined)
            self.assertIn("--bundle", (root / "js/site.js").read_text(encoding="utf-8"))
            again = site(folder)                                                      # 내용이 같으면 주소도 같고, 달라지면 달라진다
            bundle.run(again)
            self.assertEqual((again / "index.html").read_text(encoding="utf-8"), text)
            bundle.run(site(folder, **{"css/base.css": "p { color: blue; }"}))
            self.assertNotIn(style, (root / "index.html").read_text(encoding="utf-8"))

    def test_without_the_tool_styles_are_still_joined_and_modules_stay_apart(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.dict(os.environ, {"ESBUILD": ""}), mock.patch.object(bundle.tool, "OWN", pathlib.Path("/none")):
            root = site(folder)
            joined, told = bundle.run(root)
            self.assertFalse(joined)
            self.assertEqual(told, ["하나로 묶은 꾸밈 파일: 2", "알림: 화면 모듈 묶기: 묶는 도구(esbuild)가 설치되어 있지 않음"])
            self.assertEqual(preload.inject(root), (2, ""))                           # 나뉜 모듈을 한꺼번에 받게 한다
            self.assertIn('src="js/app.js"', (root / "index.html").read_text(encoding="utf-8"))

    def test_a_failing_tool_leaves_the_modules_apart(self):
        with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryDirectory() as other, tool(other, "#!{python}\nimport sys\nsys.exit('안 됨')\n"):
            joined, told = bundle.run(site(folder))
            self.assertFalse(joined)
            self.assertIn("도구가 오류를 냄: 안 됨", told[1])

    def test_what_cannot_be_joined_is_left_alone(self):
        with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryDirectory() as other, tool(other):
            for files, why in [({"css/base.css": '@import "x.css";'}, "맨 앞에서만"), ({"css/base.css": "p { color: red;"}, "괄호")]:
                page, count, told = styles.join(site(folder, **files), PAGE)
                self.assertEqual((page, count), (PAGE, 0))
                self.assertIn(why, told)
            joined, told = bundle.run(site(folder, **{"js/a.js": "export const a = import.meta.url;\n"}))
            self.assertFalse(joined)
            self.assertIn("js/a.js", told[1])

    def test_the_real_site_can_be_joined(self):
        """실제 화면 파일에 묶지 못하게 하는 것이 없다: 자리로 주소를 셈하는 모듈, 두 번 적은 꾸밈 파일, 맨 앞에서만 듣는 규칙."""
        page = pathlib.Path("site/index.html").read_text(encoding="utf-8")
        self.assertEqual(page.count(preload.MARK), 1)
        names = styles.LINK.findall(page)
        self.assertGreater(len(names), 40)
        self.assertEqual(sorted(names), sorted(f"css/{file.name}" for file in pathlib.Path("site/css").glob("*.css")))   # 빠뜨린 파일도 없다
        for name in names:
            body = re.sub(r"/\*.*?\*/", "", (pathlib.Path("site") / name).read_text(encoding="utf-8"), flags=re.S)
            self.assertIsNone(styles.FIRST_ONLY.search(body), name)
            self.assertEqual(body.count("{"), body.count("}"), name)
        for path in preload.modules("site")[0]:
            self.assertNotRegex((pathlib.Path("site") / path).read_text(encoding="utf-8"), r"\bimport\.meta\b", path)


if __name__ == "__main__":
    unittest.main()
