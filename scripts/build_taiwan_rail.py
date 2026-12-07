#!/usr/bin/env python3
"""台湾の鉄道（幹線と支線・地域線）を決める（作者承認の方針、2026年12月）。

幹線：承認した区間と時期で、開業年をダイス、経路を標高（AWS Terrain Tiles）と現代の主要路線（Natural Earth）から推定。
  経営は帝国（台湾総督府鉄道）、軌間1435mm。
支線・地域線：拠点（GeoNames の人口のある町と、5km ごとに間引いた村。標高800m以上の村は除く）を結ぶ候補から、
  時期ごとにダイスで選び、台湾等の営業距離（wiki: economy/railway-history.md の表）に合わせる。
  経営は帝国80%・民間20%（民間は製糖会社・島津系・フランス系・イギリス系の特許会社）。民間の線は軌間762mm。
台湾の鉄道は複線化・電化しない（作者承認）。
出力：geography/geometry/railways.geojson の rail_tw_*（幹線）・rail_twbr_*（支線）。記録は geography/events/taiwan_rail_rolls.json
使い方：python scripts/build_taiwan_rail.py（build_trunk_lines.py・build_branch_lines.py の後）
"""
import json
import math
import pathlib
import random
import sys
import zipfile
from collections import defaultdict

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from scipy.spatial import cKDTree

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import rail_routing as R  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
SEED = 20261216
N = {"基隆": (121.741, 25.131), "八堵": (121.729, 25.108), "台北": (121.517, 25.048), "新竹": (120.971, 24.802), "竹南": (120.873, 24.686),
     "苗栗": (120.820, 24.565), "台中": (120.686, 24.137), "彰化": (120.538, 24.081), "大甲": (120.622, 24.344), "嘉義": (120.441, 23.479),
     "台南": (120.212, 22.997), "打狗": (120.280, 22.620), "屏東": (120.486, 22.669), "瑞芳": (121.806, 25.108), "頭城": (121.823, 24.858),
     "宜蘭": (121.753, 24.757), "蘇澳": (121.851, 24.596), "花蓮港": (121.601, 23.993), "玉里": (121.312, 23.336), "台東": (121.123, 22.790)}
SEGMENTS = [  # (id, 名前, 経由地, 時期)
    ("tw_keelung_taipei", "基隆–台北", ["基隆", "八堵", "台北"], (1893, 1897)),
    ("tw_taipei_shinchiku", "台北–新竹", ["台北", "新竹"], (1895, 1900)),
    ("tw_takao_kagi", "打狗–台南–嘉義", ["打狗", "台南", "嘉義"], (1897, 1903)),
    ("tw_shinchiku_kagi", "新竹–台中–嘉義", ["新竹", "竹南", "苗栗", "台中", "彰化", "嘉義"], (1900, 1908)),
    ("tw_takao_heito", "打狗–屏東", ["打狗", "屏東"], (1907, 1913)),
    ("tw_coast", "竹南–彰化（海岸）", ["竹南", "大甲", "彰化"], (1918, 1924)),
    ("tw_giran", "八堵–宜蘭–蘇澳", ["八堵", "瑞芳", "頭城", "宜蘭", "蘇澳"], (1915, 1924)),
    ("tw_karenko_taito", "花蓮港–台東", ["花蓮港", "玉里", "台東"], (1910, 1926)),
]
TOTAL = {1905: 300, 1914: 800, 1920: 1100, 1930: 1700, 1937: 2000}  # 台湾等の営業距離（km）
PERIODS = [(1891, 1905), (1906, 1914), (1915, 1920), (1921, 1930), (1931, 1937)]
K, MAX_KM, VILLAGE_KM, DETOUR_MAX, ROUGH_MAX, MAX_ELEV = 6, 30, 5.0, 1.5, 8.0, 800
IMP_P = 0.8
PRIVATE = [("民間（製糖会社。領主系・独立系の共同出資）", 0.5), ("民間（島津系の特許会社）", 0.2),
           ("民間（フランス系の特許会社）", 0.2), ("民間（イギリス系の特許会社）", 0.1)]
SRC = ["wiki:regions/taiwan.md", "wiki:economy/railway-history.md", "wiki:editorial/dice-rolls-railways.md",
       "ext:aws_terrain_tiles", "ext:natural_earth_10m"]


def nodes(grid):
    g = pd.read_csv(zipfile.ZipFile(GEO / "raw" / "geonames_tw" / "TW.zip").open("TW.txt"), sep="\t", header=None, low_memory=False)
    g = g[(g[6] == "P") & g[4].between(21.8, 25.4) & g[5].between(119.9, 122.1)]  # 本島（澎湖を除く）
    towns = g[g[14] > 0]
    rows = [{"name": k, "type": "trunk", "w": 3.0, "x": x, "y": y} for k, (x, y) in N.items()]
    for _, r in towns.iterrows():
        rows.append({"name": r[1], "type": "town", "w": float(np.clip(1 + math.log10(r[14] / 50000), 0.5, 3)), "x": r[5], "y": r[4]})
    vil = g[g[14] == 0]
    df = pd.DataFrame(rows)
    kx = math.cos(math.radians(23.7)) * 111
    tree = cKDTree(np.c_[df.x * kx, df.y * 111])
    kept = []
    for _, r in vil.sample(frac=1, random_state=0).iterrows():
        rc = grid.rc(r[5], r[4])
        e = grid.elev[rc] if 0 <= rc[0] < grid.elev.shape[0] and 0 <= rc[1] < grid.elev.shape[1] else np.nan
        if not np.isfinite(e) or e > MAX_ELEV:
            continue
        p = (r[5] * kx, r[4] * 111)
        if tree.query(p)[0] < VILLAGE_KM:
            continue
        if kept and cKDTree(np.array(kept)).query(p)[0] < VILLAGE_KM:
            continue
        kept.append(p)
        rows.append({"name": r[1], "type": "village", "w": 0.4, "x": r[5], "y": r[4]})
    # 2km 以内の重なりは重みの大きい方へ
    df = pd.DataFrame(rows).sort_values("w", ascending=False).reset_index(drop=True)
    keep, pts = [], []
    for i, r in df.iterrows():
        p = (r.x * kx, r.y * 111)
        if pts and cKDTree(np.array(pts)).query(p)[0] < 2.0:
            continue
        keep.append(i); pts.append(p)
    return df.loc[keep].reset_index(drop=True)


def main():
    rng = random.Random(SEED)
    grid = R.Grid(R.DEM_TW)
    ne = gpd.read_file(f"zip://{R.NE_RAIL}", bbox=(119.5, 21.5, 122.5, 25.5))
    grid.burn_history([g for gm in ne.geometry for g in getattr(gm, "geoms", [gm])])
    cost = grid.cost()

    # 幹線
    feats, log = [], {"seed": SEED, "trunk": [], "branch": []}
    opened = {}  # 拠点名 → 鉄道が来た年
    lines_geo = []
    for sid, name, via, (a, b) in SEGMENTS:
        line = grid.route([N[v] for v in via], cost)
        y = rng.randint(a, b)
        km = R.length_km(line)
        for v in via:
            opened[v] = min(opened.get(v, 9999), y)
        lines_geo.append((y, line))
        log["trunk"].append({"id": sid, "name": name, "period": [a, b], "opened": y, "km": round(km)})
        feats.append({"type": "Feature", "properties": {
            "id": f"rail_{sid}", "version": 1, "name": name, "class": "trunk", "region": "台湾", "from": str(y), "to": None, "gauge": 1435,
            "owners": [{"from": str(y), "to": None, "owner": "帝国（台湾総督府鉄道）", "kind": "imperial"}], "km": round(km, 1),
            "status": "provisional", "method": "dice", "geometry_method": "estimated", "sources": SRC,
            "note": f"経由地：{'・'.join(via)}。経路は標高と現代の主要路線を参照した推定。開業年は{a}〜{b}年のダイス。"},
            "geometry": shapely.geometry.mapping(line)})
        print(y, name, round(km), "km")

    # 支線の拠点と候補
    df = nodes(grid)
    kx = math.cos(math.radians(23.7)) * 111
    P = np.c_[df.x * kx, df.y * 111]
    tree = cKDTree(P)
    cands = {}
    for i in range(len(df)):
        ds, js = tree.query(P[i], K + 1)
        for d, j in zip(ds[1:], js[1:]):
            if d > MAX_KM or (min(i, j), max(i, j)) in cands:
                continue
            try:
                line = grid.route([(df.x[i], df.y[i]), (df.x[j], df.y[j])], cost, margin=25)
            except ValueError:  # 陸でつながらない（離島など）
                continue
            km = R.length_km(line)
            pts = [line.interpolate(t, normalized=True) for t in np.linspace(0, 1, 20)]
            vals = [grid.base[grid.rc(q.x, q.y)] for q in pts]
            vals = [v for v in vals if np.isfinite(v)]
            rough = float(np.mean(vals)) if vals else 9.0
            if km > DETOUR_MAX * max(d, 1) + 2:
                continue
            if rough > ROUGH_MAX and df.type[i] == "village" and df.type[j] == "village":
                continue
            cands[(min(i, j), max(i, j))] = {"a": min(i, j), "b": max(i, j), "km": km, "rough": rough, "line": line}
    print("拠点", len(df), "候補", len(cands))

    # 拠点に鉄道が来た年（幹線の近く）
    conn = np.full(len(df), 9999)
    pts = shapely.points(df.x.values, df.y.values)
    for y, g in lines_geo:
        near = shapely.dwithin(pts, g, 0.02)
        conn[near] = np.minimum(conn[near], y)
    occupied = shapely.union_all([g for _, g in lines_geo]).buffer(0.012)
    out = []
    deg = defaultdict(int)
    for (p0, p1) in PERIODS:
        target = TOTAL[p1] - sum(R.length_km(g) for y, g in lines_geo if y <= p1) - sum(o["km"] for o in out)
        while target > 0:
            pool, wts = [], []
            for k, c in cands.items():
                a, b = c["a"], c["b"]
                ca, cb = conn[a] <= p1, conn[b] <= p1
                if ca == cb:  # 片方だけがつながっている候補（網から伸びる）
                    continue
                w = math.sqrt(df.w[a] * df.w[b]) * 10 / (c["km"] + 5) / c["rough"] ** 2
                if deg[a if ca else b] >= 3:
                    w *= 0.3
                pool.append(k); wts.append(w)
            if not pool:
                break
            k = rng.choices(pool, weights=wts)[0]
            c = cands.pop(k)
            if c["line"].intersection(occupied).length > 0.5 * c["line"].length:
                continue
            a, b = c["a"], c["b"]
            src = a if conn[a] <= p1 else b
            y = rng.randint(max(p0, conn[src]), p1)
            if rng.random() < IMP_P:
                owner, kind, gauge = "帝国（台湾総督府鉄道）", "imperial", 1435
            else:
                owner = rng.choices([o for o, _ in PRIVATE], weights=[w for _, w in PRIVATE])[0]
                kind, gauge = "private", 762
            dst = b if src == a else a
            conn[dst] = min(conn[dst], y)
            deg[a] += 1; deg[b] += 1
            occupied = occupied.union(c["line"].buffer(0.012))
            out.append({"a": int(a), "b": int(b), "km": round(c["km"], 1), "rough": round(c["rough"], 2), "opened": y, "owner": owner,
                        "kind": kind, "gauge": gauge, "period": [p0, p1], "line": c["line"]})
            target -= c["km"]

    # 系統：同じ経営者の区間が二つだけ集まる拠点（幹線の駅を除く）でつなぐ
    parent = list(range(len(out)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    at = defaultdict(list)
    for i, o in enumerate(out):
        at[o["a"]].append(i); at[o["b"]].append(i)
    for v, es in at.items():
        if len(es) == 2 and conn[v] >= min(out[e]["opened"] for e in es) and out[es[0]]["owner"] == out[es[1]]["owner"] and df.type[v] != "trunk":
            parent[find(es[0])] = find(es[1])
    groups = defaultdict(list)
    for i in range(len(out)):
        groups[find(i)].append(i)
    rid = {}
    for n, (g, es) in enumerate(sorted(groups.items(), key=lambda kv: min(out[e]["opened"] for e in kv[1])), 1):
        ends = defaultdict(int)
        for e in es:
            ends[out[e]["a"]] += 1; ends[out[e]["b"]] += 1
        term = [v for v, c in ends.items() if c == 1] or [out[es[0]]["a"], out[es[0]]["b"]]
        nm = f"{df.name[term[0]]}–{df.name[term[-1]]}線"
        for e in es:
            rid[e] = (f"ln_tw_{n:03d}", nm)
    for i, o in enumerate(out, 1):
        r_id, r_nm = rid[i - 1]
        nm = f"{df.name[o['a']]}–{df.name[o['b']]}"
        feats.append({"type": "Feature", "properties": {
            "id": f"rail_twbr_{i:04d}", "version": 1, "name": nm, "class": "branch", "region": "台湾", "from": str(o["opened"]), "to": None,
            "gauge": o["gauge"], "owners": [{"from": str(o["opened"]), "to": None, "owner": o["owner"], "kind": o["kind"]}], "km": o["km"],
            "status": "provisional", "method": "dice", "geometry_method": "estimated", "sources": SRC + ["ext:geonames_tw"],
            "route": r_nm, "route_id": r_id,
            "note": f"台湾の支線・地域線（{o['period'][0]}〜{o['period'][1]}年の時期のダイス）。拠点名は GeoNames の現代の表記。経路は標高と現代の主要路線を参照した推定。"},
            "geometry": shapely.geometry.mapping(o["line"])})
        log["branch"].append({k: v for k, v in o.items() if k != "line"} | {"id": f"rail_twbr_{i:04d}", "name": nm, "route_id": r_id})

    path = GEO / "geometry" / "railways.geojson"
    fc = json.loads(path.read_text())
    fc["features"] = [f for f in fc["features"] if not f["properties"]["id"].startswith("rail_tw")] + feats
    path.write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")))
    by = {}
    for y in sorted(TOTAL):
        tr = sum(t["km"] for t in log["trunk"] if t["opened"] <= y)
        br = sum(b["km"] for b in log["branch"] if b["opened"] <= y)
        by[y] = {"trunk": round(tr), "branch": round(br), "total": round(tr + br), "target": TOTAL[y]}
    kinds = defaultdict(float)
    for b in log["branch"]:
        kinds[b["owner"]] += b["km"]
    log["summary"] = {"km_by_year": by, "branch_by_owner": {k: round(v) for k, v in kinds.items()}, "nodes": len(df), "candidates": len(cands),
                      "routes": len(groups)}
    (GEO / "events" / "taiwan_rail_rolls.json").write_text(json.dumps(log, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(log["summary"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
