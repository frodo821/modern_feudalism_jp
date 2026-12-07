#!/usr/bin/env python3
"""領主家の断絶5家を史実の事例から選び、geography/events/house_events.json に書く。

wiki の枠（[華族家数の推移](wiki/institutions/kazoku-demography.md)、[新規授封と加増](wiki/institutions/new-enfeoffment.md)）:
  - 断絶5家は子爵2（3万〜10万石）・男爵3（3万石未満）。断絶領は3件が新しい家（子爵2・男爵1）へ、2件が既存領主への加増
  - 改選年の領主家数の差（断絶反映前との差）は 1882〜1906年 −1、1912年以降 −2
    → 加増の2件（男爵の家）は1877〜82年と1907〜12年。新しい家への授封は断絶と同じ年とする
本世界線では養子相続が広く認められ、女性は爵位・領主権を継げない。史実の「女戸主のため失爵」「無嗣」を
断絶の先例として当てる（scratchpad の調査: 史実で1937年以前に後継者の欠如で終わった旧大名家は六浦米倉のみ）。

  家              史実                              本世界線
  鯖江 間部 4万   1933年破産・1943年返上            断絶→新しい家（子爵）。年はダイス（1914〜36年）
  松前 3万        1944年 当主戦死・無嗣              断絶→新しい家（子爵）。年はダイス（1890〜1936年）
  六浦 米倉 1.2万 1937年2月 女戸主のため失爵         1937年に断絶→新しい家（男爵）
  三草 丹羽 1万   1940年 女戸主のため失爵            1877〜82年に断絶→姫路酒井家へ加増（年はダイス）
  福江 五島 1.25万 1945年 当主死去・無嗣            1907〜12年に断絶→平戸松浦家へ加増（年はダイス）

使い方: python scripts/roll_extinctions.py [--write]
"""
import json
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
SEED = 20261204 + 1

CASES = [
    # house, (first, last) or fixed year, successor (既存の家なら加増、new: なら新しい家), rank, 史実
    ("house_manabe", (1914, 1936), "new:house_manabe_successor", "子爵", "史実では1933年に破産、1943年に爵位を返上。"),
    ("house_matsumae", (1890, 1936), "new:house_matsumae_successor", "子爵", "史実では1944年に当主が戦死し無嗣で失爵。"),
    ("house_yonekura", 1937, "new:house_yonekura_successor", "男爵", "史実では1937年2月に女戸主のため失爵。"),
    ("house_niwa_mikusa", (1877, 1882), "house_sakai_himeji", "男爵", "史実では1940年に女戸主のため失爵。"),
    ("house_goto", (1907, 1912), "house_matsura", "男爵", "史実では1945年に当主が死去し無嗣で失爵。"),
]
NEW_NAMES = {
    "house_manabe_successor": "旧鯖江領の授封家（家名未定）",
    "house_matsumae_successor": "旧松前領の授封家（家名未定）",
    "house_yonekura_successor": "旧六浦領の授封家（家名未定）",
}


def main():
    rng = random.Random(SEED)
    ents = {e["id"]: e for e in json.loads((GEO / "entities" / "houses.json").read_text())["entities"]}
    events, new_ents = [], []
    for h, yr, succ, rank, hist in CASES:
        y = yr if isinstance(yr, int) else rng.randint(*yr)
        new = succ.startswith("new:")
        to = succ[4:] if new else succ
        if new:
            new_ents.append({"id": to, "kind": "house", "name": NEW_NAMES[to], "rank": rank,
                             "note": f"{ents[h]['name']}の断絶後、{y}年に旧領を授けられた新しい領主家。家名・出自は未定。"})
            how = f"旧領は新しい家（{rank}）に授封"
        else:
            how = f"旧領は{ents[to]['name']}に加増"
        events.append({
            "id": f"extinction_{y}_{h.removeprefix('house_')}", "type": "extinction", "house": h, "to": to, "date": str(y),
            "status": "provisional", "method": "dice" if not isinstance(yr, int) else "historical",
            "sources": ["wiki:institutions/kazoku-demography.md", "wiki:institutions/new-enfeoffment.md", "wiki:editorial/dice-rolls-surrenders.md"],
            "note": f"{ents[h]['name']}（{rank}）が断絶。{how}。{hist}",
        })
        print(y, h, "→", to)
    if "--write" in sys.argv:
        p = GEO / "events" / "house_events.json"
        doc = json.loads(p.read_text())
        doc["events"] = [e for e in doc["events"] if e["type"] != "extinction"] + events
        p.write_text(json.dumps(doc, ensure_ascii=False, indent=1))
        hp = GEO / "entities" / "houses.json"
        hd = json.loads(hp.read_text())
        ids = {e["id"] for e in new_ents}
        hd["entities"] = [e for e in hd["entities"] if e["id"] not in ids] + new_ents
        hp.write_text(json.dumps(hd, ensure_ascii=False, indent=1))
        print("書き込み:", p, hp)


if __name__ == "__main__":
    main()
