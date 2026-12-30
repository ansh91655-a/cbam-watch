"""규제 진행 상황 자료(data/regulations.json)를 고치는 도구. 손으로 JSON을 고치다 생기는 실수를 막는다.

연혁에 한 줄 더하기:
  python -m tools.publish.rule_edit add-event --id cbam-downstream --date 2026-12-01 --text "…했습니다." --source "유럽의회 입법 관측소" \\
      --link "https://…" --index ep-oeil --where procedure="2025/0419(COD)" --where date=2026-12-01
  (모아 둔 글에서 근거를 찾을 때는 --path collected/archive/pages/… --contains "1 December 2026")
  (공식 화면을 읽고 확인했으면 --basis web, 언론 보도면 --basis press. 이때는 근거 대신 확인한 날이 오늘로 적힌다)
연혁에서 한 줄 빼기:   python -m tools.publish.rule_edit drop-event --id <규제> --date <날짜> --starts "<글의 앞부분>"
연혁의 글만 고치기:    python -m tools.publish.rule_edit reword --id <규제> --date <날짜> --starts "<글의 앞부분>" --text "<새 글>"
                      (날짜, 출처, 근거, 세부 단계는 그대로 둔다. 표현을 바로잡을 때 쓴다. 사실이 달라졌으면 빼고 새로 더한다)
단계와 설명 고치기:    python -m tools.publish.rule_edit set --id <규제> [--name "…"] [--kind "…"] [--stage "…"] [--at 2] [--tone progress] [--status "…"] [--summary "…"] [--figure cbam-factor] [--tool calc] [--next "…"] [--next-date 2026-12-14] [--next-title "…"]
                      (--name과 --kind: 계획이던 것의 초안이 나오면 이름과 종류의 '(계획)'을 '(안)'으로 함께 바꾼다. 예: --name "CBAM 신고서 이행규정(안)" --kind "이행규정(안)")
                      (--next "", --next-date "", --next-title ""는 그 값을 지운다. --next-title은 일정 화면에 보일 이름으로, 그 날 있을 일을 적은 짧은 구다)
                      (--next-source "<출처 이름>" --next-link "<주소>": 다음 일정의 날짜를 알려 준 출처. 일정 화면과 규제 화면이 그 날짜의 출처로 보여 준다.
                       주지 않으면 규제의 첫 링크가 출처로 보이므로, 그 날짜가 첫 링크의 문서에 없을 때(언론 보도로만 아는 날짜)에는 꼭 준다. 보도이면 이름에 '보도'를 넣는다)
새 규제 더하기:        python -m tools.publish.rule_edit add-rule --file rule.json   (rule.json은 규제 하나의 JSON)
                      (이어서 한눈에 보는 글을 python -m tools.publish.glance put으로 넣는다. 넣기 전에는 핵심 수치가 비고, 시행 중인 규정은 '그 밖의 규정'에 놓인다)
준비 중이던 법령이 나옴: python -m tools.publish.rule_edit enact --id <규제> --celex 32026R2498 [--name "…"] [--kind 이행규정] [--after <규제 id>]
                      (묶음, 이름과 종류의 '(안)'·'(계획)', 공식 이름, 원문 링크, 관련 낱말, 목록에서의 자리를 한 번에 바꾼다. 무엇을 어떻게 바꾸는지는 tools/publish/rule_enact.py의 머리글에 있다.
                       단계, 설명, 연혁, 다음 일정은 바꾸지 않으므로 이어서 set, add-event, drop-event로 고친다)
집행위원회가 채택함(관보 게재 전): python -m tools.publish.rule_edit adopt --id <규제> --reference "C(2026) 8367 final" --link "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=PI_COM:C(2026)8367"
                      (이름의 '(안)'을 떼고 종류를 '위임규정(채택)'으로 바꾸며, 채택 문서의 번호를 공식 이름 앞에, 채택된 글의 링크를 맨 앞에 놓는다. tools/publish/rule_adopt.py의 머리글 참조.
                       묶음, 단계, 연혁은 바꾸지 않으므로 이어서 add-event --step adoption, set --at 2 --step-now scrutiny로 고친다. 관보에 실리면 enact가 '(채택)'을 뗀다)
분석 글 넣기와 바꾸기: python -m tools.publish.rule_edit analysis --id <규제> --file analysis.json
                      (analysis.json은 sections와 sources를 담은 JSON. 꼴은 tools/publish/analysis.py의 머리글에 있다. 쓴 날과 그때의 규제 모습은 스스로 적힌다)
분석 글 꺼내 보기:     python -m tools.publish.rule_edit analysis-show --id <규제> [--out analysis.json]   (고칠 때는 꺼내서 고친 뒤 다시 넣는다)
세부 절차(규제가 따르는 절차와 그 단계. 뜻은 tools/publish/rule_steps.py의 머리글에 있다):
  단계의 이름과 지금 상태 보기: python -m tools.publish.rule_steps --id <규제>   (절차의 단계만 볼 때는 --kind <절차>. 고치기 전에 본다)
  연혁에 더할 때 단계 적기:  add-event … --step council-adoption
  있는 줄에 단계 적기:       python -m tools.publish.rule_edit step --id <규제> --date <날짜> --starts "<글의 앞부분>" --step <단계>   (--step ""는 지운다)
  진행 중인 단계 고치기:     python -m tools.publish.rule_edit set --id <규제> --step-now trilogue   (쉼표로 여럿. 진행 중인 일이 없이 날짜를 기다리면 --step-now "")
  절차 정하기와 덧붙임:      set --id <규제> --procedure cod [--procedure-note "…"]   (--procedure ""는 세부 절차를 모두 지운다)
  날짜 없이 확인되는 사실:   python -m tools.publish.rule_edit step-note --id <규제> --step committee --text "…했습니다." --path collected/archive/pages/… --contains "…"
                           (--text ""는 지운다. 목록의 줄로 근거를 댈 때는 --index … --where …)
  이 값들은 연혁이나 단계를 바꾸는 것이 아니어서 고친 날(changedOn)을 적지 않는다.
  큰 단계(at)와 세부 단계가 서로 맞지 않으면 "단계 어긋남"으로 알리기만 한다. 다 고친 뒤에 python -m tools.publish.regulations로 남은 것이 없는지 본다.
시행일이 정해져 있어 미리 적어 둔 것(turn, tools/publish/rule_turn.py)은 그날부터 저절로 바뀌어 보인다. 그날 뒤에 그 규제를 고치면 바뀐 모습이 먼저 자료에 옮겨 적힌다.
연혁이나 단계를 고치면 그 규제에 고친 날(changedOn)이 적힌다. 분석 글이 그 뒤로 그대로이면 사이트가 그렇다고 밝히고, 상태 점검이 알린다.
고칠 때마다 기준일(asOf)이 오늘로 바뀌고, 연혁은 날짜순으로 다시 놓인다. 끝에 자료 전체를 검사해 문제를 찍는다(문제가 있으면 1로 끝난다).
다른 규제의 근거가 공식 기록과 달라진 것은 알리기만 하고 막지 않는다(blocking 참조).
"""
import argparse
import json
import sys

from tools.common.jsonio import read_json, today, write_json
from tools.publish import analysis, regulations, rule_steps, rule_turn
from tools.publish.rule_adopt import adopt
from tools.publish.rule_enact import KINDS, enact

TONES = ["live", "progress", "planned", "adopted", "dispute", "ended"]


def find(body, rule_id):
    for rule in body.get("regulations", []):
        if rule.get("id") == rule_id:
            rule_turn.settle(rule, today())   # 미리 적어 둔 시행일이 지났으면, 바뀐 모습을 먼저 옮겨 적고 거기에서 고친다
            return rule
    raise SystemExit(f"없는 규제: {rule_id}")


def add_event(body, args):
    rule = find(body, args.id)
    event = {"date": args.date, "text": args.text, "source": args.source, "link": args.link, "basis": args.basis}
    if args.basis == "stored":
        if args.index:
            event["evidence"] = {"index": args.index, "where": dict(pair.split("=", 1) for pair in args.where)}
        else:
            event["evidence"] = {"path": args.path, "contains": args.contains}
    else:
        event["checkedOn"] = today()
    if getattr(args, "step", ""):   # 절차의 어느 단계에서 일어난 일인지
        event["step"] = args.step
    if getattr(args, "by", ""):     # 여러 기관이 함께 맡는 단계에서 그 일을 한 기관
        event["by"] = args.by
    if any(old["date"] == event["date"] and old["text"] == event["text"] for old in rule["timeline"]):
        raise SystemExit("같은 줄이 이미 있음")
    rule["timeline"] = sorted(rule["timeline"] + [event], key=lambda row: row["date"])
    rule["changedOn"] = today()


def drop_event(body, args):
    rule = find(body, args.id)
    kept = [row for row in rule["timeline"] if not (row["date"] == args.date and row["text"].startswith(args.starts))]
    if len(kept) != len(rule["timeline"]) - 1:
        raise SystemExit(f"뺄 줄이 하나로 정해지지 않음(맞는 줄 {len(rule['timeline']) - len(kept)}개)")
    rule["timeline"] = kept
    rule["changedOn"] = today()


def reword_event(body, args):
    """연혁의 한 줄에서 글만 바꾼다. 날짜와 출처, 근거, 세부 단계는 그대로다."""
    rule = find(body, args.id)
    rows = [row for row in rule["timeline"] if row["date"] == args.date and row["text"].startswith(args.starts)]
    if len(rows) != 1:
        raise SystemExit(f"고칠 줄이 하나로 정해지지 않음(맞는 줄 {len(rows)}개)")
    if not args.text.strip():
        raise SystemExit("새 글이 비어 있음")
    if any(row is not rows[0] and row["date"] == args.date and row["text"] == args.text for row in rule["timeline"]):
        raise SystemExit("같은 줄이 이미 있음")
    rows[0]["text"] = args.text
    rule["changedOn"] = today()


def set_fields(body, args):
    rule = find(body, args.id)
    name = getattr(args, "name", None)   # 국문 이름. 빈 이름으로는 바꾸지 않는다
    if name is not None and not name.strip():
        raise SystemExit("이름이 비어 있음")
    kind = getattr(args, "kind", None)   # 종류(예: '이행규정(계획)'에서 '이행규정(안)'으로). 빈 종류로는 바꾸지 않는다
    if kind is not None and not kind.strip():
        raise SystemExit("종류가 비어 있음")
    for field, value in (("name", name), ("kind", kind), ("stage", args.stage), ("tone", args.tone), ("status", args.status), ("summary", getattr(args, "summary", None))):
        if value is not None:
            rule[field] = value
    if args.at is not None:
        rule["at"] = args.at
    # 다음 단계나 그 날짜를 바꾸면서 일정 이름을 새로 주지 않으면, 옛 일정 이름은 지운다(다른 일에 옛 이름이 붙지 않게)
    if (args.next is not None or args.next_date is not None) and args.next_title is None:
        rule.pop("nextTitle", None)
    # 그 날짜를 알려 준 출처도 같다: 다음 단계나 날짜를 바꾸면서 새 출처를 주지 않으면 옛 출처를 지운다(새 날짜에 옛 출처가 붙지 않게)
    source = getattr(args, "next_source", None)
    if (args.next is not None or args.next_date is not None) and source is None:
        rule.pop("nextSource", None)
    if source == "":
        rule.pop("nextSource", None)
    elif source is not None:
        rule["nextSource"] = {"text": source, "url": getattr(args, "next_link", None) or ""}
    for field, value in (("next", args.next), ("nextDate", args.next_date), ("nextTitle", args.next_title)):
        if value == "":
            rule.pop(field, None)
        elif value is not None:
            rule[field] = value
    figure = getattr(args, "figure", None)  # 규제 화면에 붙이는 그림. 그림을 붙이거나 떼는 것은 규제가 바뀐 것이 아니다
    if figure == "":
        rule.pop("figure", None)
    elif figure is not None:
        rule["figure"] = figure
    rule_steps.set_fields(rule, args)       # 따르는 절차와 진행 중인 세부 단계. 큰 단계나 연혁을 바꾸는 것이 아니다
    tool = getattr(args, "tool", None)      # 규제 화면에서 이어 주는 도구(인증서 비용 추정). 이것도 규제가 바뀐 것이 아니다
    if tool == "":
        rule.pop("tool", None)
    elif tool is not None:
        rule["tool"] = tool
    if any(value is not None for value in (name, kind, args.stage, args.tone, args.status, getattr(args, "summary", None), args.at, args.next, args.next_date, args.next_title)):
        rule["changedOn"] = today()


def tag_step(body, args):
    rule_steps.tag(find(body, args.id), args)


def note_step(body, args):
    rule_steps.note(find(body, args.id), args)


def add_rule(body, args):
    rule = read_json(args.file, None)
    if not isinstance(rule, dict) or not rule.get("id"):
        raise SystemExit("규제 파일을 읽지 못함")
    if any(old.get("id") == rule["id"] for old in body["regulations"]):
        raise SystemExit("같은 id의 규제가 이미 있음")
    rule["timeline"] = sorted(rule.get("timeline", []), key=lambda row: row.get("date", ""))
    last = max((index for index, old in enumerate(body["regulations"]) if old.get("group") == rule.get("group")), default=len(body["regulations"]) - 1)
    body["regulations"].insert(last + 1, rule)


def set_positions(body, args):
    """기관별 입장 비교표를 파일의 것으로 바꾼다(파일은 positions 값 하나를 담은 JSON)."""
    rule = next((rule for rule in body.get("regulations", []) if rule.get("id") == args.id), None)
    if rule is None:
        raise SystemExit(f"없는 규제: {args.id}")
    rule["positions"] = read_json(args.file, None)
    if rule["positions"] is None:
        raise SystemExit(f"파일을 읽지 못함: {args.file}")
    rule["changedOn"] = today()


def set_analysis(body, args):
    """분석 글을 파일의 것으로 바꾼다. 쓴 날은 오늘로, 쓸 때의 규제 모습은 지금의 단계와 연혁 줄 수로 적는다."""
    rule = find(body, args.id)
    written = read_json(args.file, None)
    if not isinstance(written, dict) or not written.get("sections"):
        raise SystemExit(f"분석 파일을 읽지 못함: {args.file}")
    rule["analysis"] = {"asOf": today(), "basedOn": analysis.based_on(rule), "sections": written["sections"], "sources": written.get("sources", [])}


def show_analysis(body, args):
    """분석 글을 꺼내 보여 준다(파일로도 쓴다). 자료는 바꾸지 않는다."""
    current = find(body, args.id).get("analysis") or {}
    text = json.dumps({"sections": current.get("sections", []), "sources": current.get("sources", [])}, ensure_ascii=False, indent=1)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(text + "\n")
    else:
        print(text)


def blocking(found, edited):
    """찾은 문제 가운데 고치기를 막는 것만 고른다.

    꼴이나 표기 문제는 어느 규제의 것이든 막는다. 근거가 공식 기록과 달라진 것은 지금 고치는 규제의 것만 막는다.
    받아 둔 글은 다시 받을 때 바뀔 수 있다. 다른 규제의 근거가 달라졌다고 이 규제를 고치지 못하면 자동 실행이 멈춘다.
    그런 어긋남은 상태 점검(tools.run.rules_health)이 따로 알린다.
    """
    mine = f"규제 {edited}"
    # 큰 단계와 세부 단계의 어긋남은 막지 않는다: 연혁에 줄을 더하는 명령과 큰 단계를 고치는 명령 사이에 잠깐 생긴다(끝에 검사로 확인한다)
    return [(where, what) for where, what in found
            if not what.startswith(rule_steps.GAP) and (not what.startswith("근거 어긋남") or where == mine or where.startswith(mine + " "))]


def main(argv):
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    event = commands.add_parser("add-event")
    for name in ("--id", "--date", "--text", "--source", "--link"):
        event.add_argument(name, required=True)
    event.add_argument("--basis", choices=sorted(regulations.BASES), default="stored")
    event.add_argument("--index", default="")
    event.add_argument("--where", action="append", default=[])
    event.add_argument("--path", default="")
    event.add_argument("--contains", action="append", default=[])
    event.add_argument("--step", default="")   # 절차의 단계(data/procedures.json의 kinds). 절차의 단계가 아닌 사건에는 주지 않는다
    event.add_argument("--by", default="")     # 자문 의견을 낸 기관(advisory: 유럽경제사회위원회 등, auditors: 유럽회계감사원)
    tagging = commands.add_parser("step")
    for name in ("--id", "--date", "--starts", "--step"):
        tagging.add_argument(name, required=True)
    noting = commands.add_parser("step-note")
    for name in ("--id", "--step", "--text"):
        noting.add_argument(name, required=True)
    noting.add_argument("--index", default="")
    noting.add_argument("--where", action="append", default=[])
    noting.add_argument("--path", default="")
    noting.add_argument("--contains", action="append", default=[])
    drop = commands.add_parser("drop-event")
    for name in ("--id", "--date", "--starts"):
        drop.add_argument(name, required=True)
    reword = commands.add_parser("reword")
    for name in ("--id", "--date", "--starts", "--text"):
        reword.add_argument(name, required=True)
    change = commands.add_parser("set")
    change.add_argument("--id", required=True)
    change.add_argument("--name")
    change.add_argument("--kind")          # 규제의 종류(계획이 초안이 되면 이름과 함께 '(계획)'을 '(안)'으로 바꾼다. 법령이 나오면 enact가 뗀다)
    change.add_argument("--stage")
    change.add_argument("--at", type=int)
    change.add_argument("--tone", choices=TONES)
    change.add_argument("--status")
    change.add_argument("--summary")
    change.add_argument("--figure")
    change.add_argument("--tool")
    change.add_argument("--next")
    change.add_argument("--next-date")
    change.add_argument("--next-title")
    change.add_argument("--next-source")   # 다음 일정의 날짜를 알려 준 출처의 이름(예: "Euronews 보도"). --next-link와 함께 준다
    change.add_argument("--next-link")     # 그 출처의 주소(https)
    change.add_argument("--procedure")     # 따르는 절차의 이름(""는 세부 절차를 모두 지운다)
    change.add_argument("--step-now")      # 진행 중인 세부 단계(쉼표로 여럿, ""는 비운다)
    change.add_argument("--procedure-note")  # 세부 절차 위에 적는 한두 문장(""는 지운다)
    new = commands.add_parser("add-rule")
    new.add_argument("--file", required=True)
    out = commands.add_parser("enact")
    out.add_argument("--id", required=True)
    out.add_argument("--celex", required=True)   # 관보에 실린 법령의 CELEX 번호(예: 32026R2498)
    out.add_argument("--name")                   # 주지 않으면 지금 이름에서 '(안)', '(계획)'을 뗀다
    out.add_argument("--kind", choices=sorted(KINDS))
    out.add_argument("--after")                  # 이 규제의 바로 뒤에 놓는다. 주지 않으면 그 묶음의 끝난 법령 앞에 놓는다
    adopted = commands.add_parser("adopt")
    adopted.add_argument("--id", required=True)
    adopted.add_argument("--reference", required=True)   # 채택 문서의 번호(예: "C(2026) 8367 final")
    adopted.add_argument("--link", required=True)        # 채택된 글의 주소(EUR-Lex의 문서 번호 주소)
    adopted.add_argument("--name")                       # 주지 않으면 지금 이름에서 '(안)', '(계획)'을 뗀다
    adopted.add_argument("--kind", choices=sorted(KINDS))
    table = commands.add_parser("positions")
    table.add_argument("--id", required=True)
    table.add_argument("--file", required=True)
    written = commands.add_parser("analysis")
    written.add_argument("--id", required=True)
    written.add_argument("--file", required=True)
    shown = commands.add_parser("analysis-show")
    shown.add_argument("--id", required=True)
    shown.add_argument("--out", default="")
    args = parser.parse_args(argv)

    body = read_json(regulations.SOURCE, None)
    if body is None:
        print("자료를 읽지 못함")
        return 1
    if args.command == "analysis-show":
        show_analysis(body, args)
        return 0
    {"add-event": add_event, "drop-event": drop_event, "reword": reword_event, "set": set_fields, "add-rule": add_rule, "enact": enact, "adopt": adopt, "positions": set_positions, "analysis": set_analysis,
     "step": tag_step, "step-note": note_step}[args.command](body, args)
    body["asOf"] = today()
    found = regulations.problems(body)
    stop = blocking(found, getattr(args, "id", ""))
    for where, what in found:
        print(("문제" if (where, what) in stop else "알림(고치기를 막지 않음)") + f": {where}: {what}")
    if stop:
        print("문제가 있어 고치지 않았습니다.")
        return 1
    write_json(regulations.SOURCE, body)
    print(json.dumps({"ok": True, "command": args.command, "id": getattr(args, "id", ""), "asOf": body["asOf"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
