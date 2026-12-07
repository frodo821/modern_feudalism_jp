#!/usr/bin/env python3
"""幹線の区間（経由地の間）ごとの輸送需要を推計し、史実の複線化と照らす（複線化のダイスの前段）。

方法（検討案）:
  - 旅客：経由地の都市人口（史実の1935年国勢調査。小さな経由地は推定）による重力モデル
    （2都市間の流動 ∝ 人口の積 ÷ 幹線上の距離）を、幹線網の最短経路に流して区間ごとに足す。
    連絡船（関門・青函）は距離を重くみる。江戸・上野・新宿は市内の短い連絡でつなぐ
  - 貨物：一般貨物は旅客と同じ形で流し、石炭は産地から港・消費地への流れ（推定）を別に足す
  - 規模の合わせ方：幹線の人キロ・トンキロが全国の値の一定割合（TRUNK_SHARE）になるよう係数を決める。
    史実：旅客は国鉄262億＋私鉄46億人キロ、貨物は国鉄163億トンキロ（1936年度、山崎志郎 RP-31）。
    本世界線：旅客1,000億人キロ、貨物540億トンキロ（wiki economy/services-1937.md）
  - 指標：1日の列車本数（上下計）＝ 旅客 ÷ PAX_PER_TRAIN ＋ 貨物トン ÷ TON_PER_TRAIN
  - 史実の1937年末の複線の割合（各線の Wikipedia の年表による。調査の要約は wiki の判定一覧）と比べ、
    複線になる本数の目安（しきい値）を求める
本世界線の人口の差：京は約150万人（wiki）、北海道の都市は北海道の人口比（約450万÷約307万）で増やす。

使い方: python scripts/rail_demand.py   → geography/events/rail_demand.json
"""
import json
import math
import pathlib
import sys

import networkx as nx
import numpy as np
import shapely
from shapely.geometry import shape
from shapely.ops import substring

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import rail_routing as R  # noqa: E402
from build_trunk_lines import N, SEGMENTS  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
# 1935年国勢調査（千人）。* は推定（経由地の小さな町）
POP = {"京都": 1080.6, "大坂": 2989.9, "神戸": 912.2, "大津": 71.1, "米原": 10, "大垣": 49.3, "名古屋": 1082.8, "浜松": 133.3,
       "静岡": 200.7, "沼津": 49.8, "御殿場": 15, "小田原": 27.7, "横浜": 704.3, "江戸": 5876, "上野": 0, "新宿": 0, "姫路": 91.4,
       "岡山": 166.1, "福山": 58.2, "広島": 310.1 + 231.3, "徳山": 32.1, "下関": 132.7, "宇都宮": 87.1, "白河": 25, "郡山": 54.7,
       "福島": 48.5, "仙台": 219.5, "一関": 25, "盛岡": 69.1, "八戸": 62.2, "青森": 93.4, "敦賀": 26.8, "福井": 75.3, "金沢": 163.7,
       "富山": 83.3, "直江津": 25, "高崎": 64.3 + 87.2, "軽井沢": 8, "長野": 77.3, "長岡": 62.2, "新潟": 135.0, "米沢": 50.4,
       "山形": 69.9, "新庄": 20, "秋田": 60.6, "弘前": 46.0, "八王子": 60, "甲府": 82.7, "塩尻": 15 + 73.4, "木曽福島": 10,
       "中津川": 20, "福知山": 30, "鳥取": 45.3, "米子": 36.6, "松江": 52.0, "益田": 20, "長門": 20, "門司": 121.6,
       "小倉": 110.4 + 208.6 + 73.3, "博多": 291.2, "鳥栖": 25 + 91.9, "熊本": 187.4, "八代": 35.6, "鹿児島": 181.7, "佐賀": 50.2,
       "長崎": 211.7 + 173.3, "大分": 61.7, "宮崎": 64.7, "高松": 86.8, "多度津": 15, "松山": 81.9, "高知": 103.4, "徳島": 97.0,
       "函館": 207.5, "長万部": 10, "小樽": 153.6, "札幌": 196.5, "岩見沢": 32.0, "苫小牧": 21.9, "室蘭": 65.1, "旭川": 91.0,
       "名寄": 20, "稚内": 20.2, "富良野": 20, "新得": 10, "帯広": 35.7, "釧路": 56.2, "北見": 31.1, "網走": 31.7}
EST = {"米原", "御殿場", "白河", "一関", "直江津", "軽井沢", "新庄", "八王子", "塩尻", "木曽福島", "中津川", "福知山", "益田", "長門",
       "鳥栖", "多度津", "長万部", "名寄", "富良野", "新得"}
# 合算：広島＋呉、高崎＋前橋、塩尻＋松本、小倉＋八幡＋若松、鳥栖＋久留米、長崎＋佐世保（近くの都市を経由地に寄せる）
HK_NODES = {"函館", "長万部", "小樽", "札幌", "岩見沢", "苫小牧", "室蘭", "旭川", "名寄", "稚内", "富良野", "新得", "帯広", "釧路", "北見", "網走"}
HK_F = 4500 / 3068  # 本世界線の北海道の人口 ÷ 史実（1935年 約307万）
WORLD = {"京都": 1500}
# 石炭（年・万t）：(産地側の経由地, 行き先の経由地, 史実, 本世界線)。推定
COAL = [("岩見沢", "室蘭", 350, 700), ("岩見沢", "小樽", 250, 450), ("岩見沢", "函館", 30, 150),
        ("小倉", "下関", 150, 300), ("下関", "神戸", 60, 150), ("下関", "広島", 40, 80), ("鳥栖", "小倉", 50, 80)]
FERRY = [("下関", "門司", 30), ("青森", "函館", 300), ("岡山", "高松", 80)]  # 宇高は岡山–宇野の線と連絡船をまとめた推定
CITY_LINK = [("江戸", "上野", 4), ("江戸", "新宿", 6)]
# 幹線が全国の人キロ・トンキロに占める割合。史実は幹線（約6,600km、国鉄・私鉄の約27%）が約55%を運ぶとみる。
# 本世界線は路線網が43,000kmと長く（幹線は約15%）、平均乗車25kmの近距離輸送が多いので、幹線の密度の倍率を
# 史実と同じ（約2倍）とみて約30%とする（検討案）
TRUNK_SHARE = {"hist": 0.55, "world": 0.30}
ROUGH_EXP = 0.4  # 山地の区間の所要時間：距離 × 険しさ^ROUGH_EXP を経路選択の重みに使う
GAMMA = 1.0
PAX_PER_TRAIN, TON_PER_TRAIN = 250, 400
SCALE = {"hist": {"pkm": 308e8, "tkm": 163e8}, "world": {"pkm": 1000e8, "tkm": 540e8}}
# 史実の1937年末の複線の割合（区間 = 経由地の組）
HIST = {("京都", "大坂"): 1, ("大坂", "神戸"): 1, ("江戸", "横浜"): 1, ("横浜", "小田原"): 1, ("小田原", "御殿場"): 1, ("御殿場", "沼津"): 1,
        ("沼津", "静岡"): 1, ("静岡", "浜松"): 1, ("浜松", "名古屋"): 1, ("名古屋", "大垣"): 1, ("大垣", "米原"): 1, ("米原", "大津"): 1,
        ("大津", "京都"): 1, ("神戸", "姫路"): 1, ("姫路", "岡山"): 1, ("岡山", "福山"): 1, ("福山", "広島"): 1, ("広島", "徳山"): 0.6,
        ("徳山", "下関"): 0.95, ("上野", "宇都宮"): 1, ("福島", "仙台"): 0.25, ("仙台", "一関"): 0.05, ("八戸", "青森"): 0.03,
        ("上野", "高崎"): 1, ("軽井沢", "長野"): 0.1, ("長岡", "新潟"): 0.05, ("新宿", "八王子"): 0.85, ("門司", "小倉"): 1,
        ("小倉", "博多"): 1, ("博多", "鳥栖"): 1, ("鳥栖", "熊本"): 0.1, ("小樽", "札幌"): 1, ("札幌", "岩見沢"): 1,
        ("岩見沢", "苫小牧"): 0.4, ("苫小牧", "室蘭"): 0.25, ("岩見沢", "旭川"): 0.28}


def sections():
    grid = R.Grid()
    feats = {f["properties"]["id"]: f for f in json.loads((GEO / "geometry" / "railways.geojson").read_text())["features"]}
    out = []
    for sid, name, via, _, _ in SEGMENTS:
        line = shape(feats[f"rail_{sid}"]["geometry"])
        ds = [line.project(shapely.Point(N[v])) for v in via]
        ds[0], ds[-1] = 0, line.length
        for k, (a, b) in enumerate(zip(via[:-1], via[1:])):
            sub = substring(line, min(ds[k], ds[k + 1]), max(ds[k], ds[k + 1]))
            pts = [sub.interpolate(t, normalized=True) for t in np.linspace(0, 1, 40)]
            rough = float(np.mean([grid.base[grid.rc(q.x, q.y)] for q in pts if np.isfinite(grid.base[grid.rc(q.x, q.y)])]))
            out.append({"seg": sid, "line_name": name, "a": a, "b": b, "km": R.length_km(sub), "geom": sub, "rough": rough, "opened": int(feats[f"rail_{sid}"]["properties"]["from"])})
    return out


def load(secs, world):
    G = nx.Graph()
    for i, s in enumerate(secs):
        G.add_edge(s["a"], s["b"], km=s["km"], imp=s["km"] * s["rough"] ** ROUGH_EXP, sec=i)
    for a, b, imp in FERRY:
        G.add_edge(a, b, km=0, imp=imp, sec=None)
    for a, b, km in CITY_LINK:
        G.add_edge(a, b, km=km, imp=km, sec=None)
    pop = {v: POP[v] * (HK_F if world and v in HK_NODES else 1) for v in G.nodes}
    if world:
        pop.update(WORLD)
    paths = dict(nx.all_pairs_dijkstra_path(G, weight="imp"))
    dist = dict(nx.all_pairs_dijkstra_path_length(G, weight="imp"))
    raw = np.zeros(len(secs))
    nodes = list(G.nodes)
    for x in range(len(nodes)):
        for y in range(x + 1, len(nodes)):
            i, j = nodes[x], nodes[y]
            f = pop[i] * pop[j] / max(dist[i][j], 20) ** GAMMA
            if not f:
                continue
            p = paths[i][j]
            for u, v in zip(p[:-1], p[1:]):
                s = G[u][v]["sec"]
                if s is not None:
                    raw[s] += f
    kms = np.array([s["km"] for s in secs])
    sc = SCALE["world" if world else "hist"]
    share = TRUNK_SHARE["world" if world else "hist"]
    pax = raw * (sc["pkm"] * share / 365) / (raw * kms).sum()  # 1日の旅客（人）
    coal = np.zeros(len(secs))
    for a, b, h, w in COAL:
        p = paths[a][b]
        t = (w if world else h) * 1e4 / 365
        for u, v in zip(p[:-1], p[1:]):
            s = G[u][v]["sec"]
            if s is not None:
                coal[s] += t
    gen_tkm = sc["tkm"] * share / 365 - (coal * kms).sum()
    gen = raw * gen_tkm / (raw * kms).sum()
    trains = pax / PAX_PER_TRAIN + (gen + coal) / TON_PER_TRAIN
    return pax, gen + coal, coal, trains


def main():
    secs = sections()
    hp, ht, hc, htr = load(secs, False)
    wp, wt, wc, wtr = load(secs, True)
    hist = np.array([HIST.get((s["a"], s["b"]), HIST.get((s["b"], s["a"]), 0)) for s in secs])
    # しきい値：史実で複線（割合0.5以上）の区間と単線の区間を、列車本数で最もよく分ける値
    best = None
    for t in sorted(set(np.round(htr, 1))):
        err = int(((htr >= t) != (hist >= 0.5)).sum())
        if best is None or err < best[1]:
            best = (t, err)
    thr = best[0]
    rows = []
    for i, s in enumerate(secs):
        rows.append({"seg": s["seg"], "line": s["line_name"], "a": s["a"], "b": s["b"], "km": round(s["km"], 1), "opened": s["opened"],
                     "hist_double_1937": hist[i], "hist_trains": round(float(htr[i]), 1), "world_trains": round(float(wtr[i]), 1),
                     "world_pax": round(float(wp[i])), "world_tons": round(float(wt[i])), "world_coal_tons": round(float(wc[i])),
                     "ratio_to_threshold": round(float(wtr[i] / thr), 2), "rough": round(s["rough"], 2)})
    out = {"threshold_trains": thr, "misclassified_hist": best[1], "sections": rows,
           "params": {"TRUNK_SHARE": TRUNK_SHARE, "ROUGH_EXP": ROUGH_EXP, "GAMMA": GAMMA, "PAX_PER_TRAIN": PAX_PER_TRAIN, "TON_PER_TRAIN": TON_PER_TRAIN,
                      "HK_F": round(HK_F, 3), "COAL": COAL, "estimated_pop": sorted(EST)}}
    (GEO / "events" / "rail_demand.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print("しきい値（列車/日）", thr, "史実の誤分類", best[1], "/", len(secs))
    for r in sorted(rows, key=lambda r: -r["world_trains"]):
        print(f'{r["a"]}–{r["b"]:<6} {r["km"]:6.0f}km 険{r["rough"]:5.1f} 史実複線{r["hist_double_1937"]:.2f} 史実{r["hist_trains"]:6.1f} 本世界線{r["world_trains"]:6.1f} 比{r["ratio_to_threshold"]:5.2f}')


if __name__ == "__main__":
    main()
