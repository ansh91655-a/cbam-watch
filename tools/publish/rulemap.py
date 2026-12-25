"""규제 화면의 구성도(data/rulemap.json): 기본법에서 갈라지는 갈래와, 갈래마다 놓이는 규제의 짧은 이름.

규제는 빠짐없이 한 번만 놓는다. 구성도에 없는 새 규제는 버리지 않고 '그 밖의 규제' 갈래에 놓으며, 검사가 알린다.
쓰는 법: python -m tools.publish.rulemap
"""
import re
import sys

from tools.common.jsonio import read_json

PATH = "data/rulemap.json"
OTHER = "그 밖의 규제"
MARK = re.compile(r"\((?:안|계획|채택)\)$")   # 이름 끝에 적는 단계. 규제가 시행되면 규제의 이름에서 빠진다


def load():
    return read_json(PATH, {}) or {}


def _pairs(book):
    """구성도에 적은 [규제 id, 짧은 이름]들."""
    return [*book.get("root", {}).get("also", []), *(row for line in book.get("rows", []) for branch in line["branches"] for row in branch["rules"])]


def placed(book):
    """구성도에 놓인 규제 id를 놓인 차례대로."""
    root = book.get("root", {})
    return [one for one in (root.get("rule"), *(row[0] for row in _pairs(book))) if one]


def problems(book, rules):
    names, ids = {rule["id"]: rule["name"] for rule in rules}, placed(book)
    known = set(names)
    found = [f"구성도에 없는 규제: {one}" for one in sorted(known - set(ids))]
    found += [f"자료에 없는 규제가 구성도에 있음: {one}" for one in ids if one not in known]
    found += [f"구성도의 짧은 이름이 옛 단계를 적고 있음: {one} {name}" for one, name in _pairs(book) if (mark := MARK.search(name)) and mark.group(0) not in names.get(one, "")]
    return found + [f"구성도에 두 번 놓임: {one}" for one in sorted({one for one in ids if ids.count(one) > 1})]


def public(book, rules):
    """공개용 구성도. 자료에 없는 규제는 빼고, 구성도에 없는 규제는 끝의 갈래에 놓는다. 기본법이 자료에 없으면 그리지 않는다(None)."""
    names, seen = {rule["id"]: rule["name"] for rule in rules}, set(placed(book))
    if book.get("root", {}).get("rule") not in names:
        return None
    known = lambda pairs: [{"id": one, "name": name} for one, name in pairs if one in names]
    rows = [{"name": line["name"], "branches": [{"name": branch["name"], "rules": known(branch["rules"])} for branch in line["branches"]]} for line in book["rows"]]
    left = [{"id": one, "name": name} for one, name in names.items() if one not in seen]
    if left:
        rows[-1]["branches"].append({"name": OTHER, "rules": left})
    for line in rows:
        line["branches"] = [branch for branch in line["branches"] if branch["rules"]]
    root = book["root"]
    return {"root": {"id": root["rule"], "name": root["name"], "also": known(root.get("also", []))}, "rows": [line for line in rows if line["branches"]]}


def main():
    rules = (read_json("data/regulations.json", {}) or {}).get("regulations", [])
    found = problems(load(), rules)
    print("\n".join(found) if found else f"구성도: 규제 {len(rules)}건, 문제 0건")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
