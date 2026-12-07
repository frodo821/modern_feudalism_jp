#!/usr/bin/env python3
"""鉄道の電化の有無と年をダイスで決める（幹線は区間ごと、支線は系統ごと）。

目標（wiki: economy/transport-plan.md、economy/energy-1937.md）：1937年の電化13,500km（本土・北海道。台湾は電化しない）、
うち主要幹線の電化率65%（幹線6,570kmの約4,270km）、残り約9,230kmが支線・地域線。

線ごとに、次の地帯を通る割合（0〜1）を求め、1937年までに電化する確率を組み合わせで決める
  p = 1 − (1 − b) × Π(1 − 重み × 割合)、そのうえで炭田沿いは ×(1 − 0.5 × 炭田の割合 ×（1 − 大都市圏の割合）)
  - 大都市圏：江戸50km・大坂45km・京都35km・名古屋35km・横浜30km・神戸30km 以内
  - 都市（支線のみ）：人口15万以上の幹線の都市から15km以内
  - 複線（幹線のみ）：1937年までに複線
  - 山岳：格子の険しさ（rail_routing の base の平均）が2.5〜4.5で0〜1。幹線は需要の比（rail_demand_network.py）÷0.5（上限1）を掛ける
  - 水力：水力の地帯から15km、工業：工業地帯から10km、炭田：炭田から5km 以内
  b（幹線）と、支線の水力・工業・山岳の重みの倍率 k は、期待値が目標に合うように解く。
  炭田沿いは安い坑口の石炭で蒸気が残りやすいとみて下げる（作者承認の案B）。
電化の年：
  幹線：大都市圏の割合0.5以上は1915〜37年で一様。ほかは1922〜37年、1930〜37年の各年を3倍の重み
  支線：都市の系統（大都市圏＋都市の割合0.5以上）で1905年以後の開業なら確率0.6で開業時から電化、
        それ以外は1905〜37年（1920年以後は2倍の重み）。地方の系統は1915〜37年（1930年以後は3倍）。開業年より前にはしない
補正：1937年の合計が13,500±300kmを外れたら、確率0.4〜0.6の支線の系統をダイスで足すか外して戻す。
出力：railways.geojson の幹線の tracks に electric_from、支線の地物に electric_from。記録は events/electrification_rolls.json
"""
import json
import pathlib
import random
from collections import defaultdict

import numpy as np
import pyproj
import shapely
from scipy.optimize import brentq
from shapely.geometry import shape
from shapely.ops import substring

import rail_routing as R
from build_trunk_lines import N
from rail_demand import POP

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
SEED = 20261214
TARGET, TRUNK_TARGET, TOL = 13500, 4270, 300
METRO = {"江戸": 50, "横浜": 30, "大坂": 45, "京都": 35, "神戸": 30, "名古屋": 35}
CITY_POP, CITY_R = 150, 15
TW = dict(metro=0.97, double=0.85, mount=0.75, hydro=0.6, ind=0.5)
BW = dict(metro=0.9, city=0.7, hydro=0.5, ind=0.5, mount=0.15)
B_BASE = 0.03
COAL_PEN = 0.5
OPEN_ELEC = 0.6
TRUNK_URB = [(1915, 1937, 1)]
TRUNK_OTH = [(1922, 1929, 1), (1930, 1937, 3)]
BR_URB = [(1905, 1919, 1), (1920, 1937, 2)]
BR_OTH = [(1915, 1929, 1), (1930, 1937, 3)]
FEATS = ("metro", "city", "hydro", "ind", "coal")

clip = lambda x: max(0.0, min(1.0, x))
mount = lambda r: clip((r - 2.5) / 2.0)


def zones():
    tr = pyproj.Transformer.from_crs(4326, 6677, always_xy=True)
    P = lambda g: shapely.transform(g, lambda c: np.column_stack(tr.transform(c[:, 0], c[:, 1])))
    buf = lambda pts, r: shapely.union_all([P(shapely.Point(N[k])).buffer(r * 1000) for k in pts])
    z = {"metro": shapely.union_all([P(shapely.Point(N[k])).buffer(r * 1000) for k, r in METRO.items()]),
         "city": buf([k for k, v in POP.items() if v >= CITY_POP and k not in METRO], CITY_R)}
    iz = json.loads((GEO / "geometry" / "industry_zones.geojson").read_text())["features"]
    for key, kind, r in (("hydro", "hydro", 15), ("ind", "industrial", 10), ("coal", "coalfield", 5)):
        z[key] = shapely.union_all([P(shape(f["geometry"])).buffer(r * 1000) for f in iz if f["properties"]["kind"] == kind])
    for g in z.values():
        shapely.prepare(g)
    return P, z


def features(line, P, z, grid):
    pl = P(line)
    L = pl.length or 1
    pts = [line.interpolate(t, normalized=True) for t in np.linspace(0, 1, 30)]
    vals = [v for v in (grid.base[grid.rc(q.x, q.y)] for q in pts) if np.isfinite(v)]
    out = {"rough": float(np.mean(vals)) if vals else 1.0}
    for k in FEATS:
        out[k] = pl.intersection(z[k]).length / L
    return out


def p_trunk(x, b):
    q = (1 - TW["metro"] * x["metro"]) * (1 - TW["double"] * (x["double"] is not None)) \
        * (1 - TW["mount"] * mount(x["rough"]) * clip(x["ratio"] / 0.5)) \
        * (1 - TW["hydro"] * x["hydro"]) * (1 - TW["ind"] * x["ind"]) * (1 - b)
    return (1 - q) * (1 - COAL_PEN * x["coal"] * (1 - x["metro"]))


def p_route(r, k):
    q = 1 - B_BASE
    for c, w in BW.items():
        q *= 1 - (w if c in ("metro", "city") else w * k) * r[c]
    return (1 - q) * (1 - COAL_PEN * r["coal"] * (1 - r["metro"]))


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
    path = GEO / "geometry" / "railways.geojson"
    fc = json.loads(path.read_text())
    dem = {(s["a"], s["b"]): s for s in json.loads((GEO / "events" / "rail_demand_network.json").read_text())["trunk"]}
    grid = R.Grid()
    P, z = zones()

    trunk, routes = [], defaultdict(lambda: {"km": 0.0, "sections": [], "opened": 9999, **{c: 0.0 for c in (*FEATS, "mount")}})
    for f in fc["features"]:
        p = f["properties"]
        if p["id"].startswith("rail_tw"):  # 台湾は電化しない
            continue
        if p["class"] == "trunk":
            line = shape(f["geometry"])
            for t in p["tracks"]:
                x = features(substring(line, t["start"], t["end"], normalized=True), P, z, grid)
                trunk.append({"id": p["id"], "a": t["a"], "b": t["b"], "km": t["km"], "opened": int(p["from"]),
                              "ratio": dem[(t["a"], t["b"])]["ratio_to_threshold"],
                              "double": int(t["double_from"]) if t["double_from"] else None, **x})
        elif p["class"] == "branch":
            x = features(shape(f["geometry"]), P, z, grid)
            r = routes[p["route_id"]]
            r["km"] += p["km"]
            r["sections"].append(p["id"])
            r["opened"] = min(r["opened"], int(p["from"]))
            r["name"], r["region"] = p["route"], p["region"]
            for c in FEATS:
                r[c] += x[c] * p["km"]
            r["mount"] += mount(x["rough"]) * p["km"]
    for r in routes.values():
        for c in (*FEATS, "mount"):
            r[c] /= r["km"]

    bt = brentq(lambda b: sum(x["km"] * p_trunk(x, b) for x in trunk) - TRUNK_TARGET, 0, 0.99)
    kb = brentq(lambda k: sum(r["km"] * p_route(r, k) for r in routes.values()) - (TARGET - TRUNK_TARGET), 0, 3)

    rng = random.Random(SEED)
    for x in trunk:
        x["p"] = p_trunk(x, bt)
        x["roll"] = rng.random()
        x["year"] = wyear(rng, x["opened"], TRUNK_URB if x["metro"] >= 0.5 else TRUNK_OTH) if x["roll"] < x["p"] else None
    rids = sorted(routes)
    for rid in rids:
        r = routes[rid]
        r["p"] = p_route(r, kb)
        r["roll"] = rng.random()
        r["urban"] = r["metro"] + r["city"] >= 0.5
        r["year"] = None
        if r["roll"] < r["p"]:
            if r["urban"] and r["opened"] >= 1905 and rng.random() < OPEN_ELEC:
                r["year"], r["at_opening"] = r["opened"], True
            else:
                r["year"] = wyear(rng, max(r["opened"], 1905 if r["urban"] else 1915), BR_URB if r["urban"] else BR_OTH)

    total = lambda: sum(x["km"] for x in trunk if x["year"]) + sum(r["km"] for r in routes.values() if r["year"])
    before = total()
    adjust = []
    band = [rid for rid in rids if 0.4 <= routes[rid]["p"] < 0.6]
    while abs(total() - TARGET) > TOL:
        add = total() < TARGET
        pool = [rid for rid in band if (routes[rid]["year"] is None) == add]
        rid = rng.choice(pool)
        r = routes[rid]
        if add:
            r["year"] = wyear(rng, max(r["opened"], 1905 if r["urban"] else 1915), BR_URB if r["urban"] else BR_OTH)
        else:
            r["year"] = None
        adjust.append({"route": rid, "name": r["name"], "km": round(r["km"], 1), "action": "add" if add else "remove", "year": r["year"]})

    # 書き込み
    tk = {(x["id"], x["a"], x["b"]): x["year"] for x in trunk}
    sec = {s: r["year"] for r in routes.values() for s in r["sections"]}
    for f in fc["features"]:
        p = f["properties"]
        if p["id"].startswith("rail_tw"):  # 台湾は電化しない
            continue
        if p["class"] == "trunk":
            for t in p["tracks"]:
                y = tk[(p["id"], t["a"], t["b"])]
                t["electric_from"] = str(y) if y else None
        elif p["class"] == "branch":
            y = sec[p["id"]]
            # 系統の電化年より後に開業した区間は、開業時から電化
            p["electric_from"] = str(max(y, int(p["from"]))) if y else None
    path.write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")) + "\n")

    years = (1910, 1920, 1925, 1930, 1937)
    br_by = {y: 0.0 for y in years}
    for f in fc["features"]:
        e = f["properties"].get("electric_from")
        if f["properties"]["class"] == "branch" and e and not f["properties"]["id"].startswith("rail_tw"):
            for y in years:
                if int(e) <= y:
                    br_by[y] += f["properties"]["km"]
    by = {y: {"trunk": round(sum(x["km"] for x in trunk if x["year"] and x["year"] <= y)), "branch": round(br_by[y])} for y in years}
    reg = defaultdict(float)
    for r in routes.values():
        if r["year"]:
            reg[r["region"]] += r["km"]
    rnd = lambda d: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()}
    out = {"seed": SEED, "params": {"TARGET": TARGET, "TRUNK_TARGET": TRUNK_TARGET, "TOL": TOL, "METRO": METRO, "TW": TW, "BW": BW,
                                    "B_BASE": B_BASE, "COAL_PEN": COAL_PEN, "OPEN_ELEC": OPEN_ELEC, "trunk_base": round(bt, 3), "branch_k": round(kb, 3)},
           "total_before_adjust": round(before), "adjust": adjust, "km_by_year": by, "branch_by_region": {k: round(v) for k, v in reg.items()},
           "trunk": [rnd(x) for x in trunk],
           "routes": [rnd({"route": rid, **{k: v for k, v in routes[rid].items() if k != "sections"}}) for rid in rids]}
    (GEO / "events" / "electrification_rolls.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print("trunk base", round(bt, 3), "branch k", round(kb, 3), "before adjust", round(before), "adjust", len(adjust))
    for x in trunk:
        print(f"{x['a']}–{x['b']:<7}{x['km']:5.0f}km p={x['p']:.2f} roll={x['roll']:.2f} → {x['year'] or '非電化'}")
    print(by)
    print({k: round(v) for k, v in reg.items()})


if __name__ == "__main__":
    main()
