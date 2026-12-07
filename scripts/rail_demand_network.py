#!/usr/bin/env python3
"""鉄道の区間ごとの需要（1日の列車本数、上下計）を、幹線と支線を合わせた全網の重力モデルで推計する。

史実の条件と本世界線の条件で同じモデルを回し、史実で複線（1937年末に区間の半分以上）だった幹線の区間と
単線の区間を最もよく分ける本数を「しきい値」とする。本世界線の値をしきい値で割ったものが複線化のダイスの入力になる。
同じ網（本世界線の1937年の幹線＋支線）を両方の条件で使う（史実の路線網は使わない）。

人口（本土・北海道。台湾を除く）
  - 本世界線：計7,250万（北海道450万）。史実：1935年の内地6,925万（北海道307万）
  - 都市：幹線の経由地の都市は rail_demand.POP（1935年国勢調査）。本世界線は京都150万、北海道は×1.47。
    ほかの市は、市域の面積から人口を推定（幹線の都市の 面積–人口 の対数の回帰）。
    都市の人口は、市域（2km の余白）にある網の拠点に重みで分ける。拠点がなければ最も近い拠点。
  - 本土の都市以外：近世村の点（kyudaka_v2、約6.6万）を最も近い拠点に数え、村の数に比例して分ける。
  - 北海道の都市以外：拠点の重みに比例して分ける。
旅客：拠点の組ごとに 人口×人口÷距離^γ（距離は険しさで割り増した経路の長さ、5km未満は5km）。γ は平均乗車距離25km
  （wiki: economy/services-1937.md）になるように解く。同じ市の中の移動（路面電車・都市交通にあたる）は数えない。
貨物：一般貨物は γ_f を平均180kmに合わせた同じ形の流れ。石炭は炭田の拠点から積出港・需要地への流れ（推定、下の COAL）。
全国の値：本世界線は旅客1,000億人キロ・貨物540億トンキロ（wiki）。史実は国鉄の1936年度（旅客308億・貨物163億、
  山崎志郎の資料）に私鉄の推定（旅客100億・貨物10億）を足す。網全体に載せ、幹線と支線の割合はモデルから出る。
本数：区間の1日の通過人数÷250人＋通過トン数÷400t。幹線の区間は、支線の駅で分かれた区間の長さの加重平均。
出力：geography/events/rail_demand_network.json
"""
import json
import math
import pathlib
import pickle
import sys

import numpy as np
import pandas as pd
import pyproj
import shapely
from scipy.optimize import brentq
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from shapely.geometry import shape

from build_trunk_lines import N
from rail_demand import POP, WORLD, HK_F, HK_NODES, HIST, ROUGH_EXP, PAX_PER_TRAIN, TON_PER_TRAIN

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
SCEN = {"world": {"pkm": 1000e8, "tkm": 540e8, "pop": 72.5e6, "pop_hk": 4.5e6},
        "hist": {"pkm": 308e8 + 100e8, "tkm": 163e8 + 10e8, "pop": 69.25e6, "pop_hk": 3.07e6}}
MEAN_TRIP, MEAN_HAUL = 25.0, 180.0
INTERCITY_GAMMA = 1.0
BRANCH_SLOW = 1.5  # 支線・地域線は速度が低く、経路選択で長さを1.5倍とみる（幹線と並行する支線に通過の流れが逃げないように）
ALPHAS = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5)
# 貨物の拠点の重み：人口の項と、港湾・工業地帯の項（荷役取扱量）。後者の割合 S は史実の複線の区間を最もよく分けるものを選ぶ
FREIGHT_S = (0.0, 0.25, 0.5, 0.75, 0.9, 1.0)
PORT_IND = 0.6  # 港湾・工業地帯の項のうち港湾の割合（推定）
# 港湾の取扱量（万t、wiki: economy/services-1937.md。台湾と「その他」を除く）。北九州・広島呉は複数の拠点に分ける
PORTS = [("大坂", 3300), ("横浜", 2900), ("神戸", 2700), ("門司", 834), ("若松", 833), ("八幡", 833), ("名古屋", 1800), ("江戸", 1500),
         ("室蘭", 1200), ("広島", 450), ("呉", 450), ("小樽", 850), ("長崎", 700), ("函館", 650), ("敦賀", 400), ("酒田", 300)]
# 工業地帯の荷の割合（推定。粗鋼・機械工業の分布による）
IND_ZONES = [("京浜南部工業地帯（多摩川下流・鶴見）", 0.25), ("阪神工業地帯", 0.30), ("中京工業地帯", 0.15), ("北九州工業地帯", 0.15),
             ("広島・呉工業地帯", 0.06), ("室蘭工業地帯", 0.05), ("釜石", 0.04)]  # 都市間の旅客の割合の候補。史実の複線の区間を最もよく分けるものを使う
ATTACH = 0.03  # 幹線から0.03度以内の拠点は幹線の駅とみなす（build_branch_lines.py と同じ）
# 石炭（万t/年、鉄道で運ぶ分）：(炭田, 行き先の幹線の経由地)。生産は wiki: economy/energy-1937.md（九州2,550・北海道1,950・常磐500）
# （炭田, 行き先, 史実, 本世界線）。史実の北海道は約1,000万t
COAL = [("筑豊炭田", "小倉", 1100, 1100), ("三池炭田", "鳥栖", 150, 150), ("宇部炭田", "下関", 80, 80), ("常磐炭田", "上野", 250, 300),
        ("石狩炭田", "岩見沢", 700, 1300), ("釧路炭田", "釧路", 100, 150), ("留萌炭田", "旭川", 40, 60)]
# 幹線上の石炭の流れ（rail_demand.COAL と同じ。経由地の間）
from rail_demand import COAL as TRUNK_COAL  # noqa: E402


def main():
    df, cands = pickle.loads((GEO / "raw" / "cache_branch_candidates.pkl").read_bytes())
    rough_ab = {}
    for c in cands:
        rough_ab[(int(c["a"]), int(c["b"]))] = rough_ab[(int(c["b"]), int(c["a"]))] = c["rough"]
    lines = json.loads((GEO / "events" / "branch_rolls.json").read_text())["lines"]
    dem = json.loads((GEO / "events" / "rail_demand.json").read_text())["sections"]
    fc = json.loads((GEO / "geometry" / "railways.geojson").read_text())["features"]
    feats = {f["properties"]["id"]: f for f in fc}

    # 拠点：幹線の経由地 "t:名" と支線の拠点 "n:番号"
    used = sorted({n for l in lines for n in l["nodes"]})
    names, xy = [], []
    for k, (x, y) in N.items():
        names.append("t:" + k); xy.append((x, y))
    for i in used:
        names.append(f"n:{i}"); xy.append((df.x[i], df.y[i]))
    idx = {n: i for i, n in enumerate(names)}
    xy = np.array(xy)
    V = len(names)
    edges = []  # (u, v, km, imp, kind, ref)

    # 幹線：経由地と、近くの支線の拠点を、線上の位置の順に結ぶ
    rough_sec = {(s["a"], s["b"]): s["rough"] for s in dem}
    used_pts = shapely.points(xy[len(N):, 0], xy[len(N):, 1])
    for s in dem:
        f = feats["rail_" + s["seg"]]
        line = shape(f["geometry"])
        tr = next(t for t in f["properties"]["tracks"] if (t["a"], t["b"]) == (s["a"], s["b"]))
        L = line.length
        lo, hi = tr["start"] * L, tr["end"] * L
        sub = shapely.ops.substring(line, lo, hi)
        near = np.where(shapely.dwithin(used_pts, sub, ATTACH))[0]
        pts = [(lo, idx["t:" + s["a"]]), (hi, idx["t:" + s["b"]])]
        for j in near:
            d = line.project(used_pts[j])
            if lo < d < hi:
                pts.append((d, len(N) + j))
        pts.sort()
        for (d0, u), (d1, v) in zip(pts[:-1], pts[1:]):
            km = s["km"] * (d1 - d0) / (hi - lo)
            edges.append((u, v, km, km * s["rough"] ** ROUGH_EXP, "trunk", (s["a"], s["b"])))
    for a, b, imp in (("下関", "門司", 30), ("青森", "函館", 300), ("岡山", "高松", 80)):
        edges.append((idx["t:" + a], idx["t:" + b], 0.0, imp, "ferry", None))
    for a, b, km in (("江戸", "上野", 4), ("江戸", "新宿", 6)):
        edges.append((idx["t:" + a], idx["t:" + b], km, km, "link", None))
    for l in lines:
        a, b = l["nodes"]
        r = rough_ab.get((a, b), 2.0)
        edges.append((idx[f"n:{a}"], idx[f"n:{b}"], l["km"], BRANCH_SLOW * l["km"] * r ** ROUGH_EXP, "branch", l["id"]))
    # 幹線の経由地と同じ場所の支線の拠点（2km以内）をつなぐ
    tree = cKDTree(xy * [math.cos(math.radians(36)), 1])
    for k in N:
        for j in tree.query_ball_point(xy[idx["t:" + k]] * [math.cos(math.radians(36)), 1], 0.02):
            if j != idx["t:" + k]:
                edges.append((idx["t:" + k], j, 0.5, 0.5, "link", None))

    E = len(edges)
    eu = np.array([e[0] for e in edges]); ev = np.array([e[1] for e in edges])
    ekm = np.array([e[2] for e in edges]); eimp = np.array([e[3] for e in edges])
    G = csr_matrix((np.r_[eimp, eimp] + 1e-6, (np.r_[eu, ev], np.r_[ev, eu])), shape=(V, V))
    print("拠点", V, "辺", E, file=sys.stderr)

    hk = np.array([(n[2:] in HK_NODES) if n.startswith("t:") else df.region[int(n[2:])] == "北海道" for n in names])
    w = np.array([1.0 if n.startswith("t:") else df.w[int(n[2:])] for n in names])
    all_pts = shapely.points(xy[:, 0], xy[:, 1])
    tr_ = pyproj.Transformer.from_crs(4326, 6677, always_xy=True)
    area = lambda g: shapely.transform(g, lambda c: np.column_stack(tr_.transform(c[:, 0], c[:, 1]))).area / 1e6
    cf = [f for f in json.loads((GEO / "geometry" / "cities.geojson").read_text())["features"] if f["properties"].get("to") is None]
    alias = {"大阪": "大坂", "京": "京都", "東京": "江戸"}
    vil = pd.read_csv(GEO / "raw" / "kyudaka_v2" / "01_Village_point_data_v2.csv", encoding="cp932", usecols=["Longitude", "Latitude"]).dropna()
    vp = shapely.points(vil.Longitude.values, vil.Latitude.values)

    def population(world):
        """拠点ごとの人口と、拠点が属する市（なければ -1）。"""
        sc = SCEN["world" if world else "hist"]
        pop = np.zeros(V)
        known = {k: v * (HK_F if world and k in HK_NODES else 1) for k, v in POP.items() if v}
        if world:
            known.update(WORLD)
        cities = []
        for f in cf:
            nm = alias.get(f["properties"]["name"], f["properties"]["name"])
            g = shape(f["geometry"])
            cities.append((nm, g, area(g), known.get(nm)))
        fit = [(math.log(a), math.log(p)) for _, _, a, p in cities if p and a > 0]
        sl, ic = np.polyfit(*zip(*fit), 1)
        in_city = np.zeros(V, bool)
        node_city = np.full(V, -1)
        upop = np.zeros(V)
        urban = 0.0
        city_rows = []
        for nm, g, a, p in cities:
            p = p if p else math.exp(ic + sl * math.log(max(a, 1)))
            p *= 1000
            inside = np.where(shapely.dwithin(all_pts, g, 0.02))[0]
            if not len(inside):
                inside = [int(np.argmin(shapely.distance(all_pts, g.centroid)))]
            pop[inside] += p * w[inside] / w[inside].sum()
            upop[inside] += p * w[inside] / w[inside].sum()
            in_city[inside] = True
            node_city[inside] = len(city_rows)
            urban += p
            city_rows.append((nm, round(p / 1000), p == known.get(nm, 0) * 1000))
        # 幹線の経由地で市域のない都市（合算した近くの都市など）
        for k in N:
            if not in_city[idx["t:" + k]] and known.get(k):
                pop[idx["t:" + k]] += known[k] * 1000
                upop[idx["t:" + k]] += known[k] * 1000
                urban += known[k] * 1000
        hk_urban = pop[hk].sum()
        cu = shapely.union_all([g for _, g, _, _ in cities])
        vv = vil[~shapely.contains(cu, vp)]
        ml = np.where(~hk)[0]
        t2 = cKDTree(xy[ml] * [math.cos(math.radians(36)), 1])
        _, near = t2.query(np.c_[vv.Longitude.values, vv.Latitude.values] * [math.cos(math.radians(36)), 1])
        cnt = np.bincount(ml[near], minlength=V).astype(float)
        rural_ml = sc["pop"] - sc["pop_hk"] - (urban - hk_urban)
        pop += rural_ml * cnt / cnt.sum()
        hkn = np.where(hk)[0]
        pop[hkn] += (sc["pop_hk"] - hk_urban) * w[hkn] / w[hkn].sum()
        print(f"［{'本世界線' if world else '史実'}］人口：都市 {urban/1e6:.1f}百万（北海道 {hk_urban/1e6:.2f}）、本土の村 {rural_ml/1e6:.1f}百万、市の面積–人口の回帰 傾き{sl:.2f}", file=sys.stderr)
        return pop, node_city, upop

    # 全拠点間の経路（険しさで割り増した長さ）
    dist, pred = dijkstra(G, directed=False, return_predecessors=True)
    # 実距離（経路の km）は、木をたどって km を足す
    key = np.r_[eu * V + ev, ev * V + eu]
    order_k = np.argsort(key); skey = key[order_k]
    eid = np.r_[np.arange(E), np.arange(E)][order_k]

    def edge_of(a, b):
        return eid[np.searchsorted(skey, a * V + b)]

    def assign(mass_o, mass_d, gamma, node_city, km_out=False, dmin=5.0):
        """全拠点の組の流れ（o→d、人口×人口÷距離^γ）を辺に載せる。km_out なら平均距離も返す。"""
        flow = np.zeros(E)
        tot = totkm = 0.0
        for o in range(V):
            if not mass_o[o]:
                continue
            d = dist[o]
            f = mass_o[o] * mass_d / np.maximum(d, dmin) ** gamma
            f[o] = 0
            if node_city[o] >= 0:
                f[node_city == node_city[o]] = 0  # 同じ市の中の移動は除く
            f[~np.isfinite(d)] = 0
            tot += f.sum()
            totkm += (f * np.where(np.isfinite(d), d, 0)).sum()
            if km_out:
                continue
            acc = f.copy()
            p = pred[o]
            for v in np.argsort(-np.where(np.isfinite(d), d, -1)):
                u = p[v]
                if u < 0:
                    continue
                acc[u] += acc[v]
            m = (p >= 0)
            vs = np.where(m)[0]
            np.add.at(flow, edge_of(p[vs], vs), acc[vs])
        return (tot, totkm) if km_out else flow

    iz = {f["properties"]["name"]: shape(f["geometry"]) for f in json.loads((GEO / "geometry" / "industry_zones.geojson").read_text())["features"]}
    kind = np.array([e[4] for e in edges])
    br = kind == "branch"
    rail = br | (kind == "trunk")
    sample = np.random.default_rng(0).choice(V, 600, replace=False)
    # 幹線上の石炭は幹線だけを通す（支線の抜け道を使わない）
    tm = np.isin(kind, ("trunk", "ferry")) | ((kind == "link") & (eu < len(N)) & (ev < len(N)))
    G_tr = csr_matrix((np.r_[eimp[tm], eimp[tm]] + 1e-6, (np.r_[eu[tm], ev[tm]], np.r_[ev[tm], eu[tm]])), shape=(V, V))

    def node_named(nm):
        if nm in N:
            return idx["t:" + nm]
        i = df.index[df.name == nm][0]
        return int(np.argmin((xy[:, 0] - df.x[i]) ** 2 + (xy[:, 1] - df.y[i]) ** 2))
    port_m = np.zeros(V)
    for nm, t in PORTS:
        port_m[node_named(nm)] += t
    port_m /= port_m.sum()
    ind_m = np.zeros(V)
    for zname, sh in IND_ZONES:
        ins = np.where(shapely.dwithin(all_pts, iz[zname], 0.03))[0]
        if not len(ins):
            ins = [int(np.argmin(shapely.distance(all_pts, iz[zname])))]
        ind_m[ins] += sh * w[ins] / w[ins].sum()
    ind_m /= ind_m.sum()

    def scenario(world):
        """人口・都市間の流れ・貨物（α によらない部分）を求め、α を与えると旅客を返す関数を作る。"""
        sc = SCEN["world" if world else "hist"]
        pop, node_city, upop = population(world)
        # 都市間の旅客：都市の人口どうし、幹線の推計と同じ γ=1（20km 未満は20km）
        fi = assign(upop, upop, INTERCITY_GAMMA, node_city, dmin=20.0)
        ti, tki = assign(upop, upop, INTERCITY_GAMMA, node_city, km_out=True, dmin=20.0)
        li = tki / ti

        def mean_len(g):
            m = np.zeros(V); m[sample] = pop[sample]
            t, tk = assign(m, pop, g, node_city, km_out=True)
            return tk / t
        coal = np.zeros(E)
        flows = [(z, d, th, tw) for z, d, th, tw in COAL] + [("t:" + a, b, th, tw) for a, b, th, tw in TRUNK_COAL]
        for zname, dest, th, tw in flows:
            t = tw if world else th
            pr = pred
            if zname.startswith("t:"):
                ins = [idx[zname]]
                pr = {idx[zname]: dijkstra(G_tr, directed=False, indices=idx[zname], return_predecessors=True)[1]}
            else:
                ins = np.where(shapely.dwithin(all_pts, iz[zname], 0.03))[0]
                ins = [i for i in ins if names[i].startswith("n:")] or [int(np.argmin(shapely.distance(all_pts, iz[zname])))]
            dd = idx["t:" + dest]
            for o in ins:
                share = t * 1e4 / 365 * w[o] / w[ins].sum()
                v = dd
                while v != o and v >= 0:
                    u = pr[o][v]
                    if u < 0:
                        break
                    coal[edge_of(u, v)] += share
                    v = u
        fcache = {}

        def freight(S):
            """貨物の拠点の重み＝(1−S)×人口の割合＋S×（港湾と工業地帯の荷の割合）。平均180kmになる γ の重力モデル。"""
            if S not in fcache:
                m = (1 - S) * pop / pop.sum() + S * (PORT_IND * port_m + (1 - PORT_IND) * ind_m)

                def ml(g):
                    mm = np.zeros(V); mm[sample] = m[sample]
                    t, tk = assign(mm, m, g, node_city, km_out=True)
                    return tk / t
                gf = brentq(lambda g: ml(g) - MEAN_HAUL, 0.0, 3)
                ff = assign(m, m, gf, node_city)
                fcache[S] = (gf, ff * (sc["tkm"] / 365 - (coal * ekm)[rail].sum()) / (ff * ekm)[rail].sum())
            return fcache[S]
        cache = {}

        def run(alpha, S):
            """α：旅客人キロのうち都市間の流れの割合。残りは全拠点の地域の流れで、平均乗車距離が MEAN_TRIP になる γ。"""
            ll = (1 - alpha) / (1 / MEAN_TRIP - alpha / li)
            if alpha not in cache:
                gp = brentq(lambda g: mean_len(g) - ll, 0.5, 6)
                cache[alpha] = (gp, assign(pop, pop, gp, node_city))
            gp, fl = cache[alpha]
            pax = alpha * fi * (sc["pkm"] / 365) / (fi * ekm)[rail].sum() + (1 - alpha) * fl * (sc["pkm"] / 365) / (fl * ekm)[rail].sum()
            gf, gen = freight(S)
            trains = pax / PAX_PER_TRAIN + (gen + coal) / TON_PER_TRAIN
            info = {"alpha": alpha, "freight_S": S, "intercity_mean_km": round(li, 1), "local_mean_km": round(ll, 1), "gamma_local": round(gp, 3), "gamma_freight": round(gf, 3),
                    "branch_share_pkm": round(float((pax * ekm)[br].sum() / (pax * ekm)[rail].sum()), 3),
                    "branch_share_tkm": round(float(((gen + coal) * ekm)[br].sum() / ((gen + coal) * ekm)[rail].sum()), 3)}
            return pax, gen + coal, coal, trains, info
        return run

    def trunk_sec(arr):
        """幹線の区間（経由地の組）ごとに、支線の駅で分かれた辺の長さの加重平均。"""
        acc = {}
        for i in np.where(kind == "trunk")[0]:
            k = edges[i][5]
            a = acc.setdefault(k, [0.0, 0.0]); a[0] += arr[i] * ekm[i]; a[1] += ekm[i]
        return {k: v[0] / v[1] for k, v in acc.items()}
    hist = np.array([HIST.get((s["a"], s["b"]), HIST.get((s["b"], s["a"]), 0)) for s in dem])

    def fit(htr):
        best = None
        for t in sorted(set(np.round(htr, 1))):
            err = int(((np.round(htr, 1) >= t) != (hist >= 0.5)).sum())
            if best is None or err < best[1]:
                best = (float(t), err)
        return best

    hrun = scenario(False)
    trials = []
    for S in FREIGHT_S:
        for alpha in ALPHAS:
            H = hrun(alpha, S)
            th = trunk_sec(H[3])
            htr = np.array([th[(s["a"], s["b"])] for s in dem])
            thr, err = fit(htr)
            wrong = (np.round(htr, 1) >= thr) != (hist >= 0.5)
            miss = float(np.abs(np.log(htr[wrong] / thr)).sum())  # 外れた区間がしきい値からどれだけ離れているか
            trials.append({"alpha": alpha, "freight_S": S, "threshold": thr, "misclassified": err, "miss_log": round(miss, 3)})
            print(f"S={S} α={alpha}: しきい値 {thr} 誤分類 {err}（外れの大きさ {miss:.2f}）", file=sys.stderr)
    best = min(trials, key=lambda t: (t["misclassified"], t["miss_log"]))
    alpha, S, thr = best["alpha"], best["freight_S"], best["threshold"]
    H = hrun(alpha, S)
    W = scenario(True)(alpha, S)
    print("本世界線", W[4], file=sys.stderr)
    best = (thr, best["misclassified"])

    th_tr, tw_tr, tw_pax, tw_tons, tw_coal = (trunk_sec(x) for x in (H[3], W[3], W[0], W[1], W[2]))
    trunk_rows = []
    for s, hd in zip(dem, hist):
        k = (s["a"], s["b"])
        trunk_rows.append({"seg": s["seg"], "a": s["a"], "b": s["b"], "km": s["km"], "opened": s["opened"], "hist_double_1937": float(hd),
                           "hist_trains": round(th_tr[k], 1), "world_trains": round(tw_tr[k], 1), "world_pax": round(tw_pax[k]),
                           "world_tons": round(tw_tons[k]), "world_coal_tons": round(tw_coal[k]), "ratio_to_threshold": round(tw_tr[k] / thr, 3)})
    branch_rows = []
    for i in np.where(br)[0]:
        e = edges[i]
        branch_rows.append({"id": e[5], "km": round(e[2], 1), "hist_trains": round(float(H[3][i]), 1), "world_trains": round(float(W[3][i]), 1),
                            "world_pax": round(float(W[0][i])), "world_tons": round(float(W[1][i])), "world_coal_tons": round(float(W[2][i])),
                            "ratio_to_threshold": round(float(W[3][i] / thr), 3)})
    out = {"threshold_trains": thr, "misclassified_hist": best[1], "alpha_trials": trials,
           "params": {"SCEN": SCEN, "FREIGHT_S": FREIGHT_S, "PORT_IND": PORT_IND, "PORTS": PORTS, "IND_ZONES": IND_ZONES, "MEAN_TRIP": MEAN_TRIP, "MEAN_HAUL": MEAN_HAUL, "COAL": COAL, "TRUNK_COAL": TRUNK_COAL, "ROUGH_EXP": ROUGH_EXP,
                      "PAX_PER_TRAIN": PAX_PER_TRAIN, "TON_PER_TRAIN": TON_PER_TRAIN, "INTERCITY_GAMMA": INTERCITY_GAMMA, "BRANCH_SLOW": BRANCH_SLOW, "hist": H[4], "world": W[4]},
           "trunk": trunk_rows, "branch": branch_rows}
    (GEO / "events" / "rail_demand_network.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print("しきい値（列車/日）", thr, "史実の誤分類", best[1], "/", len(dem))
    for r in trunk_rows:
        print(f'{r["a"]}–{r["b"]:<6}{r["km"]:6.0f}km 史実複線{r["hist_double_1937"]:.2f} 史実{r["hist_trains"]:7.1f} 本世界線{r["world_trains"]:7.1f} 比{r["ratio_to_threshold"]:6.2f}')
    r = np.array([x["ratio_to_threshold"] for x in branch_rows]); km = np.array([x["km"] for x in branch_rows])
    for t in (2, 1, 0.5):
        print(f"支線 比≥{t}: {int((r >= t).sum())}区間 {km[r >= t].sum():.0f}km")


if __name__ == "__main__":
    main()
