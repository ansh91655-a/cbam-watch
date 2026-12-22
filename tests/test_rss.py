"""RSS로 새 글을 알려 주는 출처(tools/collect/rss.py)와, 싣지 않기로 한 출처를 가리는 일(tools/publish/shelf.py)."""
import unittest

from tools.collect import rss
from tools.publish import shelf

FEED = """<?xml version="1.0" encoding="utf-8"?><rss version="2.0"><channel><title>신문</title><link>https://news.example</link>
<item><title><![CDATA[충남도, 전국 첫 ‘CBAM 대응 지원 조례’ 제정]]></title><link>http://www.news.example/view?idx=1&amp;page=2</link><pubDate>2026-12-22 15:22:09</pubDate></item>
<item><title>유럽 &quot;탄소국경&quot; 시행</title><link>https://www.news.example/view?idx=2</link><pubDate>Tue, 8 Dec 2026 09:00:00 +0900</pubDate></item>
<item><title>고철값 하락</title><link>https://www.news.example/view?idx=3</link><description>CBAM 언급은 본문에만</description></item>
</channel></rss>"""


class Rss(unittest.TestCase):
    def setUp(self):
        self.found, self.counts = rss.entries({"filter": True}, FEED, ["CBAM", "탄소국경"])

    def test_only_titles_with_the_words_are_taken(self):
        self.assertEqual([row["text"] for row in self.found], ["충남도, 전국 첫 ‘CBAM 대응 지원 조례’ 제정", '유럽 "탄소국경" 시행'])
        self.assertEqual(self.counts["links"], 3)

    def test_addresses_are_https_and_dates_are_read_in_both_forms(self):
        self.assertEqual(self.found[0]["url"], "https://www.news.example/view?idx=1&page=2")
        self.assertEqual([row["published"] for row in self.found], ["2026-12-22", "2026-12-08"])
        self.assertEqual(rss.day("어제"), "")


class Shelf(unittest.TestCase):
    def test_items_of_an_unlisted_source_are_left_out(self):
        items = [{"id": "a", "sourceCode": "paid"}, {"id": "b", "sourceCode": "free"}, {"id": "c"}]
        self.assertEqual([item["id"] for item in shelf.visible(items, {"paid"})], ["b", "c"])
        self.assertFalse(shelf.listed({"listed": False}))
        self.assertTrue(shelf.listed({}))

    def test_the_paid_magazine_is_neither_collected_nor_listed(self):
        self.assertIn("carbon-pulse", shelf.hidden())


if __name__ == "__main__":
    unittest.main()
