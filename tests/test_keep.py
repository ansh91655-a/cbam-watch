"""고른 역할과 보기 방식을 이 브라우저에 기억하는 것(site/js/ui/keep.js, site/js/prepare/role.js)."""
import json
import shutil
import subprocess
import unittest

SCRIPT = r"""
import { recall, remember } from './site/js/ui/keep.js';
import { inOrder, keepRole, startRole } from './site/js/prepare/role.js';
const store = () => { const kept = new Map(); return { getItem: (key) => (kept.has(key) ? kept.get(key) : null), setItem: (key, value) => kept.set(key, String(value)) }; };
const broken = { getItem: () => { throw new Error('막힘'); }, setItem: () => { throw new Error('막힘'); } };
const roles = [{ key: 'declarant' }, { key: 'operator' }, { key: 'verifier' }, { key: 'uk' }];
const shelf = store();
const seen = { order: inOrder(roles).map((one) => one.key), given: roles.map((one) => one.key), first: startRole(roles, shelf), none: startRole([], shelf) };
keepRole('uk', shelf);
seen.kept = startRole(roles, shelf);
seen.other = startRole(roles.slice(0, 2), shelf);   // 기억한 역할이 그 목록에 없으면 처음의 역할
seen.unknown = recall('x', broken);
remember('x', 'latest', broken);
seen.held = [recall('x', broken), recall('x', null), recall('y', shelf)];
console.log(JSON.stringify(seen));
"""


@unittest.skipUnless(shutil.which("node"), "node가 없는 환경에서는 화면 코드를 시험하지 않는다")
class KeepTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = subprocess.run(["node", "--input-type=module", "-e", SCRIPT], capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr)
        cls.seen = json.loads(done.stdout)

    def test_a_first_visitor_sees_the_producer_first(self):
        self.assertEqual(self.seen["order"], ["operator", "declarant", "verifier", "uk"])
        self.assertEqual(self.seen["given"], ["declarant", "operator", "verifier", "uk"])   # 받은 목록의 차례는 그대로다
        self.assertEqual((self.seen["first"], self.seen["none"]), ("operator", ""))

    def test_the_role_seen_last_is_kept(self):
        self.assertEqual((self.seen["kept"], self.seen["other"]), ("uk", "operator"))

    def test_without_a_storage_it_is_kept_until_the_window_closes(self):
        self.assertEqual((self.seen["unknown"], self.seen["held"]), ("", ["latest", "latest", ""]))
