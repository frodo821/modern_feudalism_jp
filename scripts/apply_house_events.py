#!/usr/bin/env python3
"""領主家の出来事（奉還・断絶・加増・授封）を geography/assignments/lordship.json に当てる。

出来事は geography/events/house_events.json に記録する。各出来事は「ある日から、ある主体の持分を別の主体へ移す」
という移転として当てる:
  - surrender（領主権奉還）    : 家 → 帝国直轄地（imperial_direct）
  - extinction（断絶）          : 家 → 加増を受ける既存の領主家、または断絶領に授封された新しい家
  - transfer（その他の移転）    : from → to
  - grant（授封・加増）          : 指定した区域（territories）を、その日から to の単独の領主権にする
該当する区域の記録をその日で分け、以後の記録の持分を移す。移した記録には "events" に出来事の id を付ける。

同じ出来事を二度当てないよう、lordship.json にすでに id がある出来事は飛ばす。
出来事を取り消すときは、derive_baseline_1868.py --force で基準状態を作り直してから全体を当て直す。

使い方: python scripts/apply_house_events.py [--rebuild]
  --rebuild  derive_baseline_1868.py --force を実行してから、すべての出来事を当て直す
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
LORD = GEO / "assignments" / "lordship.json"
EVENTS = GEO / "events" / "house_events.json"
RANK = ["confirmed", "provisional", "draft", "undecided", "unknown"]


def ykey(s):
    parts = [int(x) for x in str(s).split("-")]
    return tuple(parts + [0] * (3 - len(parts)))


def weaker(a, b):
    return a if RANK.index(a) >= RANK.index(b) else b


def target(ev):
    if ev["type"] == "surrender":
        return "imperial_direct"
    return ev["to"]


def apply(doc, ev):
    src, dst, d = ev["house"], target(ev), ev["date"]
    hit = 0
    for r in doc["records"]:
        hist = r["history"]
        out = []
        for h in hist:
            holders = {x["holder"] for x in h["lordship"]}
            if src not in holders:
                out.append(h)
                continue
            f, t = h["from"], h.get("to")
            if ykey(f) < ykey(d) and (t is None or ykey(d) < ykey(t)):
                before = dict(h, to=d)
                after = json.loads(json.dumps(h))
                after["from"] = d
                after.pop("gap_allowed", None)
                after.pop("date_label", None)
                after.pop("date_status", None)
                out += [before, after]
            else:
                out.append(h)
        for h in out:
            if ykey(h["from"]) < ykey(d) or src not in {x["holder"] for x in h["lordship"]}:
                continue
            merged = {}
            for x in h["lordship"]:
                k = dst if x["holder"] == src else x["holder"]
                if k in merged:
                    merged[k]["share"] = round(merged[k]["share"] + x["share"], 4)
                else:
                    merged[k] = dict(x, holder=k)
            h["lordship"] = sorted(merged.values(), key=lambda x: -x["share"])
            h["status"] = weaker(h["status"], ev["status"])
            if ev.get("method") == "dice":
                h["method"] = "dice"
            h["sources"] = list(dict.fromkeys(h.get("sources", []) + ev.get("sources", [])))
            h["events"] = h.get("events", []) + [ev["id"]]
            hit += 1
        r["history"] = out
    return hit


def grant(doc, ev):
    """授封・加増：指定した区域の領主権を、その日から ev["to"] の単独にする。"""
    terr, d, hit = set(ev["territories"]), ev["date"], 0
    for r in doc["records"]:
        if r["territory_id"] not in terr:
            continue
        out = []
        for h in r["history"]:
            f, t = h["from"], h.get("to")
            if ykey(f) < ykey(d) and (t is None or ykey(d) < ykey(t)):
                out += [dict(h, to=d), dict(json.loads(json.dumps(h)), **{"from": d})]
            else:
                out.append(h)
        for h in out:
            if ykey(h["from"]) >= ykey(d):
                h["lordship"] = [{"holder": ev["to"], "share": 1}]
                h["status"], h["method"] = ev["status"], ev.get("method", h.get("method"))
                h["sources"] = list(ev.get("sources", []))
                h["note"] = ev.get("note", "")
                h["events"] = h.get("events", []) + [ev["id"]]
                hit += 1
        r["history"] = out
    return hit


def main():
    if "--rebuild" in sys.argv:
        subprocess.run([sys.executable, str(ROOT / "scripts" / "derive_baseline_1868.py"), "--force"], check=True)
        # 基準状態の作り直しで houses.json から消える、断絶領に授封された新しい家を戻す
        subprocess.run([sys.executable, str(ROOT / "scripts" / "roll_extinctions.py"), "--write"], check=True)
    doc = json.loads(LORD.read_text())
    done = {e for r in doc["records"] for h in r["history"] for e in h.get("events", [])}
    evs = json.loads(EVENTS.read_text())["events"]
    evs.sort(key=lambda e: ykey(e["date"]))
    n = 0
    for ev in evs:
        if ev["id"] in done:
            continue
        hit = grant(doc, ev) if ev["type"] == "grant" else apply(doc, ev)
        if not hit:
            print(f"警告: {ev['id']}: 当てる区域がない")
        n += 1
    LORD.write_text(json.dumps(doc, ensure_ascii=False, indent=1))
    print(f"当てた出来事: {n}（既に当てたもの {len(done)}）")


if __name__ == "__main__":
    main()
