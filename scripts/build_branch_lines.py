#!/usr/bin/env python3
"""鉄道の支線・地域線を、拠点どうしを結ぶ候補からダイスで選ぶ（作者承認の方針、2026年12月）。

  - 拠点：都市（cities.geojson と京）、1920年の町（北海道は村も）、郡に町がない場合は郡の代表点、
    本土の村（ほかの拠点から VILLAGE_KM 以内のものは除く）、
    炭田・工業地帯（industry_zones.geojson）、施設（facilities.geojson）。2km 以内で重なる拠点は重みの大きい方に寄せる
  - 候補：各拠点から近い拠点（K 個、本土 MAX_KM・北海道 MAX_KM_HK 以内）への線。経路は幹線と同じ最小コスト経路
    （標高と現代の主要路線を参照、rail_routing.py）。経路の費用 ÷ 距離を地形の険しさとする
  - 時期ごとに、すでに鉄道のある拠点から伸びる候補を、重み（両端の拠点の重み × 短さ ÷ 険しさ）でダイスで選ぶ。
    地域ごとの営業距離（幹線を含む）が時期の目標に届くまで繰り返す。目標は wiki の年ごとの本土・北海道の合計を、
    1937年の地域別の値までの残りに比例して地域へ割り振る。既設の線と半分以上重なる候補は捨てる
  - 開業年：時期の中で、つながる側の拠点に鉄道が来た年以後をダイス
  - 経営：沿線の郡のその年の領主権から、ひとつの領国の中なら｛領国政府・民間｝、帝国直轄地の中なら｛帝国・民間｝、
    領国をまたぐなら 1889年より前は｛民間（帝国の免許）｝、以後は｛帝国・民間｝。どれにするかは、経営主体別の
    年の目標（wiki、台湾等を除く）までの不足分に比例したダイス（民間はどの線にも選べるため不足分を PRIVATE_F 倍）。帝国鉄道の不足が大きいときは、帝国が経営しうる候補の
    重みを上げる（不足の比 × IMP_F、0.3〜IMP_CAP 倍）。既設の線の行き止まりからまっすぐ続く区間は、その線の経営の種類が目標に届いていなければ、確率 INHERIT で引き継ぐ。
    北海道の支線は領主系の民間・共同出資会社
出力: geography/geometry/railways.geojson に rail_br_<n> を追加（幹線は build_trunk_lines.py の出力を保つ）、
      geography/events/branch_rolls.json

使い方: python scripts/build_branch_lines.py   （先に build_trunk_lines.py）
"""
import json
import math
import pathlib
import pickle
import random
import sys
import zipfile
from collections import Counter, defaultdict

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from scipy.spatial import cKDTree
from skimage.graph import MCP_Geometric

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import rail_routing as R  # noqa: E402
from build_trunk_lines import lordship_at  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
RAW = GEO / "raw" / "mlit_n03_1920"
CACHE = GEO / "raw" / "cache_branch_candidates.pkl"
SEED = 20261212
K = 6
MAX_KM, MAX_KM_HK = 30, 45
OVERLAP = 0.5
VILLAGE_KM = 5.0
ROUGH_EXP = 2.0
DETOUR_MAX = 1.5
ROUGH_MAX = 8.0
TURN_MAX = 60
MOMENTUM = 4.0
SPUR = 0.5
INHERIT = 0.85
IMP_F, IMP_CAP = 6.0, 30.0
PRIVATE_F = 0.5  # 民間はどの種類の線にも選べるので、不足分の重みを下げる

REGION = {}
for r, prefs in {
    "東北": "青森県 岩手県 宮城県 秋田県 山形県 福島県",
    "関東": "茨城県 栃木県 群馬県 埼玉県 千葉県 東京府 神奈川県",
    "中部・北陸": "新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県",
    "近畿": "三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県",
    "中国・四国": "鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県",
    "九州": "福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県",
    "北海道": "北海道",
}.items():
    for p in prefs.split():
        REGION[p] = r
R1937 = {"北海道": 7500, "東北": 6500, "関東": 6500, "中部・北陸": 7000, "近畿": 6000, "中国・四国": 4500, "九州": 5000}
# 本土・北海道の営業距離（wiki economy/railway-history.md。1889・1900年は推定の中央）
PERIODS = [(1872, 1889), (1890, 1900), (1901, 1905), (1906, 1914), (1915, 1920), (1921, 1930), (1931, 1937)]
TOTAL = {1889: 3750, 1900: 9500, 1905: 12500, 1914: 20500, 1920: 24500, 1930: 37000, 1937: 43000}
HK = {1889: 250, 1900: 900, 1905: 1500, 1914: 3000, 1920: 3800, 1930: 6500, 1937: 7500}
# 経営主体別（台湾等を除く。台湾等は帝国鉄道とみなして帝国鉄道から引く。1889・1900年は推定）
KIND = {1889: (400, 900, 2450), 1900: (2400, 1900, 5200), 1905: (3500, 2500, 6500), 1914: (7500, 3800, 9200),
        1920: (9700, 4300, 10500), 1930: (16800, 6000, 14200), 1937: (20500, 6750, 15750)}
KINDS = ("imperial", "fief", "private")


def read_n03(n):
    z = RAW / f"N03-200101_{n:02d}_GML.zip"
    shp = next(x for x in zipfile.ZipFile(z).namelist() if x.endswith(".shp"))
    g = gpd.read_file(f"zip://{z}!{shp}").set_crs(4612, allow_override=True).to_crs(4326)
    g["geometry"] = shapely.make_valid(g.geometry.values)
    return g


def build_nodes():
    rows = []
    for n in range(1, 48):
        g = read_n03(n)
        pref = g["N03_001"].dropna().iloc[0]
        g = g[g["N03_004"].notna()]
        g = g.dissolve(by=["N03_003", "N03_004"], as_index=False, dropna=False) if g["N03_003"].notna().any() else g
        for gun, grp in g.groupby(g["N03_003"].fillna("")):
            towns = grp[grp["N03_004"].str.endswith("町")]
            pick = towns if pref != "北海道" else grp[grp["N03_004"].str.endswith(("町", "村", "村他"))]
            for _, r in pick.iterrows():
                p = r.geometry.representative_point()
                w = 1.0 if r["N03_004"].endswith("町") else 0.6
                rows.append((r["N03_004"].removesuffix("他"), "town", w, p.x, p.y, pref))
            if pref != "北海道":
                for _, r in grp[grp["N03_004"].str.endswith(("村", "村他"))].iterrows():
                    p = r.geometry.representative_point()
                    rows.append((r["N03_004"].removesuffix("他"), "village", 0.4, p.x, p.y, pref))
            if towns.empty and gun and gun.endswith("郡") and pref != "北海道":
                p = shapely.union_all(grp.geometry.values).representative_point()
                rows.append((gun, "gun", 0.7, p.x, p.y, pref))
        print("nodes", n, pref, len(rows))
    cities = json.loads((GEO / "geometry" / "cities.geojson").read_text())["features"]
    last = {}
    for f in cities:
        last[f["properties"]["id"]] = f
    for f in last.values():
        gm = shapely.geometry.shape(f["geometry"])
        area = gm.area * 111 * 91  # 粗い km²
        p = gm.representative_point()
        rows.append((f["properties"]["name"], "city", 2 + min(area / 40, 4), p.x, p.y, f["properties"]["pref"]))
    rows.append(("京", "city", 6, 135.758, 35.01, "京都府"))
    pts = gpd.GeoDataFrame(rows, columns=["name", "type", "w", "x", "y", "pref"], geometry=gpd.points_from_xy([r[3] for r in rows], [r[4] for r in rows]), crs=4326)
    extra = []
    for f in json.loads((GEO / "geometry" / "industry_zones.geojson").read_text())["features"]:
        p = shapely.geometry.shape(f["geometry"]).representative_point()
        extra.append((f["properties"]["name"], "industry", 3.0, p.x, p.y))
    for f in json.loads((GEO / "geometry" / "facilities.geojson").read_text())["features"]:
        p = shapely.geometry.shape(f["geometry"])
        extra.append((f["properties"]["name"], "facility", 2.0, p.x, p.y))
    tree = cKDTree(np.c_[pts.x * 0.82, pts.y])
    for name, typ, w, x, y in extra:
        _, i = tree.query([x * 0.82, y])
        rows.append((name, typ, w, x, y, rows[i][5]))
    df = pd.DataFrame(rows, columns=["name", "type", "w", "x", "y", "pref"])
    # 2km 以内の重なりは重みの大きい方へ。村は他の拠点から VILLAGE_KM 以内なら除く（間引き）
    df = df.sort_values("w", ascending=False, kind="stable").reset_index(drop=True)
    xy = np.c_[df.x * 0.82 * 111, df.y * 111]
    tree = cKDTree(xy)
    rad = np.where(df["type"] == "village", VILLAGE_KM, 2.0)
    keep = np.ones(len(df), bool)
    for i in range(len(df)):
        if keep[i]:
            for j in tree.query_ball_point(xy[i], VILLAGE_KM):
                if j > i and np.hypot(*(xy[j] - xy[i])) < rad[j]:
                    keep[j] = False
    df = df[keep].reset_index(drop=True)
    df["region"] = df["pref"].map(REGION)
    return df


def build_candidates(df, grid, cost):
    xy = np.c_[df.x * np.cos(np.radians(df.y)) * 111, df.y * 111]
    tree = cKDTree(xy)
    pairs = set()
    for i in range(len(df)):
        lim = MAX_KM_HK if df.region[i] == "北海道" else MAX_KM
        d, js = tree.query(xy[i], K + 1, distance_upper_bound=lim)
        for dd, j in zip(d[1:], js[1:]):
            if np.isfinite(dd):
                pairs.add((min(i, j), max(i, j)))
    out = []
    for n, (i, j) in enumerate(sorted(pairs)):
        try:
            s = grid.snap(grid.rc(df.x[i], df.y[i]), cost)
            t = grid.snap(grid.rc(df.x[j], df.y[j]), cost)
        except ValueError:
            continue
        m_ = 25
        r0, r1 = max(min(s[0], t[0]) - m_, 0), min(max(s[0], t[0]) + m_, cost.shape[0])
        c0, c1 = max(min(s[1], t[1]) - m_, 0), min(max(s[1], t[1]) + m_, cost.shape[1])
        sub = cost[r0:r1, c0:c1]
        m = MCP_Geometric(sub, fully_connected=True)
        cum, _ = m.find_costs([(s[0] - r0, s[1] - c0)], [(t[0] - r0, t[1] - c0)])
        tot = cum[t[0] - r0, t[1] - c0]
        if not np.isfinite(tot):
            continue
        path = m.traceback((t[0] - r0, t[1] - c0))
        cells = np.array([(r + r0) * cost.shape[1] + (c + c0) for r, c in path], dtype=np.int64)
        line = shapely.LineString([grid.lonlat(r + r0, c + c0) for r, c in path]).simplify(0.003)
        km = R.length_km(line)
        if km < 1:
            continue
        # 険しさ：史実の路線の割引を除いた費用 ÷ 距離（平地で約1）
        flat = grid.base.ravel()[cells].mean()
        out.append({"a": i, "b": j, "km": km, "rough": float(flat), "cells": cells, "line": line})
        if n % 1000 == 0:
            print("candidates", n, len(pairs))
    return out


def short(name):
    for suf in ("村他", "町", "村", "郡"):
        if name.endswith(suf) and len(name) > len(suf) + 0:
            return name[: -len(suf)] if len(name) - len(suf) >= 1 else name
    return name


def group_routes(out, log, df, trunk_conn):
    """支線の区間を系統（〇〇線）にまとめる（ストローク法）。各拠点で、同じ経営者の区間どうしを、
    まっすぐ続く組（曲がりが TURN_MAX 度以内で小さい順）から対にし、対をたどった連なりを一つの系統とする。
    幹線の駅では区切る。名前は両端の拠点の名前（仮）。"""
    inc = defaultdict(list)
    for i, l in enumerate(log):
        for v in l["nodes"]:
            inc[v].append(i)

    def bearing(i, v):
        """拠点 v から区間 i の向き（線の v 側の端から 3 点目まで）。"""
        cs = out[i]["geometry"]["coordinates"]
        p0 = np.array([df.x[v], df.y[v]])
        if np.hypot(*(np.array(cs[0]) - p0)) > np.hypot(*(np.array(cs[-1]) - p0)):
            cs = cs[::-1]
        q = np.array(cs[min(3, len(cs) - 1)]) - np.array(cs[0])
        return math.atan2(q[1], q[0] * math.cos(math.radians(df.y[v])))

    pair = {}  # (区間, 拠点) → 続く区間
    for v, es in inc.items():
        if trunk_conn[v] < 9999 or len(es) < 2:
            continue
        cand = []
        for x in range(len(es)):
            for y in range(x + 1, len(es)):
                i, j = es[x], es[y]
                if log[i]["owner"].split("。")[0] != log[j]["owner"].split("。")[0]:
                    continue
                d = abs((bearing(i, v) - bearing(j, v) + math.pi) % (2 * math.pi) - math.pi)
                turn = 180 - math.degrees(d)
                if turn <= TURN_MAX:
                    cand.append((turn, i, j))
        used = set()
        for turn, i, j in sorted(cand):
            if i not in used and j not in used:
                used |= {i, j}
                pair[(i, v)] = j
                pair[(j, v)] = i
    seen, routes = set(), []
    order = sorted(range(len(log)), key=lambda i: (log[i]["opened"], i))
    for i0 in order:
        if i0 in seen:
            continue
        seen.add(i0)
        sides = []
        for v0 in log[i0]["nodes"]:
            v, cur, part = v0, i0, []
            while (cur, v) in pair and pair[(cur, v)] not in seen:
                nxt = pair[(cur, v)]
                seen.add(nxt)
                part.append(nxt)
                cur = nxt
                v = log[nxt]["nodes"][0] if log[nxt]["nodes"][1] == v else log[nxt]["nodes"][1]
            sides.append((v, part))
        (a, pa), (b, pb) = sides
        chain = pa[::-1] + [i0] + pb
        if df.w[b] > df.w[a]:
            a, b = b, a
        routes.append({"nodes": (a, b), "lines": chain})
    names = Counter()
    res = []
    for n, r in enumerate(sorted(routes, key=lambda r: min(log[i]["opened"] for i in r["lines"])), 1):
        a, b = r["nodes"]
        nm = f"{short(df.name[a])}–{short(df.name[b])}線" if a != b else f"{short(df.name[a])}環状線"
        names[nm] += 1
        if names[nm] > 1:
            nm = f"{nm[:-1]}{names[nm]}線"
        rid = f"ln_{n:04d}"
        km = sum(log[i]["km"] for i in r["lines"])
        for i in r["lines"]:
            log[i]["route"] = rid
            out[i]["properties"]["route_id"] = rid
            out[i]["properties"]["route"] = nm
        res.append({"id": rid, "name": nm, "km": round(km, 1), "sections": len(r["lines"]),
                    "opened": [min(log[i]["opened"] for i in r["lines"]), max(log[i]["opened"] for i in r["lines"])],
                    "owner": log[r["lines"][0]]["owner"], "region": log[r["lines"][0]]["region"]})
    kms = sorted(x["km"] for x in res)
    print("系統", len(res), "区間", len(log), "平均", round(sum(kms) / len(kms)), "km 中央", round(kms[len(kms) // 2]), "km 最長", round(kms[-1]))
    return res


def main():
    rng = random.Random(SEED)
    grid = R.Grid()
    ne = gpd.read_file(f"zip://{R.NE_RAIL}", bbox=(122, 23, 149, 46))
    grid.burn_history([g for gm in ne.geometry for g in getattr(gm, "geoms", [gm])])
    cost = grid.cost()
    if CACHE.exists():
        df, cands = pickle.loads(CACHE.read_bytes())
    else:
        df = build_nodes()
        cands = build_candidates(df, grid, cost)
        CACHE.write_bytes(pickle.dumps((df, cands)))
    print("nodes", len(df), "candidates", len(cands))

    railfc = json.loads((GEO / "geometry" / "railways.geojson").read_text())
    trunk = [f for f in railfc["features"] if f["properties"]["class"] != "branch" or f["properties"]["id"].startswith("rail_tw")]
    ents = {e["id"]: e["name"] for p in (GEO / "entities").glob("*.json") for e in json.loads(p.read_text())["entities"]}
    at = lordship_at()
    dist = gpd.read_file(GEO / "geometry" / "districts.geojson")[["id", "from", "to", "geometry"]]
    dist["f"] = dist["from"].astype(str).str[:4].astype(int)
    dist["t"] = dist["to"].fillna("9999").astype(str).str[:4].astype(int)

    # 地域の判定（線の点を最寄りの拠点の府県で）
    ntree = cKDTree(np.c_[df.x * 0.82, df.y])
    regions = df["region"].values

    def km_by_region(line, total):
        pts = [line.interpolate(t, normalized=True) for t in np.linspace(0, 1, 21)[:-1] + 0.025]
        _, idx = ntree.query([[p.x * 0.82, p.y] for p in pts])
        c = Counter(regions[idx])
        return {r: total * v / len(pts) for r, v in c.items()}

    lines = []  # (from, region_km dict, owners, km)
    for f in trunk:
        p = f["properties"]
        if p["class"] == "ferry":
            continue
        lines.append({"from": int(p["from"]), "reg": km_by_region(shapely.geometry.shape(f["geometry"]), p["km"]), "owners": p["owners"]})

    def kind_at(owners, y):
        for o in owners:
            if int(o["from"]) <= y and (o["to"] is None or y < int(o["to"])):
                return o["kind"]
        return None

    def totals(y):
        reg, kind = Counter(), Counter()
        for ln in lines:
            if ln["from"] <= y:
                for r, v in ln["reg"].items():
                    reg[r] += v
                kind[kind_at(ln["owners"], y)] += sum(ln["reg"].values())
        return reg, kind

    # 幹線の駅（幹線から 3km 以内の拠点）
    conn = np.full(len(df), 9999)
    occ = np.zeros(cost.size, bool)
    W = cost.shape[1]

    def mark(cells):
        r, c = cells // W, cells % W
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                rr, cc = np.clip(r + dr, 0, cost.shape[0] - 1), np.clip(c + dc, 0, W - 1)
                occ[rr * W + cc] = True

    trunk_geo = [(int(f["properties"]["from"]), shapely.geometry.shape(f["geometry"])) for f in trunk if f["properties"]["class"] != "ferry"]
    pts = shapely.points(df.x.values, df.y.values)
    trunk_conn = np.full(len(df), 9999)
    for y, g in trunk_geo:
        near = shapely.dwithin(pts, g, 0.03)
        trunk_conn[near] = np.minimum(trunk_conn[near], y)
        cs = np.asarray(g.coords)
        rcs = []
        for (a, b), (c, d) in zip(cs[:-1], cs[1:]):
            r0, c0 = grid.rc(a, b)
            r1, c1 = grid.rc(c, d)
            k = max(abs(r1 - r0), abs(c1 - c0), 1)
            rcs += list(zip(np.linspace(r0, r1, k + 1).round().astype(int), np.linspace(c0, c1, k + 1).round().astype(int)))
        mark(np.array([r * W + c for r, c in rcs], dtype=np.int64))

    A = np.array([c["a"] for c in cands])
    B = np.array([c["b"] for c in cands])
    creg = np.array([regions[c["a"]] if regions[c["a"]] == regions[c["b"]] else
                     max(km_by_region(c["line"], 1).items(), key=lambda x: x[1])[0] for c in cands])
    base_w = np.array([math.sqrt(df.w[c["a"]] * df.w[c["b"]]) * 10 / (c["km"] + 5) / c["rough"] ** ROUGH_EXP for c in cands])
    # 候補から除く：大回りの線（経路 ÷ 直線 > DETOUR_MAX）、険しい山地の村・郡どうしの線（険しさ > ROUGH_MAX）
    straight = np.array([math.hypot((df.x[c["a"]] - df.x[c["b"]]) * math.cos(math.radians(df.y[c["a"]])) * 111,
                                    (df.y[c["a"]] - df.y[c["b"]]) * 111) for c in cands])
    detour = np.array([c["km"] for c in cands]) / np.maximum(straight, 10)
    minor = np.array([max(df.w[c["a"]], df.w[c["b"]]) < 1 for c in cands])
    rough = np.array([c["rough"] for c in cands])
    alive = ~((detour > DETOUR_MAX) | (minor & (rough > ROUGH_MAX)))
    # 候補の両端での向き（拠点から線の向き）。路線を伸ばす判定（MOMENTUM）に使う
    def end_bearing(line, x, y):
        cs = np.asarray(line.coords)
        if np.hypot(*(cs[0] - (x, y))) > np.hypot(*(cs[-1] - (x, y))):
            cs = cs[::-1]
        q = cs[min(3, len(cs) - 1)] - cs[0]
        return math.atan2(q[1], q[0] * math.cos(math.radians(y)))
    bear_a = np.array([end_bearing(c["line"], df.x[c["a"]], df.y[c["a"]]) for c in cands])
    bear_b = np.array([end_bearing(c["line"], df.x[c["b"]], df.y[c["b"]]) for c in cands])
    deg = np.zeros(len(df), int)  # 支線の区間の数
    leaf = np.zeros(len(df))  # 行き止まりの拠点での、既設の区間の向き
    leafkind = [None] * len(df)  # 行き止まりの拠点での、既設の区間の経営の種類
    print("除いた候補", int((~alive).sum()), "大回り", int((detour > DETOUR_MAX).sum()), "山地の村", int((minor & (rough > ROUGH_MAX)).sum()))
    dsel = gpd.GeoDataFrame(geometry=[c["line"] for c in cands], crs=4326)
    hits = gpd.sjoin(dsel, dist, predicate="intersects")
    by_cand = defaultdict(list)
    for ci, row in hits.iterrows():
        by_cand[ci].append((row["id"], row["f"], row["t"], row["index_right"]))

    def houses_along(ci, y):
        hold = at(y)
        lens = Counter()
        line = cands[ci]["line"]
        for did, f, t, ri in by_cand[ci]:
            if f <= y < t:
                lens[hold.get(did, "unknown")] += line.intersection(dist.geometry[ri]).length
        return lens

    out, log = [], []
    nbr = 0
    for a, b in PERIODS:
        conn = np.minimum(conn, np.where(trunk_conn <= b, trunk_conn, 9999))
        reg, kinds = totals(b)
        hk_t = HK[b]
        main_t = TOTAL[b] - hk_t
        cur_main = sum(v for r, v in reg.items() if r != "北海道")
        gaps = {r: max(R1937[r] - reg[r], 0) for r in R1937 if r != "北海道"}
        need = max(main_t - cur_main, 0)
        tgt = {r: reg[r] + need * g / max(sum(gaps.values()), 1) for r, g in gaps.items()}
        tgt["北海道"] = hk_t
        kt = dict(zip(KINDS, KIND[b]))
        exhausted = set()
        # 帝国が経営しうる候補（領国をまたぐ・直轄地の中。時期の終わりの領主権で粗く判定）
        hold = at(b)
        ximp = np.zeros(len(cands), bool)
        for ci in np.flatnonzero(alive):
            if creg[ci] == "北海道":
                continue
            hs = {hold.get(did, "unknown") for did, f, t, _ in by_cand[ci] if f <= b < t}
            nh = sum(1 for h in hs if h.startswith("house_"))
            ximp[ci] = nh == 0 or (nh >= 2 and b >= 1889)
        picks = Counter()
        while True:
            open_r = [(tgt[r] - reg[r]) / tgt[r] for r in tgt]
            r = max((r for r in tgt if r not in exhausted and reg[r] < tgt[r]), key=lambda r: (tgt[r] - reg[r]) / tgt[r], default=None)
            if r is None:
                break
            ca, cb = conn[A] <= b, conn[B] <= b
            front = alive & (creg == r) & (ca | cb)
            idx = np.flatnonzero(front)
            if not len(idx):
                exhausted.add(r)
                continue
            w = base_w[idx] * np.where(ca[idx] & cb[idx], 0.3, 1.0)
            # 路線を伸ばす：行き止まりの拠点からまっすぐ続く候補を重くし、途中の拠点から分かれる候補を軽くする
            for E, bear, cx in ((A, bear_a, ca), (B, bear_b, cb)):
                e = E[idx]
                on = cx[idx] & (trunk_conn[e] > b)
                turn = 180 - np.degrees(np.abs((bear[idx] - leaf[e] + np.pi) % (2 * np.pi) - np.pi))
                mom = np.where(turn < 45, MOMENTUM, np.where(turn < 70, MOMENTUM / 2, 1.0))
                w = w * np.where(on & (deg[e] == 1), mom, np.where(on & (deg[e] == 2), SPUR, 1.0))
            # 帝国鉄道の不足が大きいほど、帝国が経営しうる候補を選びやすくする
            d_imp = max(kt["imperial"] - kinds["imperial"], 0)
            d_oth = max(kt["fief"] - kinds["fief"], 0) + max(kt["private"] - kinds["private"], 0)
            m_imp = min(max(IMP_F * (d_imp + 100) / (d_oth + 100), 0.3), IMP_CAP)
            w = w * np.where(ximp[idx], m_imp, 1.0)
            ci = idx[rng.choices(range(len(idx)), weights=w)[0]]
            alive[ci] = False
            c = cands[ci]
            if occ[c["cells"]].mean() > OVERLAP:
                continue
            start = min(conn[c["a"]], conn[c["b"]])
            y = rng.randint(max(a, start), b)
            conn[c["a"]] = min(conn[c["a"]], y)
            conn[c["b"]] = min(conn[c["b"]], y)
            mark(c["cells"])
            # 既設の線の行き止まりからまっすぐ（70度以内）続くなら、その線の経営の種類を引き継ぎうる
            parent = None
            for v, bv in ((c["a"], bear_a[ci]), (c["b"], bear_b[ci])):
                if deg[v] == 1 and trunk_conn[v] > b:
                    turn = 180 - math.degrees(abs((bv - leaf[v] + math.pi) % (2 * math.pi) - math.pi))
                    if turn < 70:
                        parent = leafkind[v]
            for v, bv in ((c["a"], bear_a[ci]), (c["b"], bear_b[ci])):
                deg[v] += 1
                leaf[v] = bv
            lens = houses_along(ci, y)
            hs = {h for h, l in lens.items() if l > 0.01 and h.startswith("house_")}
            others = sum(l for h, l in lens.items() if not h.startswith("house_"))
            if r == "北海道":
                elig = ["private"]
            elif len(hs) == 1 and others < 0.01:
                elig = ["fief", "private"]
            elif not hs:
                elig = ["imperial", "private"]
            else:
                elig = ["private"] if y < 1889 else ["imperial", "private"]
            ww = [max(kt[k] - kinds[k], 0) * (PRIVATE_F if k == "private" else 1) + 50 for k in elig]
            if parent in elig and kt[parent] > kinds[parent] and rng.random() < INHERIT:
                k = parent
            else:
                k = rng.choices(elig, weights=ww)[0]
            leafkind[c["a"]] = leafkind[c["b"]] = k
            names = [ents.get(h, h) for h, _ in lens.most_common() if h.startswith("house_")]
            if k == "fief":
                owner = f"領国政府（{names[0]}）"
            elif k == "imperial":
                owner = "帝国"
            elif r == "北海道":
                owner = "民間（領主系・共同出資会社）" + (f"。沿線：{'・'.join(names[:3])}" if names else "")
            elif len(hs) == 1 and others < 0.01:
                owner = f"民間（{names[0]}の免許）"
            else:
                owner = "民間（帝国の免許）"
            nbr += 1
            km = c["km"]
            rk = km_by_region(c["line"], km)
            lines.append({"from": y, "reg": rk, "owners": [{"from": str(y), "to": None, "owner": owner, "kind": k}]})
            for rr, v in rk.items():
                reg[rr] += v
            kinds[k] += km
            picks[r] += 1
            na, nb = df.name[c["a"]], df.name[c["b"]]
            sid = f"rail_br_{nbr:04d}"
            log.append({"id": sid, "name": f"{na}–{nb}", "nodes": [int(c["a"]), int(c["b"])], "period": [a, b], "opened": y, "region": r, "kind": k, "owner": owner, "km": round(km, 1)})
            out.append({"type": "Feature", "id": sid, "properties": {
                "id": sid, "version": 1, "name": f"{na}–{nb}", "class": "branch", "from": str(y), "to": None, "gauge": 1435,
                "owners": [{"from": str(y), "to": None, "owner": owner, "kind": k}], "km": round(km, 1), "region": r,
                "status": "provisional", "method": "dice", "geometry_method": "estimated",
                "sources": ["wiki:economy/railway-history.md", "wiki:economy/transport-plan.md", "wiki:editorial/dice-rolls-railways.md",
                            "ext:gsi_dem", "ext:natural_earth_10m"],
                "note": f"支線・地域線（{a}〜{b}年の時期のダイス）。拠点 {na}（{df.type[c['a']]}）と {nb}（{df.type[c['b']]}）を結ぶ。経路は標高と現代の主要路線を参照した推定。"},
                "geometry": shapely.geometry.mapping(c["line"])})
        reg, kinds = totals(b)
        print(b, "合計", round(sum(reg.values())), {r: round(v) for r, v in reg.items()}, {k: round(v) for k, v in kinds.items()}, "本数", sum(picks.values()),
              "尽きた地域", sorted(exhausted))
    routes = group_routes(out, log, df, trunk_conn)
    railfc["features"] = trunk + out
    (GEO / "geometry" / "railways.geojson").write_text(json.dumps(railfc, ensure_ascii=False, separators=(",", ":")))
    summ = {}
    for y in sorted(TOTAL):
        reg, kinds = totals(y)
        summ[y] = {"total": round(sum(reg.values())), "target": TOTAL[y], "regions": {r: round(v) for r, v in sorted(reg.items())},
                   "kinds": {k: round(v) for k, v in kinds.items() if k}, "kind_target": dict(zip(KINDS, KIND[y]))}
    (GEO / "events" / "branch_rolls.json").write_text(json.dumps({"seed": SEED, "summary": summ, "routes": routes, "lines": log}, ensure_ascii=False, indent=1))
    print(json.dumps(summ, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
