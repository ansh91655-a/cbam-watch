"""엑셀 읽기(tools/common/xlsx.py): 메모리에서 만든 작은 파일로 값의 꼴과 줄의 범위, 숨긴 시트, 없는 시트를 본다."""
import io
import unittest
import zipfile

from tools.common.xlsx import Workbook

NS = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
SHEET = f"""<worksheet {NS}><sheetData>
<row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="inlineStr"><is><t>바로 적은 글</t></is></c></row>
<row r="3"><c r="A3"><v>2.5</v></c><c r="B3" t="b"><v>1</v></c><c r="C3" t="str"><f>A1</f><v>계산한 글</v></c><c r="D3" t="e"><v>#N/A</v></c><c r="E3"/><c r="AA3"><v>-1E-2</v></c></row>
<row r="4"><c r="A4"/></row>
<row r="9"><c r="A9" t="s"><v>1</v></c></row>
</sheetData></worksheet>"""


def book(strings=True):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as made:
        made.writestr("xl/workbook.xml", f'<workbook {NS} xmlns:r="{REL}"><sheets><sheet name="첫째" sheetId="1" r:id="rId1"/><sheet name="숨김" sheetId="2" state="hidden" r:id="rId2"/></sheets></workbook>')
        made.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                      '<Relationship Id="rId1" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Target="/xl/worksheets/sheet2.xml"/></Relationships>')
        made.writestr("xl/worksheets/sheet1.xml", SHEET)
        made.writestr("xl/worksheets/sheet2.xml", f'<worksheet {NS}><sheetData><row r="2"><c r="B2"><v>7</v></c></row></sheetData></worksheet>')
        if strings:
            made.writestr("xl/sharedStrings.xml", f'<sst {NS}><si><t>나눠 쓰는 글</t></si><si><r><t>여러 </t></r><r><rPr/><t>서식</t></r><rPh sb="0" eb="1"><t>읽는 소리</t></rPh></si></sst>')
    out.seek(0)
    return out


class WorkbookTest(unittest.TestCase):
    def test_every_kind_of_cell_is_read(self):
        with Workbook(book()) as opened:
            self.assertEqual(opened.names, ["첫째", "숨김"])
            rows = dict(opened.rows("첫째"))
        self.assertEqual(rows[1], {"A": "나눠 쓰는 글", "B": "바로 적은 글"})
        self.assertEqual(rows[3], {"A": 2.5, "B": True, "C": "계산한 글", "D": "#N/A", "AA": -0.01})
        self.assertEqual(rows[9], {"A": "여러 서식"})                      # 서식으로 나뉜 글은 잇고, 읽는 소리는 뺀다
        self.assertNotIn(4, rows)                                          # 빈 줄은 건너뛴다

    def test_only_the_asked_rows_are_returned(self):
        with Workbook(book()) as opened:
            self.assertEqual([number for number, _ in opened.rows("첫째", 2, 5)], [3])
            self.assertEqual([number for number, _ in opened.rows("첫째", 9)], [9])
            self.assertEqual(dict(opened.rows("숨김")), {2: {"B": 7.0}})   # 뿌리에서 시작하는 주소도 읽는다

    def test_a_missing_sheet_is_an_error(self):
        with Workbook(book()) as opened:
            with self.assertRaises(KeyError):
                next(opened.rows("없는 시트"))


if __name__ == "__main__":
    unittest.main()
