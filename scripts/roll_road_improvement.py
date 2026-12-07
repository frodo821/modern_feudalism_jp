#!/usr/bin/env python3
"""自動車化に伴う道路の改良（舗装・拡幅）の年をダイスで決める（作者承認の確率、2026年12月）。

道路の地物ごとに、群に応じた確率で1937年までに改良するかを決め、改良するなら群の期間から年を選ぶ。
  高速国道：確率1.0、1920〜30年（大都市圏の割合0.5以上は1920〜25年）
  大都市圏の国道（大都市圏の割合0.5以上）：0.95、1920〜35年
  ほかの国道：0.60、1925〜37年（1930〜37年の各年を3倍の重み）
  大都市圏の領道：0.50、1925〜37年
  ほかの領道：0.05、1928〜37年
大都市圏は江戸50km・大坂45km・京都35km・名古屋35km・横浜30km・神戸30km 以内（電化と同じ）。道ができる前の年にはしない。
出力：geography/geometry/roads.geojson の各地物に improved_from。記録は geography/events/road_improvement_rolls.json
"""
import json
import pathlib
import random
import sys
from collections import defaultdict

import numpy as np
import pyproj
import shapely
from shapely.geometry import shape

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_trunk_lines import N  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
SEED = 20261219
METRO = {"江戸": 50, "横浜": 30, "大坂": 45, "京都": 35, "神戸": 30, "名古屋": 35}
GROUPS = {  # 群：(確率, [(年, 年, 重み)])
    "高速国道（大都市圏）": (1.0, [(1920, 1925, 1)]),
    "高速国道": (1.0, [(1920, 1930, 1)]),
    "大都市圏の国道": (0.95, [(1920, 1935, 1)]),
    "ほかの国道": (0.60, [(1925, 1929, 1), (1930, 1937, 3)]),
    "大都市圏の領道": (0.50, [(1925, 1937, 1)]),
    "ほかの領道": (0.05, [(1928, 1937, 1)]),
}


def wyear(rng, lo, w):
    ys = [(y, wt) for a, b, wt in w for y in range(a, b + 1) if y >= lo]
    if not ys:
        return None
    t = rng.random() * sum(wt for _, wt in ys)
    for y, wt in ys:
        t -= wt
        if t <= 0:
            return y
    return ys[-1][0]


def main():
    rng = random.Random(SEED)
    tr = pyproj.Transformer.from_crs(4326, 6677, always_xy=True)
    P = lambda g: shapely.transform(g, lambda c: np.column_stack(tr.transform(c[:, 0], c[:, 1])))
    metro = shapely.union_all([P(shapely.Point(N[k])).buffer(r * 1000) for k, r in METRO.items()])
    shapely.prepare(metro)
    path = GEO / "geometry" / "roads.geojson"
    fc = json.loads(path.read_text())
    log, km = [], defaultdict(lambda: [0.0, 0.0])
    for f in fc["features"]:
        p = f["properties"]
        g = P(shape(f["geometry"]))
        fr = g.intersection(metro).length / g.length if g.length else 0
        rank = p["ranks"][-1]["rank"]
        if p["class"] == "kosoku":
            grp = "高速国道（大都市圏）" if fr >= 0.5 else "高速国道"
        elif rank == "国道":
            grp = "大都市圏の国道" if fr >= 0.5 else "ほかの国道"
        else:
            grp = "大都市圏の領道" if fr >= 0.5 else "ほかの領道"
        prob, w = GROUPS[grp]
        roll = rng.random()
        y = wyear(rng, int(p["from"]), w) if roll < prob else None
        p["improved_from"] = str(y) if y else None
        km[grp][0] += p["km"]
        if y:
            km[grp][1] += p["km"]
        log.append({"id": p["id"], "group": grp, "metro": round(fr, 2), "p": prob, "roll": round(roll, 3), "year": y, "km": p["km"]})
    path.write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")) + "\n")
    by = {y: round(sum(r["km"] for r in log if r["year"] and r["year"] <= y)) for y in (1925, 1930, 1935, 1937)}
    out = {"seed": SEED, "groups": {g: {"p": GROUPS[g][0], "km": round(v[0]), "improved_km": round(v[1])} for g, v in km.items()},
           "km_by_year": by, "rolls": log}
    (GEO / "events" / "road_improvement_rolls.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "rolls"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
