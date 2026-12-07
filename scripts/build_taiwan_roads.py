#!/usr/bin/env python3
"""台湾の道路を置く（拠点の方式。本土の build_roads.py と同じ考え方）。ダイスは使わない。

拠点：台湾の鉄道と同じ拠点（GeoNames の町と、5km ごとに間引いた村。標高800m以上の村は除く）。
道：拠点の相対近傍グラフ（25km 以内）の組を、標高（AWS Terrain Tiles）と現代の主要道路（Natural Earth）を参照した
  最小コスト経路で結ぶ。大回り（直線の1.8倍超）と、既に引いた道と6割以上重なる組は除く。
年：清代からの道がある西部の平野と宜蘭は1889年（割譲）から、東部（花蓮港–台東の縦谷と海岸）は1900年から（推定）。
格付け：主要な拠点（台湾の鉄道の幹線の経由地）の隣り合う組を結ぶ最短の道を官道（台湾総督府が管理）、ほかを地方道とする。
  台湾は帝国交通例の国道・領道の区分の外にある（帝国特別領）。高速国道・改良は置かない。
拠点名は GeoNames の漢字表記（現代）。
出力：geography/geometry/roads.geojson に road_tw_*（build_roads.py・roll_kosoku.py の後）
"""
import json
import math
import pathlib
import re
import sys
import zipfile

import geopandas as gpd
import networkx as nx
import numpy as np
import pandas as pd
import shapely
from scipy.spatial import cKDTree

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import rail_routing as R  # noqa: E402
from build_roads import rng_edges  # noqa: E402
from build_taiwan_rail import N as TW_N, nodes  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
MAX_KM, DETOUR_MAX, OVERLAP = 25, 1.8, 0.6
CJK = re.compile(r"^[一-鿿]{2,6}$")
RENAME = {"高雄": "打狗"}  # 幹線の経由地の表記にそろえる（1920年の改称は本世界線で未定）
SRC = ["wiki:regions/taiwan.md", "wiki:editorial/dice-rolls-roads.md", "ext:geonames_tw", "ext:aws_terrain_tiles", "ext:natural_earth_10m"]


def east(x, y):
    return x > 121.15 and y < 24.25  # 花蓮港以南の東部


def main():
    grid = R.Grid(R.DEM_TW)
    ne = gpd.read_file(f"zip://{GEO / 'raw' / 'natural_earth_10m' / 'ne_10m_roads.zip'}", bbox=(119.5, 21.5, 122.5, 25.5))
    grid.burn_history([g for gm in ne.geometry for g in getattr(gm, "geoms", [gm])])
    cost = grid.cost()
    df = nodes(grid)
    kx = math.cos(math.radians(23.7)) * 111
    P = np.c_[df.x * kx, df.y * 111]
    # 漢字の名前
    gn = pd.read_csv(zipfile.ZipFile(GEO / "raw" / "geonames_tw" / "TW.zip").open("TW.txt"), sep="\t", header=None, low_memory=False)
    gn = gn[gn[6] == "P"]
    kanji, kp, kn = {}, [], []
    for _, r in gn.iterrows():
        alts = [a for a in str(r[3]).split(",") if CJK.match(a)]
        if alts and r[1] not in kanji:
            a = alts[0]
            a = a[:-1] if len(a) > 2 and a[-1] in "市區区鎮鄉里村" else a
            kanji[r[1]] = RENAME.get(a, a)
            kp.append((r[5] * kx, r[4] * 111)); kn.append(kanji[r[1]])
    tk = cKDTree(np.array(kp))

    def jname(i):
        nm = df["name"][i]
        if re.search(r"[一-鿿]", nm):
            return nm
        if nm in kanji:
            return kanji[nm]
        d, j = tk.query(P[i])
        return kn[j] if d <= 6 else nm

    edges = sorted(((a, b, d) for a, b, d in rng_edges(P) if d <= MAX_KM), key=lambda e: e[2])
    acc, occ = [], None
    for a, b, d in edges:
        try:
            line = grid.route([(df.x[a], df.y[a]), (df.x[b], df.y[b])], cost, margin=25)
        except ValueError:
            continue
        km = R.length_km(line)
        if km > DETOUR_MAX * d + 3:
            continue
        if occ is not None and line.intersection(occ).length > OVERLAP * line.length:
            continue
        occ = line.buffer(0.008) if occ is None else occ.union(line.buffer(0.008))
        acc.append((a, b, km, line))
    G = nx.Graph()
    for k, (a, b, km, _) in enumerate(acc):
        G.add_edge(a, b, km=km, eid=k)
    main_nodes = [i for i in range(len(df)) if df.type[i] == "trunk" and i in G]
    kan = set()
    Pm = P[main_nodes]
    for a, b, d in rng_edges(Pm):
        try:
            path = nx.shortest_path(G, main_nodes[a], main_nodes[b], weight="km")
        except nx.NetworkXNoPath:
            continue
        for u, v in zip(path[:-1], path[1:]):
            kan.add(G[u][v]["eid"])
    feats = []
    for k, (a, b, km, line) in enumerate(acc):
        y = 1900 if east(df.x[a], df.y[a]) or east(df.x[b], df.y[b]) else 1889
        rank = "官道" if k in kan else "地方道"
        feats.append({"type": "Feature", "properties": {
            "id": f"road_tw_{k + 1:04d}", "version": 1, "name": f"{jname(a)}–{jname(b)}" if jname(a) != jname(b) else f"{jname(a)}近郊の道", "class": "road", "region": "台湾",
            "from": str(y), "to": None, "ranks": [{"from": str(y), "to": None, "rank": rank}], "km": round(km, 1), "status": "provisional",
            "method": "estimated", "geometry_method": "estimated", "sources": SRC,
            "note": f"台湾の拠点を結ぶ推定の道。{'東部は1900年から' if y == 1900 else '清代からの道として割譲の1889年から'}。{'官道（台湾総督府が管理）' if rank == '官道' else '地方道'}。拠点名は GeoNames の漢字表記（現代）。"},
            "geometry": shapely.geometry.mapping(line)})
    path = GEO / "geometry" / "roads.geojson"
    fc = json.loads(path.read_text())
    fc["features"] = [f for f in fc["features"] if not f["properties"]["id"].startswith("road_tw_")] + feats
    path.write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")) + "\n")
    tot = sum(f["properties"]["km"] for f in feats)
    kd = sum(f["properties"]["km"] for f in feats if f["properties"]["ranks"][0]["rank"] == "官道")
    print("拠点", len(df), "道", len(feats), round(tot), "km", "官道", round(kd), "km", "東部", sum(1 for f in feats if f["properties"]["from"] == "1900"))


if __name__ == "__main__":
    main()
