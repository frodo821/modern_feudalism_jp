#!/usr/bin/env python3
"""道路の層を作る（作者承認の方針、2026年12月）。

五街道：宿場の位置と順序（geography/raw/posttowns）を経由地として、標高と現代の主要道路（Natural Earth）を参照した
  最小コスト経路で結ぶ。東海道の宮–桑名は七里の渡し（海路）。1868年からあり、1889年に国道。
ほかの道路（拠点の方式。鉄道の支線と同じ考え方）：都市・町・郡の拠点（鉄道の支線と同じ拠点）と五街道の宿場を、
  相対近傍グラフ（ほかの拠点を間にはさまない近い組）で結び、最小コスト経路を引く。経路の参照には現代の主要道路と
  五街道以外の街道（脇往還）の宿場の並びを使う。本土の道は1868年からある（推定）。北海道の道は、両端の郡の開拓の年
  （家に授封された年。帝国直轄のままなら1869年。渡島国は1868年）の遅い方にダイスの0〜5年を足した年にできる。
1889年の帝国交通例：五街道と、隣り合う都市どうし（都市の相対近傍グラフ、本土150km・北海道250km以内）を結ぶ最短の道を国道とし、
  ほかを領道（領国が管理）とする。
出力：geography/geometry/roads.geojson（road_*）、geography/events/road_rolls.json
使い方：python scripts/build_roads.py
"""
import json
import math
import pathlib
import pickle
import random
import sys

import geopandas as gpd
import networkx as nx
import numpy as np
import shapely
from scipy.spatial import Delaunay, cKDTree
from shapely.geometry import shape

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import rail_routing as R  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
SEED = 20261217
GOKAIDO = {"tokaido": "東海道", "nakasendo": "中山道", "koshu": "甲州街道", "nikko": "日光街道", "oshu": "奥州街道"}
FERRY = {("tokaido", "宮宿", "桑名宿"): "七里の渡し"}
MAX_KM, MAX_KM_HK = 40, 60
DETOUR_MAX = 1.8
OVERLAP = 0.6
KOKUDO_KM, KOKUDO_KM_HK = 150, 250
SRC = ["wiki:economy/transport-plan.md", "wiki:editorial/dice-rolls-roads.md", "ext:posttowns", "ext:gsi_dem", "ext:natural_earth_10m"]
NE_ROADS = GEO / "raw" / "natural_earth_10m" / "ne_10m_roads.zip"


def rng_edges(P):
    """相対近傍グラフの辺（Delaunay の辺のうち、両端からの距離がともに短い第三の点がないもの）。"""
    tri = Delaunay(P)
    cand = set()
    for s in tri.simplices:
        for i in range(3):
            a, b = sorted((s[i], s[(i + 1) % 3]))
            cand.add((a, b))
    tree = cKDTree(P)
    out = []
    for a, b in cand:
        d = np.linalg.norm(P[a] - P[b])
        ok = True
        for w in tree.query_ball_point((P[a] + P[b]) / 2, d):
            if w in (a, b):
                continue
            if max(np.linalg.norm(P[a] - P[w]), np.linalg.norm(P[b] - P[w])) < d:
                ok = False
                break
        if ok:
            out.append((a, b, d))
    return out


def main():
    rng = random.Random(SEED)
    grid = R.Grid()
    posts = json.loads((GEO / "raw" / "posttowns" / "roads_posttowns.json").read_text())["routes"]
    ne = gpd.read_file(f"zip://{NE_ROADS}", bbox=(122, 23, 149, 46))
    ref = [g for gm in ne.geometry for g in getattr(gm, "geoms", [gm])]
    # 脇往還の宿場の並び（30km 未満の間）も経路の参照にする
    for r in posts:
        if r["id"] in GOKAIDO:
            continue
        st = [(s["lon"], s["lat"]) for s in r["stations"] if s["lon"] is not None]
        for a, b in zip(st[:-1], st[1:]):
            if R.length_km(shapely.LineString([a, b])) < 30:
                ref.append(shapely.LineString([a, b]))
    grid.burn_history(ref)
    cost = grid.cost()

    feats, log = [], {"seed": SEED, "gokaido": [], "roads": []}
    # 五街道
    post_nodes = []  # (名前, lon, lat)
    gok_lines = []
    for r in posts:
        if r["id"] not in GOKAIDO:
            continue
        st = [s for s in r["stations"] if s["lon"] is not None]
        parts, cur = [], [st[0]]
        for a, b in zip(st[:-1], st[1:]):
            if (r["id"], a["name"], b["name"]) in FERRY:
                parts.append(("land", cur)); parts.append(("ferry", [a, b])); cur = [b]
            else:
                cur.append(b)
        parts.append(("land", cur))
        segs = []
        for kind, ss in parts:
            pts = [(s["lon"], s["lat"]) for s in ss]
            if len(pts) < 2:
                continue
            segs.append(grid.route(pts, cost) if kind == "land" else shapely.LineString(pts))
        line = shapely.MultiLineString([g for s in segs for g in getattr(s, "geoms", [s])])
        km = sum(R.length_km(s) for s, (k, _) in zip(segs, [p for p in parts if len(p[1]) >= 2]) if k == "land")
        gok_lines.extend(segs)
        for s in st:
            post_nodes.append((s["name"], s["lon"], s["lat"]))
        name = GOKAIDO[r["id"]]
        missing = [s["name"] for s in r["stations"] if s["lon"] is None]
        feats.append({"type": "Feature", "properties": {
            "id": f"road_{r['id']}", "version": 1, "name": name, "class": "gokaido", "from": "1868", "to": None,
            "ranks": [{"from": "1868", "to": "1889", "rank": "五街道"}, {"from": "1889", "to": None, "rank": "国道"}],
            "km": round(km, 1), "status": "provisional", "method": "historical", "geometry_method": "estimated", "sources": SRC,
            "note": f"{r['from']}–{r['to']}。宿場{len(st)}を経由地とした推定経路" + (f"（位置不明の宿場：{'・'.join(missing)}）" if missing else "") +
                    ("。宮–桑名は七里の渡し（海路）" if r["id"] == "tokaido" else "") + "。"},
            "geometry": shapely.geometry.mapping(line)})
        log["gokaido"].append({"id": r["id"], "name": name, "km": round(km), "stations": len(st), "missing": missing})
        print(name, round(km), "km")
    gok_union = shapely.union_all(gok_lines).buffer(0.01)

    # 拠点
    df, _ = pickle.loads((GEO / "raw" / "cache_branch_candidates.pkl").read_bytes())
    nodes = df[df.type.isin(["city", "town", "gun"])].reset_index(drop=True)
    names = list(nodes["name"]); xs = list(nodes.x); ys = list(nodes.y); typ = list(nodes.type); hk = list(nodes.region == "北海道")
    for nm, x, y in post_nodes:
        names.append(nm); xs.append(x); ys.append(y); typ.append("post"); hk.append(False)
    # 近すぎる拠点（1.5km 以内）はまとめる（宿場を残す）
    kx = math.cos(math.radians(36)) * 111
    P_all = np.c_[np.array(xs) * kx, np.array(ys) * 111]
    order = sorted(range(len(names)), key=lambda i: 0 if typ[i] == "post" else 1)
    keep, kp = [], []
    for i in order:
        if kp and cKDTree(np.array(kp)).query(P_all[i])[0] < 1.5:
            continue
        keep.append(i); kp.append(P_all[i])
    names = [names[i] for i in keep]; xs = [xs[i] for i in keep]; ys = [ys[i] for i in keep]
    typ = [typ[i] for i in keep]; hk = [hk[i] for i in keep]
    P = np.c_[np.array(xs) * kx, np.array(ys) * 111]
    print("拠点", len(names))

    # 北海道の開拓の年
    dist = gpd.read_file(GEO / "geometry" / "districts.geojson")[["id", "geometry"]]
    lord = {r["territory_id"]: r["history"] for r in json.loads((GEO / "assignments" / "lordship.json").read_text())["records"]}

    oshima = shapely.union_all([shape(f["geometry"]) for f in json.loads((GEO / "geometry" / "provinces.geojson").read_text())["features"]
                                if f["properties"]["name"] == "渡島"])

    def settle(x, y):
        if oshima.contains(shapely.Point(x, y)):
            return 1868  # 渡島（松前・函館・江差）は1868年より前から和人の地
        hit = dist[dist.contains(shapely.Point(x, y))]
        if not len(hit):
            return 1869
        h = lord.get(hit.iloc[0]["id"], [])
        for rec in h:
            if any(z["holder"].startswith("house") for z in rec["lordship"]):
                return max(int(rec["from"][:4]), 1868)
        return 1869

    edges = []
    for region_hk in (False, True):
        idx = [i for i in range(len(names)) if hk[i] == region_hk]
        for a, b, d in rng_edges(P[idx]):
            ia, ib = idx[a], idx[b]
            if d > (MAX_KM_HK if region_hk else MAX_KM):
                continue
            if typ[ia] == "post" and typ[ib] == "post":
                continue  # 宿場どうしは五街道
            edges.append((ia, ib, d))
    edges.sort(key=lambda e: e[2])
    accepted, occ = [], None
    for ia, ib, d in edges:
        try:
            line = grid.route([(xs[ia], ys[ia]), (xs[ib], ys[ib])], cost, margin=25)
        except ValueError:
            continue
        km = R.length_km(line)
        if km > DETOUR_MAX * d + 3:
            continue
        if line.intersection(gok_union).length > OVERLAP * line.length:
            continue
        if occ is not None and line.intersection(occ).length > OVERLAP * line.length:
            continue
        occ = line.buffer(0.008) if occ is None else occ.union(line.buffer(0.008))
        accepted.append((ia, ib, km, line))
    print("道", len(accepted))

    # 年
    settle_cache = {}
    road_year = []
    for ia, ib, km, line in accepted:
        if hk[ia]:
            ys_ = []
            for i in (ia, ib):
                if i not in settle_cache:
                    settle_cache[i] = settle(xs[i], ys[i])
                ys_.append(settle_cache[i])
            y0 = max(ys_)
            y = y0 if y0 <= 1868 else y0 + rng.randint(0, 5)
        else:
            y = 1868
        road_year.append(y)

    # 国道（1889年）：隣り合う都市どうしの最短の道
    G = nx.Graph()
    for k, (ia, ib, km, line) in enumerate(accepted):
        G.add_edge(ia, ib, km=km, eid=k)
    # 五街道は宿場の順に辺として加える
    pos = {(round(xs[i], 5), round(ys[i], 5)): i for i in range(len(names))}
    for r in posts:
        if r["id"] not in GOKAIDO:
            continue
        st = [s for s in r["stations"] if s["lon"] is not None]
        for a, b in zip(st[:-1], st[1:]):
            ia, ib = pos.get((round(a["lon"], 5), round(a["lat"], 5))), pos.get((round(b["lon"], 5), round(b["lat"], 5)))
            if ia is not None and ib is not None and ia != ib:
                G.add_edge(ia, ib, km=R.length_km(shapely.LineString([(a["lon"], a["lat"]), (b["lon"], b["lat"])])), eid=None)
    # 宿場と、近くの拠点（3km 以内）をつなぐ（五街道に乗り換えられるように）
    tree = cKDTree(P)
    for i in range(len(names)):
        if typ[i] == "post":
            for j in tree.query_ball_point(P[i], 3.0):
                if j != i and not G.has_edge(i, j):
                    G.add_edge(i, j, km=float(np.linalg.norm(P[i] - P[j])), eid=None)
    kokudo = set()
    for region_hk in (False, True):
        cities = [i for i in range(len(names)) if typ[i] == "city" and hk[i] == region_hk and i in G]
        if len(cities) < 2:
            continue
        for a, b, d in rng_edges(P[cities]):
            if d > (KOKUDO_KM_HK if region_hk else KOKUDO_KM):
                continue
            ia, ib = cities[a], cities[b]
            try:
                path = nx.shortest_path(G, ia, ib, weight="km")
            except nx.NetworkXNoPath:
                continue
            for u, v in zip(path[:-1], path[1:]):
                e = G[u][v]["eid"]
                if e is not None:
                    kokudo.add(e)

    for k, ((ia, ib, km, line), y) in enumerate(zip(accepted, road_year)):
        later = "国道" if k in kokudo else "領道"
        if y < 1889:
            ranks = [{"from": str(y), "to": "1889", "rank": "道"}, {"from": "1889", "to": None, "rank": later}]
        else:
            ranks = [{"from": str(y), "to": None, "rank": later}]
        name = f"{names[ia]}–{names[ib]}"
        feats.append({"type": "Feature", "properties": {
            "id": f"road_{k + 1:05d}", "version": 1, "name": name, "class": "road", "region": "北海道" if hk[ia] else None,
            "from": str(y), "to": None, "ranks": ranks, "km": round(km, 1), "status": "provisional",
            "method": "dice" if hk[ia] and y > 1868 else "estimated", "geometry_method": "estimated", "sources": SRC,
            "note": "拠点を結ぶ推定の道（拠点の方式）。" + ("北海道の開拓の年にダイスの0〜5年を足した年にできる。" if hk[ia] and y > 1868 else "1868年からあるとする。") +
                    ("1889年の帝国交通例で国道。" if k in kokudo else "1889年から領道。")},
            "geometry": shapely.geometry.mapping(line)})
        log["roads"].append({"id": f"road_{k + 1:05d}", "name": name, "km": round(km, 1), "from": y, "kokudo": k in kokudo, "hokkaido": hk[ia]})
    (GEO / "geometry" / "roads.geojson").write_text(json.dumps(
        {"type": "FeatureCollection", "license": "CC BY-SA 4.0",
         "attribution": "宿場の位置は Wikidata・国土地理院 地名検索、経路は国土地理院 標高タイルと Natural Earth を参照して推定", "features": feats},
        ensure_ascii=False, separators=(",", ":")) + "\n")
    s = {"gokaido_km": round(sum(g["km"] for g in log["gokaido"])),
         "roads": len(log["roads"]), "roads_km": round(sum(r["km"] for r in log["roads"])),
         "kokudo_km_1889": round(sum(g["km"] for g in log["gokaido"]) + sum(r["km"] for r in log["roads"] if r["kokudo"] and r["from"] <= 1889)),
         "kokudo_km_1937": round(sum(g["km"] for g in log["gokaido"]) + sum(r["km"] for r in log["roads"] if r["kokudo"])),
         "hokkaido_km_by_year": {y: round(sum(r["km"] for r in log["roads"] if r["hokkaido"] and r["from"] <= y)) for y in (1868, 1880, 1890, 1900, 1910, 1937)}}
    log["summary"] = s
    (GEO / "events" / "road_rolls.json").write_text(json.dumps(log, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(s, ensure_ascii=False))


if __name__ == "__main__":
    main()
