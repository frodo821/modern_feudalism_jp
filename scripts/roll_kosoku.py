#!/usr/bin/env python3
"""高速国道（15年計画の高規格馬車道、1889〜1904年）の有無と完成年をダイスで決める（作者承認の候補と確率、2026年12月）。

候補の回廊ごとに、出目が確率より小さければ建設し、完成年を時期の中で一様に選ぶ。
広島–下関は神戸–広島が建設されたときだけ判定する。
経路：回廊の主要都市を経由地に、緩勾配を重んじた最小コスト経路（傾斜の重みを道路・鉄道の2倍）で新しく引く。
  現代の主要道路（Natural Earth）を参照する。
出力：geography/geometry/roads.geojson に road_kosoku_*（class kosoku）を加える（build_roads.py の後）。記録は geography/events/kosoku_rolls.json
"""
import json
import pathlib
import random
import sys

import geopandas as gpd
import numpy as np
import shapely

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import rail_routing as R  # noqa: E402
from build_trunk_lines import N  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
SEED = 20261218
GRADE_F = 2.0  # 傾斜の重みの倍率
CORRIDORS = [  # (id, 名前, 経由地, 確率, 時期, 前提)
    ("keihanshin", "京都–大坂–神戸", ["京都", "大坂", "神戸"], 0.95, (1890, 1895), None),
    ("keihin", "江戸–横浜", ["江戸", "横浜"], 0.95, (1890, 1895), None),
    ("tokai", "江戸–静岡–名古屋–京都", ["江戸", "小田原", "静岡", "浜松", "名古屋", "大垣", "京都"], 0.85, (1892, 1904), None),
    ("sanyo_e", "神戸–岡山–広島", ["神戸", "姫路", "岡山", "福山", "広島"], 0.75, (1895, 1904), None),
    ("tohoku", "江戸–宇都宮–仙台", ["江戸", "宇都宮", "郡山", "福島", "仙台"], 0.65, (1895, 1904), None),
    ("takasaki", "江戸–高崎", ["江戸", "高崎"], 0.60, (1893, 1902), None),
    ("kyushu", "小倉–博多–熊本", ["小倉", "博多", "鳥栖", "熊本"], 0.50, (1896, 1904), None),
    ("hokuriku", "京都–敦賀–金沢", ["京都", "大津", "敦賀", "福井", "金沢"], 0.45, (1896, 1904), None),
    ("sanyo_w", "広島–下関", ["広島", "徳山", "下関"], 0.45, (1897, 1904), "sanyo_e"),
    ("hokkaido", "函館–小樽–札幌", ["函館", "長万部", "小樽", "札幌"], 0.40, (1895, 1904), None),
    ("shinetsu", "名古屋–長野–直江津", ["名古屋", "中津川", "塩尻", "長野", "直江津"], 0.15, (1898, 1904), None),
    ("ou", "仙台–盛岡–青森", ["仙台", "一関", "盛岡", "八戸", "青森"], 0.15, (1898, 1904), None),
]
SRC = ["wiki:economy/transport-plan.md", "wiki:editorial/dice-rolls-roads.md", "ext:gsi_dem", "ext:natural_earth_10m"]


def main():
    rng = random.Random(SEED)
    grid = R.Grid()
    ne = gpd.read_file(f"zip://{GEO / 'raw' / 'natural_earth_10m' / 'ne_10m_roads.zip'}", bbox=(122, 23, 149, 46))
    grid.burn_history([g for gm in ne.geometry for g in getattr(gm, "geoms", [gm])])
    e = np.where(np.isnan(grid.elev), 0, np.maximum(grid.elev, 0))
    slope = (grid.base - 1 - R.ALT_W * e) / R.SLOPE_W
    base = 1 + GRADE_F * R.SLOPE_W * slope + R.ALT_W * e
    c = base * grid.cell_m / 1000.0
    cost = np.where(grid.hist, c * R.HIST_F, c)
    cost[~np.isfinite(grid.base)] = np.inf

    built, feats, log = set(), [], {"seed": SEED, "corridors": []}
    for cid, name, via, p, (a, b), need in CORRIDORS:
        if need and need not in built:
            log["corridors"].append({"id": cid, "name": name, "p": p, "roll": None, "built": False, "note": f"{need} が建設されないため判定しない"})
            continue
        roll = rng.random()
        ok = roll < p
        rec = {"id": cid, "name": name, "p": p, "roll": round(roll, 3), "built": ok}
        if ok:
            y = rng.randint(a, b)
            line = grid.route([N[v] for v in via], cost)
            km = R.length_km(line)
            built.add(cid)
            rec.update(year=y, km=round(km))
            feats.append({"type": "Feature", "properties": {
                "id": f"road_kosoku_{cid}", "version": 1, "name": f"高速国道 {name}", "class": "kosoku", "from": str(y), "to": None,
                "ranks": [{"from": str(y), "to": None, "rank": "高速国道"}], "km": round(km, 1), "status": "provisional", "method": "dice",
                "geometry_method": "estimated", "sources": SRC,
                "note": f"15年計画の高規格馬車道。経由地：{'・'.join(via)}。建設は確率{p}のダイス（出目{roll:.2f}）、完成年は{a}〜{b}年のダイス。経路は緩勾配を重んじた推定。"},
                "geometry": shapely.geometry.mapping(line)})
        log["corridors"].append(rec)
        print(name, p, round(roll, 2), "→", f"{rec.get('year')}年 {rec.get('km')}km" if ok else "建設しない")
    path = GEO / "geometry" / "roads.geojson"
    fc = json.loads(path.read_text())
    fc["features"] = [f for f in fc["features"] if f["properties"]["class"] != "kosoku"] + feats
    path.write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")) + "\n")
    log["total_km"] = sum(c.get("km", 0) for c in log["corridors"])
    (GEO / "events" / "kosoku_rolls.json").write_text(json.dumps(log, ensure_ascii=False, indent=1) + "\n")
    print("計", log["total_km"], "km")


if __name__ == "__main__":
    main()
