"""사업자 배출량 보고서 안내(#report): 자료(data/report)의 꼴과 근거, 양식에서 뽑은 품목 목록(tools/publish/report), 화면의 셈(site/js/report)."""
import copy
import json
import re
import shutil
import subprocess
import unittest
from unittest import mock

from tools.check import term_check
from tools.common.jsonio import read_json
from tools.publish import report
from tools.publish.report import evidence, goods, public, shape, versions
from tools.run import reference_health

SCRIPT = r"""
import { readFileSync } from 'node:fs';
import { around, hrefOf, placeOf } from './site/js/report/place.js';
import { facts, look, unpack } from './site/js/report/goods.js';
import { readDone, REPORT_KEY, writeDone } from './site/js/prepare/done.js';
const ids = [...'abcdefghijk'];
const book = unpack(JSON.parse(readFileSync(0, 'utf8')));
const asked = (text) => { const found = look(text, book); return [found.state, found.query, found.codes.length, found.groups.length, found.loose]; };
const box = new Map();
const storage = { getItem: (key) => (box.has(key) ? box.get(key) : null), setItem: (key, value) => box.set(key, String(value)), removeItem: (key) => box.delete(key) };
writeDone(storage, new Set(['a']), REPORT_KEY);
writeDone(storage, new Set(['b']));
const line = [{ id: 'a', title: '첫 시트' }, { id: 'b', title: '둘째 시트' }];
const about = (code) => facts(look(code, book).codes[0], book);
console.log(JSON.stringify({
  places: Object.fromEntries(['', 'b', 'result', 'goods', 'goods.72081000', 'check.steel', 'faq.when', 'z', undefined].map((arg) => [String(arg), placeOf(arg, ids)])),
  hrefs: [hrefOf(), hrefOf('b'), hrefOf('goods', '7208')],
  around: [around(line, { title: '요약본' }, 'a'), around(line, { title: '요약본' }, 'result')].map(({ prev, next }) => [prev && prev.href, next && next.href]),
  look: Object.fromEntries(['', '72', '7208', '7208 10 00', '72081000', 'CN 7208 10 00', '7208.10-1000', '9999', '암모니아', '없는 이름'].map((text) => [text, asked(text)])),
  steel: about('72081000'), cement: about('25231000'), aluminium: about('76011010'),
  done: [[...readDone(storage, REPORT_KEY)], [...readDone(storage)], [...box.keys()]],
}));
"""


class DataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.book = report.load()
        cls.files = versions.pinned(cls.book["guide"])
        cls.table, cls.unnamed = goods.build(cls.files["template"]["file"], cls.book["names"])

    def test_the_published_guide_is_sound(self):
        stop, _ = report.problems(self.book, None, term_check.load())
        self.assertEqual(stop, [])
        self.assertEqual(self.unnamed, [])

    def test_the_goods_of_the_form_match_the_regulation(self):
        self.assertEqual(len(self.table["codes"]), 573)
        self.assertEqual(len({row[0] for row in self.table["codes"]}), 573)
        self.assertEqual({key for key, _ in self.table["sectors"]}, set(shape.SECTORS))
        # 간접배출량을 산정하는 품목: 부속서 II(직접배출량만 산정하는 품목)에 없는 것과 같아야 한다
        annex = read_json("data/cn.json")
        only = [code for entry in annex["current"] if entry.get("directOnly") for code in entry["codes"]]
        for code, _, at, _, _ in self.table["codes"]:
            group = self.table["groups"][at]
            if group["sector"] == "electricity":
                continue
            self.assertEqual(group["indirect"] == "yes", not any(code.startswith(one) for one in only), code)

    def test_a_wrong_quote_is_caught(self):
        book = copy.deepcopy(self.book)
        book["guide"]["lead"]["template"] = ["This sentence is not in the template."]
        book["sheets"]["sheets"][0]["blocks"][0]["rows"][0]["en"] = ["No such field"]
        found, _ = evidence.problems(book, self.files)
        self.assertEqual([what.split(" '")[0] for _, what in found], ["양식에 없는 대목", "양식에 없는 칸 이름"])

    def test_a_wrong_example_value_is_caught(self):
        book = copy.deepcopy(self.book)
        row = next(row for sheet in book["sheets"]["sheets"] for row in (sheet.get("examples") or {}).get("rows", []))
        column = next(name for name in row["cells"] if name != "row")
        row["cells"][column] += 1
        found, _ = evidence.problems(book, self.files)
        self.assertEqual(len(found), 1)
        self.assertIn(f"{column}{row['cells']['row']}", found[0][1])

    def test_wrong_shapes_are_caught(self):
        book = copy.deepcopy(self.book)
        book["sheets"]["sheets"][0]["blocks"][0]["rows"][0]["need"] = "always"
        book["guide"]["faq"][0]["a"] = [{"text": "근거를 적지 않은 답입니다."}]
        book["checklist"]["groups"][0]["items"][0]["sectors"] = ["paper"]
        told = " ".join(what for _, what in shape.problems(book))
        for part in ("need는", "근거(template, manual, laws)가 없음", "모르는 부문"):
            self.assertIn(part, told)

    def test_the_site_gets_no_quotes_but_keeps_the_figures(self):
        shaped = public.shaped(self.book, "site/data/laws")
        text = json.dumps(shaped, ensure_ascii=False)
        self.assertNotIn('"template": [', text)
        self.assertNotIn('"manual": [', text)
        for name, sheet in ((one["id"], one) for one in self.book["sheets"]["sheets"]):
            mine = next(one for one in shaped["sheets"]["sheets"] if one["id"] == name)
            self.assertEqual(mine.get("figure"), sheet.get("figure"), name)       # 그림의 표에도 cells가 있다
        self.assertEqual(set(shaped["guide"]["documents"]), {"template", "manual"})
        self.assertTrue(all(one["url"].startswith("https://taxation-customs.ec.europa.eu/") and "sha" not in one for one in shaped["guide"]["documents"].values()))


class VersionTest(unittest.TestCase):
    GUIDE = {"documents": {"template": {"id": "t", "sha": "aaaaaaaaaaaa", "name": "양식"}, "manual": {"id": "m", "sha": "bbbbbbbbbbbb", "name": "설명서"}}}

    def state(self, **more):
        old = {"sha256": "aaaaaaaaaaaa" + "0" * 52, "date": "2026-12-18", "file": "a.xlsx"}
        docs = {"t": {"id": "t", "filename": "CBAM Operators Emissions Report Template.xlsx", "url": "https://x", "firstSeen": "2026-12-19", "versions": [old]},
                "m": {"id": "m", "filename": "User manual - Operators Emissions Report.pdf", "url": "https://y", "firstSeen": "2026-12-19", "versions": [{"sha256": "bbbbbbbbbbbb" + "0" * 52, "date": "2026-12-18"}]}}
        docs.update(more)
        return {"docs": docs}

    def test_the_pinned_version_is_found_even_after_a_new_one(self):
        state = self.state()
        state["docs"]["t"]["versions"].append({"sha256": "c" * 64, "date": "2027-02-01", "file": "b.xlsx"})
        self.assertEqual(versions.pinned(self.GUIDE, state)["template"]["file"], "a.xlsx")
        self.assertEqual(versions.newer(self.GUIDE, state), [("양식", "새 판을 받음(2027-02-01). 안내를 새 판에 맞춰 고칠 것")])

    def test_a_new_document_with_the_same_kind_of_name_is_told(self):
        self.assertEqual(versions.newer(self.GUIDE, self.state()), [])
        state = self.state(n={"id": "n", "filename": "Operator's Emissions Report Template v1.1.xlsx", "url": "https://z", "firstSeen": "2027-01-20", "versions": []})
        self.assertEqual([name for name, _ in versions.newer(self.GUIDE, state)], ["양식"])

    def test_a_lost_file_stops_the_build(self):
        self.assertIsNone(versions.pinned(self.GUIDE, {"docs": {}})["template"])


class HealthTest(unittest.TestCase):
    """상태 점검이 날마다 보는 것: 법령에서 사라진 대목과, 양식의 새 판."""

    def setUp(self):
        """원문 대장에서 안내가 설명하는 두 문서를, 못박은 판까지만 남긴다. 자동 수집이 새 판을 받아 둔 뒤에도 시험의 답이 같게 한다."""
        self.book, stored = report.load(), read_json(versions.STATE)["docs"]
        self.docs = {}
        for want in self.book["guide"]["documents"].values():
            doc = copy.deepcopy(stored[want["id"]])
            at = next(at for at, one in enumerate(doc["versions"]) if one["sha256"].startswith(want["sha"]))
            self.docs[want["id"]] = {**doc, "versions": doc["versions"][:at + 1]}

    def lines(self):
        with mock.patch.object(versions, "_documents", lambda state=None: self.docs):
            return reference_health.report_lines(self.book)

    def test_the_stored_texts_hold_every_quote(self):
        self.assertEqual(self.lines(), [])

    def test_a_vanished_law_sentence_reaches_the_daily_report(self):
        self.book["guide"]["lead"]["laws"][0]["contains"] = ["No such sentence in the regulation"]
        lines = self.lines()
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("배출량 보고서 안내: guide.lead: 근거 어긋남: 32025R2547 art-10에 없는 대목"), lines[0])

    def test_a_new_version_of_the_form_reaches_the_daily_report(self):
        self.docs[self.book["guide"]["documents"]["template"]["id"]]["versions"].append({"sha256": "f" * 64, "date": "2027-02-01", "file": "new.xlsx"})
        lines = self.lines()
        self.assertEqual(len(lines), 1)
        self.assertIn("새 판을 받음(2027-02-01)", lines[0])

    def test_a_form_posted_under_another_address_reaches_the_daily_report(self):
        known = self.docs[self.book["guide"]["documents"]["template"]["id"]]
        self.docs["other"] = {"id": "other", "filename": known["filename"], "firstSeen": "2027-02-01", "versions": []}
        self.assertTrue(any("다른 주소로 올라온 새 문서" in line and "2027-02-01" in line for line in self.lines()))


@unittest.skipUnless(shutil.which("node"), "node가 없으면 화면의 셈은 시험하지 않는다")
class ScreenTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        book = report.load()
        table, _ = goods.build(versions.pinned(book["guide"])["template"]["file"], book["names"])
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], input=json.dumps(table), capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr[-1500:])
        cls.seen = json.loads(done.stdout)

    def test_addresses(self):
        places = self.seen["places"]
        self.assertEqual([(places[name]["part"], places[name]["value"]) for name in ("", "b", "result", "goods", "goods.72081000", "check.steel", "faq.when")],
                         [("home", ""), ("sheet", "b"), ("result", ""), ("goods", ""), ("goods", "72081000"), ("check", "steel"), ("faq", "when")])
        self.assertFalse(places["z"]["known"])
        self.assertTrue(places["undefined"]["known"])
        self.assertEqual(self.seen["hrefs"], ["#report", "#report-b", "#report-goods.7208"])
        self.assertEqual(self.seen["around"], [["#report", "#report-b"], ["#report-b", None]])

    def test_codes_and_names_are_found(self):
        look = self.seen["look"]
        self.assertEqual(look[""][0], "empty")
        self.assertEqual(look["72"][0], "short")
        self.assertEqual(look["7208"][0], "many")
        for text in ("7208 10 00", "72081000", "CN 7208 10 00"):
            self.assertEqual(look[text][:3], ["one", "72081000", 1], text)
        self.assertEqual(look["7208.10-1000"], ["many", "720810", 1, 0, True])   # 한국의 10자리 코드는 앞 6자리가 같은 것을 보여 준다
        self.assertEqual(look["9999"][0], "none")
        self.assertEqual((look["암모니아"][0], look["암모니아"][3] > 0), ("names", True))
        self.assertEqual(look["없는 이름"][0], "none")

    def test_facts_follow_the_form(self):
        self.assertEqual((self.seen["steel"]["sector"], self.seen["steel"]["indirect"]), ("steel", "precursor"))
        self.assertEqual((self.seen["cement"]["sector"], self.seen["cement"]["indirect"]), ("cement", "yes"))
        self.assertIn("pfc", self.seen["aluminium"]["gases"])
        self.assertTrue(all(row["ko"] and row["en"] for row in self.seen["steel"]["routes"]))

    def test_the_checklist_keeps_its_own_marks(self):
        self.assertEqual(self.seen["done"][:2], [["a"], ["b"]])
        self.assertEqual(len(self.seen["done"][2]), 2)


class SheetNameTest(unittest.TestCase):
    def test_every_cell_label_can_be_read(self):
        """칸의 이름은 엑셀의 자리(K47, D53~F72, 77행)로 적는다."""
        part = re.compile(r"^(?:[A-Z]{1,3}\d+(?:~[A-Z]{1,3}\d+)?|\d+(?:~\d+)?행(?: 이후)?|[A-Z]{1,3}(?:~[A-Z]{1,3})?열)$")
        for sheet in report.load()["sheets"]["sheets"]:
            for block in sheet["blocks"]:
                for row in block["rows"]:
                    for one in row["cell"].split(", "):
                        self.assertRegex(one, part, f"{sheet['id']} {row['cell']}")


if __name__ == "__main__":
    unittest.main()
