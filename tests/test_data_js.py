"""게시 자료 읽기(site/js/data.js): 받지 못한 것을 받은 것으로 치지 않는지. 화면이 그렇게 알리는지는 화면 점검(tools/sitecheck/checks/visit.mjs)이 본다."""
import json
import shutil
import subprocess
import unittest

RUN = """
let answer = () => Promise.reject(new Error("끊김"));
const asked = [];
globalThis.fetch = (url) => { asked.push(url); return answer(); };
const data = await import("./site/js/data.js");
const seen = { first: await data.items(), missed: data.missed("items") };
answer = () => Promise.resolve({ ok: false, status: 503, json: () => Promise.resolve({}) });
seen.busy = await data.items(); seen.stillMissed = data.missed("items");
answer = () => Promise.resolve({ ok: true, json: () => Promise.resolve({ items: [{ id: "a" }] }) });
seen.again = await data.items(); seen.missedAfter = data.missed("items");
await data.items();
seen.asked = [...asked];
let made = 0;
const both = data.once(["items", "terms"], () => Promise.all([data.items(), data.terms()]).then(() => { made += 1; return made; }));
answer = () => Promise.reject(new Error("끊김"));
await both();
answer = () => Promise.resolve({ ok: true, json: () => Promise.resolve({ terms: [] }) });
await both(); await both();
seen.made = made;
console.log(JSON.stringify(seen));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없으면 시험하지 않는다")
class DataTest(unittest.TestCase):
    def test_data_that_did_not_arrive_is_asked_for_again(self):
        done = subprocess.run(["node", "--input-type=module", "-e", RUN], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr[-1500:])
        seen = json.loads(done.stdout)
        self.assertEqual((seen["first"], seen["missed"]), ([], True))
        self.assertEqual((seen["busy"], seen["stillMissed"]), ([], True))         # 서버가 잘못된 답을 준 것도 받지 못한 것이다
        self.assertEqual((seen["again"], seen["missedAfter"]), ([{"id": "a"}], False))
        self.assertEqual(seen["made"], 2)                                         # 받지 못한 자료로 만든 것은 버리고, 다 받은 뒤에는 한 번만 만든다
        self.assertEqual(seen["asked"], ["data/items.json"] * 3)                  # 받은 뒤에는 다시 묻지 않는다


if __name__ == "__main__":
    unittest.main()
