"""같은 일을 적은 일정을 하나로 묶는 것(tools/publish/event_merge.py)."""
import json
import pathlib
import unittest

from tools.publish import derive, duties, event_merge, source_names


def row(title, kind="시행", date="2027-01-01", link="", note="", **more):
    return {"date": date, "title": title, "kind": kind, "link": link or f"https://example.eu/{abs(hash(title))}", "note": note, "sourceName": f"출처 {title[:4]}", **more}


class WordsTest(unittest.TestCase):
    def test_particles_and_plain_words_are_dropped(self):
        self.assertEqual(event_merge.words("아이슬란드·노르웨이에 CBAM 적용 시작"), {"아이슬란드", "노르웨이", "적용"})
        self.assertEqual(event_merge.words("영국 CBAM 등록 개시"), {"영국", "등록"})


class SameTest(unittest.TestCase):
    def test_the_same_matter_under_other_names_is_one(self):
        for one, other in (("노르웨이와 아이슬란드에 CBAM 적용 시작", "아이슬란드·노르웨이에 CBAM 적용 시작"),
                           ("노르웨이와 아이슬란드의 CBAM 전면 적용", "아이슬란드와 노르웨이에 CBAM 적용 시작"),
                           ("노르웨이·아이슬란드 경제운영자의 CBAM 승인 신청 기한", "노르웨이·아이슬란드 경제운영자의 CBAM 신청서 제출 기한")):
            self.assertTrue(event_merge.same(row(one), row(other)), (one, other))

    def test_different_matters_of_one_day_stay_apart(self):
        for one, other in (("영국 CBAM 적용 시작", "아이슬란드·노르웨이에 CBAM 적용 시작"), ("영국 CBAM 적용 시작", "영국 CBAM 기록 보관 시작"),
                           ("CBAM 인증서 판매 시작", "탄소가격 인증보고서의 CBAM 등록부 발행 시작"), ("검증기관의 다음 해 검증 계획 통지", "독립된 자의 다음 해 인증 계획 통지"),
                           ("2026년분 신고 기한", "2027년분 신고 기한")):
            self.assertFalse(event_merge.same(row(one), row(other)), (one, other))

    def test_other_days_prices_and_two_duties_are_never_folded(self):
        self.assertFalse(event_merge.same(row("영국 CBAM 적용 시작"), row("영국 CBAM 적용 시작", date="2028-01-01")))
        self.assertFalse(event_merge.same(row("2026년 4분기 CBAM 인증서 가격 게시", "가격"), row("2026년 4분기 CBAM 인증서 가격 게시", "가격")))
        self.assertFalse(event_merge.same(row("영국 CBAM 적용 시작", duty="a"), row("영국 CBAM 적용 시작", duty="b")))


    def test_the_start_of_one_law_is_one_whatever_it_is_called(self):
        law = "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32026R2865"
        named, plain = row("이행규정(EU) 2026/2865(CBAM 기본값 개정) 적용", link=law), row("기본값 개정 규정 적용", "입법", link=law)
        self.assertTrue(event_merge.same(named, plain))
        self.assertFalse(event_merge.same(named, {**plain, "date": "2026-12-29"}))
        self.assertFalse(event_merge.same(named, {**plain, "link": law.replace("2865", "1740")}))
        self.assertFalse(event_merge.same(named, row("신고서 제출 기한", "기한", link=law)))   # 같은 법령이 정한 같은 날의 다른 일


class MergeTest(unittest.TestCase):
    def test_the_best_grounded_one_stays_and_names_the_other_sources(self):
        rows = [row("노르웨이와 아이슬란드의 CBAM 전면 적용", link="https://a.eu", note="짧은 설명"), row("아이슬란드·노르웨이에 CBAM 적용 시작", "입법", link="https://b.eu", note="아주 긴 설명이 붙어 있는 일정", rule="eea"),
                row("노르웨이와 아이슬란드에 CBAM 적용 시작", link="https://a.eu", note="가"), row("영국 CBAM 적용 시작", link="https://c.eu")]
        kept, folded = event_merge.merge(rows)
        self.assertEqual((len(kept), folded), (2, 2))
        first = next(one for one in kept if "노르웨이" in one["title"])
        self.assertEqual((first["title"], first["rule"]), ("노르웨이와 아이슬란드의 CBAM 전면 적용", "eea"))   # 시행이 입법보다 앞서고, 규제로 가는 길은 남는다
        self.assertEqual([one["link"] for one in first["also"]], ["https://b.eu"])                             # 같은 원문은 두 번 적지 않는다
        self.assertNotIn("also", next(one for one in kept if "영국" in one["title"]))
        self.assertNotIn("also", rows[0])                                                                    # 받은 것은 그대로다

    def test_a_duty_with_its_provision_comes_first(self):
        kept, _ = event_merge.merge([row("CBAM 인증서 판매 시작", "기한", note="긴 설명 " * 9), row("CBAM 인증서 판매 시작", duty="eu-certificate-sale")])
        self.assertEqual([one.get("duty") for one in kept], ["eu-certificate-sale"])


class RepositoryTest(unittest.TestCase):
    def test_the_calendar_shows_each_matter_once(self):
        """저장소의 일정과 의무 일정을 사이트처럼 합쳤을 때, 같은 날에 같은 일이 두 번 남지 않는다."""
        read = lambda name: json.loads(pathlib.Path(name).read_text(encoding="utf-8"))
        book = read("data/duties.json")
        rows = derive.events(source_names.rename_rows(read("data/events.json")["events"], {}), read("data/prices.json"), read("data/regulations.json"))
        rows = [one for one in rows if not duties.superseded(one, book)] + duties.events(book)
        kept, _ = event_merge.merge(rows)
        left = [(one["title"], other["title"]) for at, one in enumerate(kept) for other in kept[at + 1:] if event_merge.same(one, other)]
        self.assertEqual(left, [])
        day = [one["title"] for one in kept if one["date"] == "2027-09-30" and "신고" in one["title"]]
        self.assertLessEqual(len(day), 1)                                                                    # 첫 신고 기한은 의무 일정 하나로 나온다


if __name__ == "__main__":
    unittest.main()
