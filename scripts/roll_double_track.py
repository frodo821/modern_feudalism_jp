#!/usr/bin/env python3
"""鉄道の複線化の年をダイスで決める（幹線は経由地の間の区間ごと、支線・地域線は区間ごと）。

入力：geography/events/rail_demand_network.json（scripts/rail_demand_network.py が出す区間ごとの需要の指数）
  ratio_to_threshold = 本世界線の1937年の列車本数 ÷ 史実で複線・単線を分ける本数

区間ごとに
  1. 需要の不確実性：r' = ratio × exp(N(0, SIGMA))
  2. 輸送量は史実の旅客人キロの伸び（GROWTH、1937年=1）に沿って増えるとし、r'×伸び ≥ 1 となる最初の年を「複線が要る年」とする
  3. 工事の遅れ 0〜LAG_MAX 年（一様）。要る年が第一次大戦期（1914〜1920年）なら WAR_LAG 年を足す
  4. 幹線は15年計画（1895年〜、賠償金）より前には複線化しない。1880年より前に開業した京阪神は開業時から複線にできる。
     支線・地域線は開業の年から複線にできる
  5. 1937年以内なら、その年から複線

出力：
  geography/events/double_track_rolls.json（ダイスの記録）
  geography/geometry/railways.geojson の幹線の各地物の tracks に double_from、支線の地物に double_from を書き込む
"""
import json
import pathlib
import random

import shapely
from shapely.geometry import shape
from shapely.ops import substring

import rail_routing as R
from build_trunk_lines import N, SEGMENTS

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
SEED = 20261215  # 需要の推計を全網のモデルに替えて引き直した（最初の幹線だけの判定は種 20261213）
SIGMA = 0.3
LAG_MAX = 6
WAR_LAG = 3
PLAN_START = 1895
END = 1937
GROWTH = {1880: 0.02, 1890: 0.04, 1895: 0.05, 1900: 0.11, 1905: 0.15, 1910: 0.22, 1915: 0.28,
          1920: 0.47, 1925: 0.6, 1930: 0.68, 1937: 1.0}


def growth(y):
    ys = sorted(GROWTH)
    if y <= ys[0]:
        return GROWTH[ys[0]]
    for a, b in zip(ys[:-1], ys[1:]):
        if a <= y <= b:
            return GROWTH[a] * (GROWTH[b] / GROWTH[a]) ** ((y - a) / (b - a))
    return 1.0


def roll(s, rng, trunk=True):
    z = rng.gauss(0, SIGMA)
    r = s["ratio_to_threshold"] * pow(2.718281828459045, z)
    need = next((y for y in range(max(s["opened"], 1872), END + 1) if r * growth(y) >= 1), None)
    rec = {"z": round(z, 3), "ratio_rolled": round(r, 3), "need_year": need}
    if need is None:
        rec.update(lag=None, year=None)
        return rec
    lag = rng.randint(0, LAG_MAX)
    war = WAR_LAG if 1914 <= need <= 1920 else 0
    floor = (PLAN_START if s["opened"] >= 1880 else s["opened"]) if trunk else s["opened"]
    y = max(need + lag + war, floor)
    rec.update(lag=lag, war_lag=war, year=y if y <= END else None)
    return rec


def main():
    dem = json.loads((GEO / "events" / "rail_demand_network.json").read_text())
    rng = random.Random(SEED)
    rolls = []
    for s in dem["trunk"]:
        rec = roll(s, rng)
        rolls.append({"seg": s["seg"], "a": s["a"], "b": s["b"], "km": s["km"], "opened": s["opened"],
                      "ratio_to_threshold": s["ratio_to_threshold"], "hist_double_1937": s["hist_double_1937"], **rec})

    path = GEO / "geometry" / "railways.geojson"
    fc = json.loads(path.read_text())
    feats = {f["properties"]["id"]: f for f in fc["features"]}
    brolls = []
    for s in dem["branch"]:
        p = feats[s["id"]]["properties"]
        rec = roll({**s, "opened": int(p["from"])}, rng, trunk=False)
        brolls.append({"id": s["id"], "km": s["km"], "opened": int(p["from"]), "ratio_to_threshold": s["ratio_to_threshold"], **rec})
        p["double_from"] = str(rec["year"]) if rec["year"] else None
    by_seg = {}
    for r in rolls:
        by_seg.setdefault(r["seg"], []).append(r)
    for sid, _, via, _, _ in SEGMENTS:
        f = feats[f"rail_{sid}"]
        line = shape(f["geometry"])
        ds = [line.project(shapely.Point(N[v])) for v in via]
        ds[0], ds[-1] = 0, line.length
        tracks = []
        for k, (r, (a, b)) in enumerate(zip(by_seg[sid], zip(via[:-1], via[1:]))):
            assert (r["a"], r["b"]) == (a, b), (sid, r["a"], r["b"], a, b)
            old = next((t for t in f["properties"].get("tracks", []) if (t["a"], t["b"]) == (a, b)), {})
            tracks.append({**old, "a": a, "b": b, "km": round(r["km"], 1), "start": round(ds[k] / line.length, 4),
                           "end": round(ds[k + 1] / line.length, 4),
                           "double_from": str(r["year"]) if r["year"] else None})
        f["properties"]["tracks"] = tracks
        if "wiki:editorial/dice-rolls-railways.md" not in f["properties"]["sources"]:
            f["properties"]["sources"].append("wiki:editorial/dice-rolls-railways.md")
    path.write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")) + "\n")

    km = {y: round(sum(r["km"] for r in rolls if r["year"] and r["year"] <= y)) for y in (1900, 1910, 1920, 1930, 1937)}
    bkm = {y: round(sum(r["km"] for r in brolls if r["year"] and r["year"] <= y)) for y in (1900, 1910, 1920, 1930, 1937)}
    out = {"seed": SEED, "params": {"SIGMA": SIGMA, "LAG_MAX": LAG_MAX, "WAR_LAG": WAR_LAG, "PLAN_START": PLAN_START,
                                    "GROWTH": GROWTH, "threshold_trains": dem["threshold_trains"]},
           "double_km_by_year": km, "branch_double_km_by_year": bkm,
           "hist_double_km_1937": round(sum(r["km"] * r["hist_double_1937"] for r in rolls)),
           "rolls": rolls, "branch_rolls": brolls}
    (GEO / "events" / "double_track_rolls.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    for r in rolls:
        print(f"{r['a']}–{r['b']:<8}{r['km']:6.0f}km 比{r['ratio_to_threshold']:6.2f}→{r['ratio_rolled']:6.2f} 要{r['need_year']} 遅{r['lag']}+{r.get('war_lag')} → {r['year']}  史実{r['hist_double_1937']:.2f}")
    print(km, "史実同区間", out["hist_double_km_1937"])
    print("支線", bkm)


if __name__ == "__main__":
    main()
