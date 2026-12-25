"""EU 공식 질의응답 찾기(#qa): 자료의 검사와 공개용 모양(tools/publish/qa.py), 질문을 고르는 셈(site/js/qa/find.js)."""
import copy
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.common.jsonio import read_json, write_json
from tools.publish import qa
from tools.run import reference_health

ACT = {"parts": [
    {"id": "front", "kind": "cover", "blocks": [["Questions and answers", ""], ["Last updated on 15 October 2026", "2026년 10월 15일 갱신"]]},
    {"id": "sec-2", "kind": "section", "level": 1, "label": "2", "title": "Declarations", "titleKo": "신고", "blocks": []},
    {"id": "sec-2-5", "kind": "section", "level": 2, "label": "2.5", "title": "When is the declaration due?", "titleKo": "신고서는 언제 제출하는가?",
     "blocks": [["By 30 September of the following year.", "다음 해 9월 30일까지 제출해야 한다."], ["At least 50 tonnes.", "50톤 이상이다."]]},
    {"id": "sec-2-6", "kind": "section", "level": 2, "label": "2.6", "title": "Who declares?", "titleKo": "누가 신고하는가?", "blocks": [["The importer.", "수입자이다."]]},
]}
BODY = {
    "asOf": "2026-12-26",
    "roles": [{"key": "operator", "name": "제3국 사업자", "about": "EU 밖의 사업장에서 제품을 생산하는 기업입니다."}, {"key": "importer", "name": "EU 수입자", "about": "EU로 제품을 수입하는 기업입니다."}],
    "sectors": [{"key": "steel", "name": "철강"}], "names": {"2": "신고서와 등록부"}, "first": ["2-5"],
    "items": [
        {"sec": "2-5", "of": "", "short": "다음 해 9월 30일까지 제출해야 합니다.", "roles": ["importer"], "sectors": []},
        {"sec": "2-6", "of": "", "short": "수입자가 신고합니다.", "roles": [], "sectors": ["steel"], "later": {"text": "대리인도 신고할 수 있습니다.", "rule": "act", "basis": "제5조"}},
    ],
}


def stamped(**changes):
    body = copy.deepcopy(BODY)
    qa.restamp(body, ACT)
    body["items"][0].update(changes)
    return body


SCRIPT = r"""
import { ALL, hrefOf, matrix, pick, placeOf, sizeOf, starters } from './site/js/qa/find.js';
const item = (id, roles, sectors, rest = {}) => ({ id, no: id.replace('-', '.'), q: `질문 ${id}`, en: `Question ${id}`, roles, sectors, short: '짧은 답입니다.', ...rest });
const book = { roles: [{ key: 'operator', name: '사업자' }, { key: 'verifier', name: '검증기관' }], sectors: [{ key: 'steel', name: '철강' }], first: ['2-1', '9-9', '1-1'],
  sections: [{ key: 's1', no: '1', name: '일반', items: [item('1-1', [], []), item('1-2', ['operator'], ['steel'], { short: '중고 제품도 대상입니다.' })] }, { key: 's2', no: '2', name: '검증', items: [item('2-1', ['verifier'], [])] }] };
const ids = (sections) => sections.flatMap((section) => section.items.map((one) => one.id));
const table = matrix(book);
console.log(JSON.stringify({
  places: ['', 'operator.s1.steel', 'steel.operator', 's2', 'q1-2', 'none', 'q7-7'].map((arg) => hrefOf(placeOf(arg, book))),
  all: ids(pick(book, ALL)), operator: ids(pick(book, { ...ALL, role: 'operator' })), steel: ids(pick(book, { ...ALL, sector: 'steel' })), chapter: pick(book, { ...ALL, section: 's2' }).map((one) => one.key),
  said: ids(pick(book, ALL, '중고  제품')), joined: ids(pick(book, ALL, '중고제품')), number: ids(pick(book, ALL, '2.1')), body: [ids(pick(book, ALL, '석회석')), ids(pick(book, ALL, '석회석', { '2-1': '석회석을 쓴다' }))],
  narrow: [matrix(book, { ...ALL, sector: 'steel' }).total, matrix(book, { ...ALL, role: 'operator' }, '중고').total],
  table: [table.columns.map((one) => one.name), table.rows.map((row) => row.cells), table.total, table.most], size: sizeOf(pick(book, ALL)), first: starters(book).map((one) => one.id),
}));
"""


class QaDataTest(unittest.TestCase):
    def test_our_data_is_complete_and_matches_the_stored_document(self):
        body = read_json(qa.SOURCE, None)
        rules = {rule["id"] for rule in read_json("data/regulations.json", {})["regulations"]}
        self.assertEqual(qa.blocking(qa.problems(body, None, rules)), [])
        self.assertEqual({one["key"] for one in body["roles"]}, {"operator", "importer", "agent", "verifier"})
        self.assertTrue({item["sec"] for item in body["items"]} >= set(body["first"]))

    def test_problems_name_what_is_wrong(self):
        self.assertEqual(qa.problems(stamped(), ACT, {"act"}), [])
        wrong = {
            "목록에 없는 것": {"roles": ["nobody"]},
            "답에 없는 날짜나 수: 100톤": {"short": "100톤 이상이면 제출해야 합니다."},
            "글이 김": {"short": "가" * 131 + "입니다."},
        }
        for expected, change in wrong.items():
            self.assertTrue(any(expected in what for _, what in qa.problems(stamped(**change), ACT, {"act"})), expected)
        self.assertTrue(any("없는 규제: act" in what for _, what in qa.problems(stamped(), ACT, {"other"})))
        self.assertTrue(qa.blocking(qa.problems({"items": None})))

    def test_changed_answer_loses_its_short_line_but_does_not_stop_the_build(self):
        act = copy.deepcopy(ACT)
        act["parts"][2]["blocks"][0][0] = "By 31 October of the following year."
        act["parts"].append({**act["parts"][3], "id": "sec-2-7", "label": "2.7"})
        found = qa.problems(stamped(), act, {"act"})
        self.assertEqual([where for where, _ in found], ["질문 2.5", "질문 2.7"])
        self.assertEqual(qa.blocking(found), [])
        self.assertEqual(qa.drifted(stamped(), act), found)
        rows = qa.public(stamped(), act, {"act": "개정안"})["sections"][0]["items"]
        self.assertEqual([("short" in row) for row in rows], [False, True, False])

    def test_public_shape(self):
        made = qa.public(stamped(), ACT, {"act": "개정안"})
        self.assertEqual((made["updated"], made["size"], made["first"]), ("2026-10-15", 2, ["2-5"]))
        section = made["sections"][0]
        self.assertEqual((section["key"], section["no"], section["name"]), ("s2", "2", "신고서와 등록부"))
        self.assertEqual(section["items"][0], {"id": "2-5", "no": "2.5", "q": "신고서는 언제 제출하는가?", "en": "When is the declaration due?", "roles": ["importer"], "sectors": [], "short": "다음 해 9월 30일까지 제출해야 합니다."})
        self.assertEqual(section["items"][1]["later"], {"text": "대리인도 신고할 수 있습니다.", "href": "#rules-act", "name": "개정안"})   # 확인한 곳(basis)은 싣지 않는다

    def test_write_needs_the_document_and_leaves_no_file_when_broken(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(qa.write(folder, {})[0], 0)   # 규정 원문이 아직 없다
            write_json(Path(folder) / "laws" / "qa.json", ACT)
            with mock.patch.object(qa, "read_json", side_effect=lambda path, default=None: stamped() if str(path) == qa.SOURCE else read_json(path, default)):
                self.assertEqual(qa.write(folder, {"act": "개정안"}), (2, []))
                self.assertTrue((Path(folder) / "qa.json").exists())
                (Path(folder) / "qa.json").unlink()
                self.assertEqual(qa.write(folder, {})[0], 0)
                self.assertFalse((Path(folder) / "qa.json").exists())

    def test_health_report_tells_which_answers_to_read_again(self):
        self.assertEqual(reference_health.qa_lines(stamped(), ACT), [])
        lines = reference_health.qa_lines(BODY, ACT)   # of가 비어 있으면 아직 맞춰 보지 않은 것이다
        self.assertEqual(len(lines), 2)
        self.assertIn("질문 2.5", lines[0])


@unittest.skipUnless(shutil.which("node"), "node가 없음")
class QaFindTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seen = json.loads(subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True, check=True).stdout)

    def test_addresses_are_read_in_any_order(self):
        self.assertEqual(self.seen["places"], ["#qa", "#qa-operator.s1.steel", "#qa-operator.steel", "#qa-s2", "#qa-q1-2", "#qa", "#qa"])

    def test_picking(self):
        seen = self.seen
        self.assertEqual((seen["all"], seen["size"]), (["1-1", "1-2", "2-1"], 3))
        self.assertEqual(seen["operator"], ["1-1", "1-2"])   # 역할이 적히지 않은 질문은 누구에게나 보인다
        self.assertEqual((seen["steel"], seen["chapter"]), (["1-2"], ["s2"]))
        self.assertEqual((seen["said"], seen["joined"], seen["number"]), (["1-2"], ["1-2"], ["2-1"]))   # 띄어쓰기는 가리지 않는다
        self.assertEqual(seen["body"], [[], ["2-1"]])        # 답의 전문을 읽은 뒤에는 그 안에서도 찾는다

    def test_table_and_first_questions(self):
        self.assertEqual(self.seen["table"], [["전체", "사업자", "검증기관"], [[2, 2, 1], [1, 0, 1]], [3, 2, 2], 2])
        self.assertEqual(self.seen["narrow"], [[1, 1, 0], [1, 1, 0]])   # 부문과 찾는 말에 맞는 질문만 센다
        self.assertEqual(self.seen["first"], ["2-1", "1-1"])   # 없는 번호는 건너뛴다


if __name__ == "__main__":
    unittest.main()
