"""글마다의 공유 미리보기(tools/publish/share, sources/share.json, site/js/share/address.js, site/js/ui/share.js)를 확인한다."""
import json
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser

from tools.common.jsonio import read_json
from tools.publish import share
from tools.publish.share import entries, page

BOOK = read_json(share.SOURCE, None)


class Head(HTMLParser):
    """쪽의 og: 값과 본문의 링크"""

    def __init__(self, text):
        super().__init__()
        self.meta, self.links, self.scripts, self._in = {}, [], [], False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        row = dict(attrs)
        if tag == "meta":
            self.meta[row.get("property") or row.get("name")] = row.get("content")
        if tag == "a":
            self.links.append(row.get("href"))
        self._in = tag == "script"

    def handle_data(self, data):
        if self._in:
            self.scripts.append(data)


def built(route, title="제목", text="설명"):
    return page.build({"route": route, "title": title, "text": text}, base="https://example.org/site/", folder="s", picture="https://example.org/site/assets/share/1/news.jpg", site="CBAM 규제동향")


class SettingsTest(unittest.TestCase):
    def test_the_settings_and_the_pictures_agree(self):
        self.assertEqual(share.problems(BOOK), [])

    def test_a_missing_picture_and_a_wrong_name_are_told(self):
        broken = json.loads(json.dumps(BOOK))
        broken["version"] = 999
        broken["topics"]["korea"] = "no-such-picture"
        told = " ".join(what for _, what in share.problems(broken))
        self.assertIn("그림 파일이 없음", told)
        self.assertIn("없는 그림을 가리킴: no-such-picture", told)

    def test_every_topic_chapter_group_and_sector_has_its_picture(self):
        keys = {one["key"] for one in BOOK["pictures"]}
        self.assertEqual(set(BOOK["topics"]), {one["code"] for one in read_json("data/topics.json", {})["topics"]})
        self.assertEqual(set(BOOK["groups"]), {one["code"] for one in read_json("data/regulations.json", {})["groups"]})
        for number, chapter in enumerate(read_json("data/handbook.json", {})["chapters"], 1):
            one = next((row for row in BOOK["pictures"] if row["key"] == f"handbook-{chapter['id']}"), None)
            self.assertIsNotNone(one, chapter["id"])
            self.assertEqual((one["kicker"], " ".join(one["title"])), (f"해설서 {number}장", chapter["title"]), "장의 제목이나 차례가 바뀌면 그림을 다시 찍는다")
        for sector in read_json("sources/sectors.json", {})["sectors"]:
            self.assertIn(f"sector-{sector['key']}", keys)

    def test_pictures_are_the_size_the_pages_say(self):
        from PIL import Image
        photos = {one["id"]: one for one in read_json("sources/photos.json", {})["photos"]}
        for one in BOOK["pictures"]:
            with Image.open(pathlib.Path("site") / share.picture_path(BOOK, one["key"])) as image:
                self.assertEqual(image.size, (1200, 630), one["key"])
            if "photo" in one:   # 사진이 없는 그림은 점 지도를 깐다(tools/art/share-back.js)
                self.assertTrue({"hero", "band"} & set(photos[one["photo"]]["cuts"]), one["key"])


class EntryTest(unittest.TestCase):
    def test_text_is_cut_at_a_sentence_end(self):
        first = "유럽의회가 개정안을 채택했습니다."
        self.assertEqual(entries.shorten(first + " " + "이 개정안은 이사회의 채택을 거쳐 관보에 게재되면 시행됩니다. " * 4), entries.shorten(first + " 이 개정안은 이사회의 채택을 거쳐 관보에 게재되면 시행됩니다. 이 개정안은 이사회의 채택을 거쳐 관보에 게재되면 시행됩니다."))
        long = "가나다라 " * 60
        self.assertTrue(entries.shorten(long).endswith("…"))
        self.assertLessEqual(len(entries.shorten(long)), entries.LIMIT)
        self.assertEqual(entries.shorten(None), "")

    def test_withdrawn_and_title_only_news_have_no_page(self):
        items = [{"id": "20261222-a-1", "title": "실린 소식", "summary": "요약입니다.", "topic": "korea"}, {"id": "20261222-a-2", "title": "내린 소식", "withdrawn": True}, {"id": "20261222-a-3", "title": "한 줄", "brief": True}]
        rows = entries.news(items, BOOK, [{"code": "korea", "name": "국내 동향", "about": "설명"}])
        self.assertEqual([row["route"] for row in rows], ["news-korea", "item-20261222-a-1"])
        self.assertEqual(rows[1]["picture"], BOOK["topics"]["korea"])


class PageTest(unittest.TestCase):
    def test_what_a_chat_room_reads(self):
        head = Head(built("item-20261222-a-1", "\"따옴표\" & <기호>가 든 제목", "한 줄 설명"))
        self.assertEqual(head.meta["og:title"], "\"따옴표\" & <기호>가 든 제목")
        self.assertEqual(head.meta["og:description"], "한 줄 설명")
        self.assertEqual(head.meta["og:url"], "https://example.org/site/s/item-20261222-a-1.html")
        self.assertTrue(head.meta["og:image"].startswith("https://"))
        self.assertEqual(head.meta["robots"], "noindex, nofollow")           # 검색 엔진에는 드러내지 않는다
        self.assertEqual(head.links, ["../#item-20261222-a-1"])               # 스크립트를 끈 사람도 갈 수 있다

    def test_a_title_cannot_break_out_of_the_page(self):
        text = built("rules-uk-cbam", "</title><script>alert(1)</script>", "</script>")
        self.assertEqual(text.count("<script>"), 1)
        self.assertNotIn("alert(1)</script>", text)

    @unittest.skipUnless(shutil.which("node"), "node가 없으면 옮겨 가는 주소는 시험하지 않는다")
    def test_the_page_sends_the_reader_to_the_screen(self):
        def sent(route, more):
            script = "".join(Head(built(route)).scripts)
            code = f"let out = ''; const location = {{ hash: {json.dumps(more)}, replace: (to) => {{ out = to; }} }};\n{script}\nconsole.log(out);"
            return subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout.strip()
        self.assertEqual(sent("item-20261222-a-1", ""), "../#item-20261222-a-1")
        self.assertEqual(sent("law-32023R0956", "#art-7.2"), "../#law-32023R0956.art-7.2")
        self.assertEqual(sent("handbook-defaults", "#markup"), "../#handbook-defaults.markup")
        self.assertEqual(sent("cn", "#72081000"), "../#cn-72081000")


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면의 셈은 시험하지 않는다")
class AddressTest(unittest.TestCase):
    def test_every_screen_gives_an_address_that_opens_it(self):
        listed = {"folder": "s", "pages": {"item": [], "rules": ["uk-cbam"], "handbook": ["defaults"], "law": ["32023R0956"], "cn": [], "calendar": []}}
        asked = ["#item-20261222-a-1", "#rules-uk-cbam", "#rules-recent-90", "#handbook-defaults.markup", "#handbook-all", "#law-32023R0956.art-7.2", "#cn-72081000", "#cn", "#calendar-2027", "#search-기본값", "#pdf-guide-3.p12", ""]
        code = f"const {{ sharePath }} = await import('./site/js/share/address.js'); console.log(JSON.stringify({json.dumps(asked)}.map((hash) => sharePath(hash, {json.dumps(listed)}))));"
        got = json.loads(subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True, check=True).stdout)
        self.assertEqual(got, ["s/item-20261222-a-1.html", "s/rules-uk-cbam.html", "s/rules.html#recent-90", "s/handbook-defaults.html#markup", "s/handbook.html#all", "s/law-32023R0956.html#art-7.2",
                               "s/cn.html#72081000", "s/cn.html", "s/calendar.html#2027", None, None, None])

    def test_menus_in_the_settings_are_the_menus_of_the_site(self):
        code = "const { allScreens } = await import('./site/js/nav/map.js'); console.log(JSON.stringify(allScreens().map((one) => one.view)));"
        views = json.loads(subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True, check=True).stdout)
        self.assertEqual(sorted(one["route"] for one in BOOK["screens"]), sorted(view for view in views if view != "home"))


class WriteTest(unittest.TestCase):
    def test_pages_and_the_list_are_written(self):
        with tempfile.TemporaryDirectory() as folder:
            out = pathlib.Path(folder)
            shutil.copytree("site/assets/share", out / "assets/share")
            (out / "data/laws").mkdir(parents=True)
            (out / "data/laws/index.json").write_text(json.dumps({"acts": [{"id": "guide-5a", "group": "guide", "name": "가이던스 5a: 시멘트"}, {"id": "32023R0956", "group": "act", "name": "CBAM 규정", "official": "Regulation (EU) 2023/956"}]}), encoding="utf-8")
            rules = read_json("data/regulations.json", {})
            count, found = share.write(out, [{"id": "20261222-a-1", "title": "소식", "summary": "요약입니다.", "topic": "law"}], rules, read_json("data/handbook.json", {}),
                                       read_json("sources/sectors.json", {})["sectors"], read_json("data/toolkit.json", {})["uses"], read_json("data/topics.json", {})["topics"])
            self.assertEqual(found, [])
            pages = {path.stem for path in (out / "s").glob("*.html")}
            self.assertEqual(len(pages), count)
            for route in ("item-20261222-a-1", "law-32023R0956", "handbook-overview", "rules-uk-cbam", "news", "news-korea", "sector-steel"):
                self.assertIn(route, pages)
            listed = json.loads((out / "data/share.json").read_text(encoding="utf-8"))["pages"]
            self.assertIn("overview", listed["handbook"])
            self.assertEqual(listed["item"], [])
            for name, values in listed.items():
                for value in values:
                    self.assertIn(f"{name}-{value}", pages)
            for path in (out / "s").glob("*.html"):
                meta = Head(path.read_text(encoding="utf-8")).meta
                self.assertTrue(meta["og:title"] and meta["og:description"], path.name)
                self.assertLessEqual(len(meta["og:description"]), 130, path.name)
                local = re.sub(r"^https://[^/]+/[^/]+/", "", meta["og:image"])
                self.assertTrue((out / local).is_file(), local)


if __name__ == "__main__":
    unittest.main()
