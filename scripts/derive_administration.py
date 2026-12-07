#!/usr/bin/env python3
"""領主権から行政（日常の行政・警察）と第一審の裁判所の担い手を導く（作者決定、2026年12月）。ダイスは使わない。

規則（区域ごと、領主権の各期間について）
  - 単独の帰属：家ならその家（領国政府）。帝国直轄地はその国の国司。京は京職。
    帝国特別領（台湾）は台湾総督府、委任統治地域は委任統治の民政機関、帝国軍の占領地は帝国軍の占領行政。
    琉球は島津家の領主権のもとでも琉球王府が治める（1890年に尚家の領主権）。
  - 共同保有（持分が二つ以上）：最大の持分が帝国直轄地で0.5以上、または家で0.8以上なら、ほかの持分は飛地として
    その担い手に行政を委託する（担い手は単独の帰属と同じ規則）。届かなければ、郡ごとの共同の行政組合（〇〇郡行政組合。持分の主体が構成し、
    帝国直轄地の持分は国司が代表する）が治める。行政組合は国郡行政例（1872年）から置かれ、それまでは各領主が自領を
    治める（「各領主の施政（未整理）」）。
  - 第一審の裁判所は行政の担い手の裁判所（wiki：飛地の行政委託では委託先の裁判所）。
  - 租税・適用法・領国議会は領主権に従う（省略）。
出力：geography/assignments/administration.json、first_instance_court.json、geography/entities/admin_bodies.json
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
UNION_FROM = "1872"
DOMINANT = 0.8       # 家が最大の持分のとき、これ以上なら家が治める
DOMINANT_IMP = 0.5   # 帝国直轄地が最大の持分のとき、これ以上なら国司が治める
SPECIAL = {"imperial_direct": "admin_kokushi", "imperial_special": "admin_taiwan_sotokufu", "imperial_mandate": "admin_mandate",
           "imperial_occupation": "admin_occupation", "condominium_karafuto": "unknown", "unknown": "unknown"}
FIXED = {"zone_kyo": "admin_kyoshiki"}
BASE_ENTS = [
    {"id": "admin_kokushi", "kind": "authority", "name": "国司（その国の国司）", "wiki": "institutions/kokugun-system.md", "color": "#7d8fa8"},
    {"id": "admin_kyoshiki", "kind": "authority", "name": "京職", "wiki": "regions/kyoto-edo.md", "color": "#a08fb0"},
    {"id": "admin_taiwan_sotokufu", "kind": "authority", "name": "台湾総督府", "wiki": "regions/taiwan.md", "color": "#5f7f9e"},
    {"id": "admin_mandate", "kind": "authority", "name": "委任統治の民政機関（名称未定）", "wiki": "diplomacy/paris-peace-league.md", "color": "#8aa6b8"},
    {"id": "admin_occupation", "kind": "authority", "name": "帝国軍の占領行政", "color": "#a3a3c2"},
    {"id": "admin_ryukyu_ofu", "kind": "authority", "name": "琉球王府", "wiki": "regions/ryukyu.md", "color": "#c97b63"},
    {"id": "admin_mixed", "kind": "authority", "name": "各領主の施政（未整理）", "wiki": "institutions/kokugun-system.md", "color": "#d0d0d0"},
]
SRC = ["wiki:institutions/kokugun-system.md", "wiki:institutions/lordship-rights.md"]


def main():
    L = json.loads((GEO / "assignments" / "lordship.json").read_text())
    IL = json.loads((GEO / "assignments" / "lordship_imperial_land.json").read_text())
    L["records"] += IL["records"]
    FIXED.update(IL["admin"])  # 帝国用地は所管の官庁
    dists = {f["properties"]["id"]: f["properties"] for f in json.loads((GEO / "geometry" / "districts.geojson").read_text())["features"]}
    unions, recs = {}, []

    def single(holder, tid, y):
        if tid in FIXED:
            return FIXED[tid]
        if tid == "terr_ryukyu" and holder == "house_shimazu":
            return "admin_ryukyu_ofu"
        return SPECIAL.get(holder, holder)

    def union_of(tid):
        if tid not in unions:
            nm = dists.get(tid, {}).get("name", tid)
            m = re.match(r"(.+郡)（(.+)）", nm)
            label = f"{m.group(2)}{m.group(1)}" if m else nm
            unions[tid] = {"id": f"admin_union_{tid.removeprefix('dist_')}", "kind": "joint_body", "name": f"{label}行政組合",
                           "wiki": "institutions/kokugun-system.md", "color": "#b7a77a",
                           "note": "郡の共同保有の領主（帝国直轄地の持分は国司）が構成する行政組合。構成は領主権の持分に従う。"}
        return unions[tid]["id"]

    for r in L["records"]:
        tid = r["territory_id"]
        hist = []
        for h in r["history"]:
            ls = sorted(h["lordship"], key=lambda x: -x.get("share", 1))
            base = {"status": h.get("status", "provisional"), "method": "estimated", "sources": SRC}
            th = DOMINANT_IMP if ls[0]["holder"] == "imperial_direct" else DOMINANT
            if len(ls) == 1 or ls[0].get("share", 1) >= th:
                a = single(ls[0]["holder"], tid, h["from"])
                note = "単独の帰属。" if len(ls) == 1 else ("帝国直轄地が過半。ほかの持分は飛地として国司に行政を委託する。" if th == DOMINANT_IMP else "最大の持分が8割以上。ほかの持分は飛地として行政を委託する。")
                hist.append({"from": h["from"], "to": h.get("to"), "administration": a, **base, "note": note})
            else:
                f0, t0 = h["from"], h.get("to")
                if f0 < UNION_FROM and (t0 is None or t0 > UNION_FROM):
                    hist.append({"from": f0, "to": UNION_FROM, "administration": "admin_mixed", **base, "note": "共同保有。行政組合の設置（1872年）まで各領主が自領を治める。"})
                    f0 = UNION_FROM
                if t0 is not None and t0 <= UNION_FROM:
                    hist.append({"from": f0, "to": t0, "administration": "admin_mixed", **base, "note": "共同保有。各領主が自領を治める。"})
                else:
                    hist.append({"from": f0, "to": t0, "administration": union_of(tid), **base, "note": "共同保有（どの持分も担い手を決める割合に届かない）。郡の行政組合が治める。"})
        # 同じ担い手が続く期間はまとめる
        merged = []
        for x in hist:
            if merged and merged[-1]["administration"] == x["administration"] and merged[-1]["to"] == x["from"]:
                merged[-1]["to"] = x["to"]
            else:
                merged.append(dict(x))
        recs.append({"territory_id": tid, "history": merged})
    for attr, fn in (("administration", "administration.json"), ("first_instance_court", "first_instance_court.json")):
        out = []
        for r in recs:
            out.append({"territory_id": r["territory_id"], "history": [
                {**{k: v for k, v in x.items() if k != "administration"}, attr: x["administration"],
                 **({"note": x["note"] + "第一審は行政の担い手の裁判所。"} if attr == "first_instance_court" else {})} for x in r["history"]]})
        (GEO / "assignments" / fn).write_text(json.dumps({
            "attribute": attr,
            "description": f"{'日常の行政・警察' if attr == 'administration' else '第一審の裁判所'}の担い手（RFC 0001 5.1）。scripts/derive_administration.py が領主権から導く。",
            "license": "CC BY-SA 4.0", "records": out}, ensure_ascii=False, indent=1) + "\n")
    (GEO / "entities" / "admin_bodies.json").write_text(json.dumps({
        "description": "行政・第一審の担い手として使う機関と、郡の行政組合。scripts/derive_administration.py が書く。",
        "license": "CC BY-SA 4.0", "entities": BASE_ENTS + sorted(unions.values(), key=lambda e: e["id"])}, ensure_ascii=False, indent=1) + "\n")

    def at(h, y):
        for x in h:
            if int(x["from"][:4]) <= y and (x["to"] is None or y < int(x["to"][:4])):
                return x
    for y in (1868, 1890, 1937):
        c = {"家": 0, "国司": 0, "行政組合": 0, "未整理": 0, "その他": 0}
        for r in recs:
            x = at(r["history"], y)
            if not x:
                continue
            a = x["administration"]
            k = "家" if a.startswith("house") else "国司" if a == "admin_kokushi" else "行政組合" if a.startswith("admin_union") else "未整理" if a == "admin_mixed" else "その他"
            c[k] += 1
        print(y, c)
    print("行政組合", len(unions))


if __name__ == "__main__":
    main()
