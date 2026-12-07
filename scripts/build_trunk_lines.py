#!/usr/bin/env python3
"""鉄道の幹線（作者承認の一覧と時期、2026年12月）の経路・開業年・建設者を決める。

  - 経路：経由地を順に、標高と現代の主要路線（Natural Earth）を参照した最小コスト経路で結ぶ（rail_routing.py）
  - 開業年：区間ごとに承認された時期の中でダイス（乱数の種 SEED）
  - 建設者：区間がひとつの領国の中なら その領主、帝国直轄地の中なら帝国、領国をまたぐなら
    1889年より前は帝国の免許による民間（領主の出資を含む）、1889年以後は帝国（帝国交通例・15年計画）。
    「帝国」と指定した区間は帝国。領国は開業年の郡ごとの最大の領主権の持ち主で判定する
  - 1906〜09年の買収：領国をまたぐ民間の幹線は、その間のダイスの年に帝国鉄道へ移る
出力: geography/geometry/railways.geojson（rail_<id>）、geography/events/trunk_rolls.json

使い方: python scripts/build_trunk_lines.py
"""
import json
import pathlib
import random
import sys
from collections import Counter

import geopandas as gpd
import shapely
from shapely.geometry import shape

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import rail_routing as R  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
SEED = 20261211

N = {  # 経由地（駅のある町の代表点）
    "京都": (135.758, 34.985), "大坂": (135.497, 34.702), "神戸": (135.18, 34.68), "大津": (135.87, 35.00), "米原": (136.29, 35.31),
    "大垣": (136.61, 35.37), "名古屋": (136.88, 35.17), "浜松": (137.73, 34.70), "静岡": (138.39, 34.97), "沼津": (138.86, 35.10),
    "御殿場": (138.93, 35.30), "小田原": (139.15, 35.26), "横浜": (139.62, 35.46), "江戸": (139.77, 35.67), "上野": (139.776, 35.713),
    "新宿": (139.70, 35.69), "姫路": (134.69, 34.83), "岡山": (133.92, 34.67), "福山": (133.36, 34.49), "広島": (132.47, 34.40),
    "徳山": (131.81, 34.05), "下関": (130.92, 33.95), "宇都宮": (139.88, 36.56), "白河": (140.21, 37.13), "郡山": (140.39, 37.40),
    "福島": (140.47, 37.75), "仙台": (140.88, 38.26), "一関": (141.13, 38.93), "盛岡": (141.14, 39.70), "八戸": (141.49, 40.51),
    "青森": (140.74, 40.83), "敦賀": (136.07, 35.65), "福井": (136.21, 36.06), "金沢": (136.65, 36.58), "富山": (137.21, 36.70),
    "直江津": (138.24, 37.18), "高崎": (139.01, 36.32), "軽井沢": (138.63, 36.34), "長野": (138.19, 36.64), "長岡": (138.85, 37.45),
    "新潟": (139.04, 37.91), "米沢": (140.11, 37.91), "山形": (140.33, 38.25), "新庄": (140.30, 38.76), "秋田": (140.10, 39.72),
    "弘前": (140.47, 40.60), "八王子": (139.34, 35.66), "甲府": (138.57, 35.67), "塩尻": (137.95, 36.11), "木曽福島": (137.69, 35.84),
    "中津川": (137.50, 35.50), "福知山": (135.13, 35.30), "鳥取": (134.23, 35.49), "米子": (133.33, 35.43), "松江": (133.05, 35.46),
    "益田": (131.85, 34.68), "長門": (131.18, 34.37), "門司": (130.96, 33.94), "小倉": (130.88, 33.89), "博多": (130.42, 33.59),
    "鳥栖": (130.51, 33.38), "熊本": (130.69, 32.79), "八代": (130.60, 32.51), "鹿児島": (130.55, 31.58), "佐賀": (130.30, 33.26),
    "長崎": (129.87, 32.75), "大分": (131.61, 33.23), "宮崎": (131.42, 31.91), "高松": (134.05, 34.35), "多度津": (133.75, 34.27),
    "松山": (132.77, 33.84), "高知": (133.53, 33.56), "徳島": (134.55, 34.07), "函館": (140.73, 41.77), "長万部": (140.38, 42.51),
    "小樽": (141.00, 43.20), "札幌": (141.35, 43.07), "岩見沢": (141.77, 43.20), "苫小牧": (141.60, 42.64), "室蘭": (140.97, 42.33),
    "旭川": (142.36, 43.77), "名寄": (142.46, 44.36), "稚内": (141.68, 45.41), "富良野": (142.38, 43.34), "新得": (142.96, 43.08),
    "帯広": (143.20, 42.92), "釧路": (144.38, 42.98), "北見": (143.90, 43.80), "網走": (144.27, 44.02),
}
# id, 線名, 経由地, 開業の時期, 建設者の指定（None は判定）
SEGMENTS = [
    ("kyoto_kobe", "京都–大坂–神戸", ["京都", "大坂", "神戸"], (1872, 1875), "帝国"),
    ("tokaido_edo_odawara", "東海道（江戸–小田原）", ["江戸", "横浜", "小田原"], (1880, 1888), None),
    ("tokaido_hakone", "東海道（小田原–沼津・箱根越え）", ["小田原", "御殿場", "沼津"], (1890, 1894), "帝国"),
    ("tokaido_numazu_nagoya", "東海道（沼津–名古屋）", ["沼津", "静岡", "浜松", "名古屋"], (1880, 1888), None),
    ("tokaido_nagoya_kyoto", "東海道（名古屋–京都）", ["名古屋", "大垣", "米原", "大津", "京都"], (1878, 1888), None),
    ("sanyo_kobe_hiroshima", "山陽道（神戸–広島）", ["神戸", "姫路", "岡山", "福山", "広島"], (1880, 1888), None),
    ("sanyo_hiroshima_shimonoseki", "山陽道（広島–下関）", ["広島", "徳山", "下関"], (1889, 1895), "帝国"),
    ("tohoku_edo_sendai", "東北道（江戸–仙台）", ["上野", "宇都宮", "白河", "郡山", "福島", "仙台"], (1880, 1888), None),
    ("tohoku_sendai_aomori", "東北道（仙台–青森）", ["仙台", "一関", "盛岡", "八戸", "青森"], (1889, 1895), "帝国"),
    ("takasaki", "高崎線（江戸–高崎）", ["上野", "高崎"], (1880, 1886), None),
    ("shinetsu_takasaki_naoetsu", "信越（高崎–直江津）", ["高崎", "軽井沢", "長野", "直江津"], (1890, 1898), "帝国"),
    ("shinetsu_naoetsu_niigata", "信越（直江津–新潟）", ["直江津", "長岡", "新潟"], (1895, 1900), "帝国"),
    ("hokuriku_maibara_kanazawa", "北陸（米原–金沢）", ["米原", "敦賀", "福井", "金沢"], (1886, 1895), None),
    ("hokuriku_kanazawa_naoetsu", "北陸（金沢–直江津）", ["金沢", "富山", "直江津"], (1895, 1902), "帝国"),
    ("ou_fukushima_akita", "奥羽（福島–秋田）", ["福島", "米沢", "山形", "新庄", "秋田"], (1895, 1904), "帝国"),
    ("ou_akita_aomori", "奥羽（秋田–青森）", ["秋田", "弘前", "青森"], (1895, 1902), None),
    ("chuo_edo_shiojiri", "中央（江戸–塩尻）", ["新宿", "八王子", "甲府", "塩尻"], (1900, 1906), "帝国"),
    ("chuo_shiojiri_nagoya", "中央（塩尻–名古屋）", ["塩尻", "木曽福島", "中津川", "名古屋"], (1900, 1908), "帝国"),
    ("sanin_kyoto_fukuchiyama", "山陰（京都–福知山）", ["京都", "福知山"], (1895, 1902), None),
    ("sanin_fukuchiyama_tottori", "山陰（福知山–鳥取）", ["福知山", "鳥取"], (1900, 1908), "帝国"),
    ("sanin_tottori_matsue", "山陰（鳥取–松江）", ["鳥取", "米子", "松江"], (1893, 1900), None),
    ("sanin_matsue_shimonoseki", "山陰（松江–下関）", ["松江", "益田", "長門", "下関"], (1905, 1914), "帝国"),
    ("kyushu_moji_hakata", "九州（門司–博多）", ["門司", "小倉", "博多"], (1885, 1890), None),
    ("kyushu_hakata_kumamoto", "九州（博多–熊本）", ["博多", "鳥栖", "熊本"], (1889, 1895), None),
    ("kyushu_kumamoto_kagoshima", "九州（熊本–鹿児島）", ["熊本", "八代", "鹿児島"], (1895, 1905), None),
    ("kyushu_tosu_nagasaki", "九州（鳥栖–長崎）", ["鳥栖", "佐賀", "長崎"], (1891, 1898), None),
    ("kyushu_kokura_miyazaki", "九州東岸（小倉–宮崎）", ["小倉", "大分", "宮崎"], (1897, 1910), None),
    ("shikoku_takamatsu_matsuyama", "四国（高松–松山）", ["高松", "多度津", "松山"], (1890, 1900), None),
    ("shikoku_tadotsu_kochi", "四国（多度津–高知）", ["多度津", "高知"], (1900, 1910), None),
    ("shikoku_takamatsu_tokushima", "四国（高松–徳島）", ["高松", "徳島"], (1895, 1902), None),
    ("hk_otaru_iwamizawa", "北海道（小樽–札幌–岩見沢）", ["小樽", "札幌", "岩見沢"], (1880, 1886), None),
    ("hk_iwamizawa_muroran", "北海道（岩見沢–室蘭）", ["岩見沢", "苫小牧", "室蘭"], (1890, 1895), None),
    ("hk_hakodate_otaru", "北海道（函館–小樽）", ["函館", "長万部", "小樽"], (1895, 1904), None),
    ("hk_iwamizawa_asahikawa", "北海道（岩見沢–旭川）", ["岩見沢", "旭川"], (1895, 1899), None),
    ("hk_asahikawa_wakkanai", "北海道（旭川–稚内）", ["旭川", "名寄", "稚内"], (1900, 1912), None),
    ("hk_asahikawa_kushiro", "北海道（旭川–釧路）", ["旭川", "富良野", "新得", "帯広", "釧路"], (1898, 1907), None),
    ("hk_asahikawa_abashiri", "北海道（旭川–網走）", ["旭川", "北見", "網走"], (1905, 1914), None),
]
FERRIES = [("kanmon", "関門連絡船", ["下関", "門司"], (1891, 1891)), ("seikan", "青函連絡船", ["青森", "函館"], (1895, 1895))]


def lordship_at():
    """年 → 郡ごとの最大の持ち主（帝国直轄は imperial_direct）。"""
    lord = json.loads((GEO / "assignments" / "lordship.json").read_text())

    def at(y):
        out = {}
        for r in lord["records"]:
            for h in r["history"]:
                f = int(str(h["from"])[:4])
                t = int(str(h["to"])[:4]) if h.get("to") else 9999
                if f <= y < t:
                    out[r["territory_id"]] = max(h["lordship"], key=lambda x: x["share"])["holder"]
        return out
    return at


def main():
    rng = random.Random(SEED)
    grid = R.Grid()
    ne = gpd.read_file(f"zip://{R.NE_RAIL}", bbox=(122, 23, 149, 46))
    grid.burn_history([g for gm in ne.geometry for g in getattr(gm, "geoms", [gm])])
    cost = grid.cost()
    dist = gpd.read_file(GEO / "geometry" / "districts.geojson")[["id", "name", "from", "to", "geometry"]]
    ents = {e["id"]: e["name"] for p in (GEO / "entities").glob("*.json") for e in json.loads(p.read_text())["entities"]}
    at = lordship_at()
    feats, log = [], []
    for sid, name, via, (a, b), fixed in SEGMENTS:
        line = grid.route([N[v] for v in via], cost)
        y = rng.randint(a, b)
        # 通る郡と、その年の持ち主
        hold = at(y)
        live = dist[(dist["from"].astype(str).str[:4].astype(int) <= y) & (dist["to"].isna() | (dist["to"].fillna("9999").astype(str).str[:4].astype(int) > y))]
        hit = live[live.intersects(line)]
        lens = Counter()
        for _, d in hit.iterrows():
            lens[hold.get(d["id"], "unknown")] += line.intersection(d.geometry).length
        houses = {h for h, l in lens.items() if l > 0.02 and h.startswith("house_")}
        direct_only = set(lens) <= {"imperial_direct"}
        if fixed == "帝国" or direct_only:
            builder, kind = "帝国", "imperial"
        elif len(houses) == 1 and lens.most_common(1)[0][0] in houses and sum(l for h, l in lens.items() if h not in houses) < 0.02:
            h = next(iter(houses))
            builder, kind = f"領主（{ents.get(h, h)}）", "fief"
        elif y >= 1889:
            builder, kind = "帝国", "imperial"
        else:
            builder, kind = "民間（帝国の免許。沿線の領主の出資を含む）", "private"
        owners = [{"from": str(y), "to": None, "owner": builder, "kind": kind}]
        if kind == "private":
            yb = rng.randint(1906, 1909)
            owners = [{"from": str(y), "to": str(yb), "owner": builder, "kind": kind},
                      {"from": str(yb), "to": None, "owner": "帝国（領国をまたぐ民間幹線の買収）", "kind": "imperial"}]
        km = R.length_km(line)
        log.append({"id": sid, "name": name, "period": [a, b], "opened": y, "builder": builder, "km": round(km),
                    "along": {ents.get(h, h): round(l, 3) for h, l in lens.most_common()}})
        feats.append({"type": "Feature", "id": f"rail_{sid}", "properties": {
            "id": f"rail_{sid}", "version": 1, "name": name, "class": "trunk", "from": str(y), "to": None, "gauge": 1435,
            "owners": owners, "km": round(km, 1), "status": "provisional", "method": "dice", "geometry_method": "estimated",
            "sources": ["wiki:economy/railway-history.md", "wiki:economy/transport-plan.md", "wiki:editorial/dice-rolls-railways.md",
                        "ext:gsi_dem", "ext:natural_earth_10m"],
            "note": f"経由地：{'・'.join(via)}。経路は標高と現代の主要路線を参照した推定。開業年は{a}〜{b}年のダイス。"},
            "geometry": shapely.geometry.mapping(line)})
        print(y, name, builder, round(km), "km")
    for fid, name, via, (a, b) in FERRIES:
        y = rng.randint(a, b)
        line = shapely.LineString([N[v] for v in via])
        feats.append({"type": "Feature", "id": f"rail_{fid}", "properties": {
            "id": f"rail_{fid}", "version": 1, "name": name, "class": "ferry", "from": str(y), "to": None,
            "owners": [{"from": str(y), "to": None, "owner": "帝国", "kind": "imperial"}], "km": 0, "status": "provisional",
            "method": "estimated", "geometry_method": "estimated", "sources": ["wiki:editorial/dice-rolls-railways.md"],
            "note": "鉄道連絡船。年は幹線の開業に合わせた推定。"}, "geometry": shapely.geometry.mapping(line)})
    (GEO / "geometry" / "railways.geojson").write_text(json.dumps(
        {"type": "FeatureCollection", "license": "CC BY-SA 4.0",
         "attribution": "国土地理院 標高タイル、Natural Earth を参照して推定", "features": feats}, ensure_ascii=False, separators=(",", ":")))
    (GEO / "events" / "trunk_rolls.json").write_text(json.dumps({"seed": SEED, "segments": log}, ensure_ascii=False, indent=1))
    for y in (1875, 1889, 1895, 1900, 1905, 1910, 1914):
        print(y, sum(f["properties"]["km"] for f in feats if int(f["properties"]["from"]) <= y), "km")


if __name__ == "__main__":
    main()
