#!/usr/bin/env python3
"""1868年（廃藩置国）の基準状態の領主権を、近世村の幕末の領分から郡単位で導く（RFC 0001 第8.1節・第13節の1）。

一度だけ実行して geography/entities/*.json と geography/assignments/lordship.json の1868年の記録を作る。
以後の時系列の変化は lordship.json を直接編集して加える。再実行すると lordship.json を作り直すので、
--force を付けない限り既存のファイルがあれば止まる。

方法:
  - 近世村の領域（AID）の面積を、その領域に含まれる村に等分し、村の面積を村の領分（相給なら各領分）に等分する。
    石高はデータにないため、持分の基準は面積（basis: area）である。
  - 領分の表記は geography/entities/ryobun_map.csv で領主家に対応づける（史実の慶応3年の領主）。
  - 本世界線の差分（wiki）を当てる:
      * 旧水戸藩領（付家老中山家の領分と下野那須郡の分を含む）は那珂川家（1861年ごろ授封）。
      * 幕府領・旗本知行・交代寄合・高家の知行は帝国直轄地。ただし徳川宗家領の範囲（SOKE と東京府の範囲）では宗家。
      * 公家領・宮家領・皇室領（禁裏御料）は帝国直轄地（統治権を伴わない収益権・家禄に替える）。
      * 社寺領は統治権を所在の領主へ移す（村の他の領分に按分。社寺領だけの村は郡の最大の帰属主体へ）。
      * 京は帝国直轄。
  - 水戸徳川家の甲斐の陣屋領8万石は、八代・巨摩郡の旧御料所の面積の半分とする（MITO_KAI）。
"""
import csv
import json
import pathlib
import sys
from collections import defaultdict

import geopandas as gpd
import shapely
import pandas as pd
from shapely.geometry import shape

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
RAW = GEO / "raw"

# 徳川宗家領（wiki: 「江戸を囲む武蔵の旧御料所・旗本知行の大半、下総・相模・伊豆の江戸湾岸と物資供給の地域」）。
# 作者確定（2026年12月）：武蔵はのちの東京府の範囲（1920年の行政区域。島嶼を除く）にある村、
# ほかは下総の千葉郡、相模の鎌倉・三浦郡、伊豆の田方・君沢郡。その範囲の旧御料所・旗本知行などを宗家領とする。
SOKE = {
    "下総": {"千葉郡"},
    "相模": {"鎌倉郡", "三浦郡"},
    "伊豆": {"田方郡", "君沢郡"},
}
# 水戸徳川家の甲斐の陣屋領8万石（作者確定、2026年12月）：甲府のある山梨郡と都留郡を除き、八代・巨摩郡の旧御料所の
# 一部とする。郡ごとの石高がないため、両郡の旧御料所の面積の半分を水戸徳川家とする近似（検討案）。
MITO_KAI = {"八代郡", "巨摩郡"}
MITO_KAI_SHARE = 0.5
IMPERIAL_LABELS = {"kogi_bakuryo", "hatamoto", "kuge", "imperial_household", "miyake"}
NONHOUSE = {"kogi_bakuryo", "hatamoto", "kuge", "imperial_household", "miyake", "religious_shaji", "other", "unknown"}

WIKI_HOUSE = {
    "house_tokugawa": "people/house-tokugawa.md",
    "house_nakagawa": "people/nakagawa-ducal-house.md",
    "house_tokugawa_mito": "people/mito-tokugawa.md",
    "house_sho": "regions/ryukyu.md",
    "house_matsumae": "regions/hokkaido.md",
    "house_so": "diplomacy/tsushima-so-clan.md",
}

BASE_SOURCES = ["ext:kyudaka_v2", "wiki:institutions/kokugun-system.md", "wiki:institutions/lordship-rights.md"]


def main():
    out = GEO / "assignments" / "lordship.json"
    if out.exists() and "--force" not in sys.argv:
        sys.exit("lordship.json が既にある（作り直すときは --force）")

    rmap = {r["label"]: r for r in csv.DictReader(open(GEO / "entities" / "ryobun_map.csv"))}
    z = RAW / "mlit_n03_1920" / "N03-200101_13_GML.zip"
    tk = gpd.read_file(f"zip://{z}!N03-200101_13-g_AdministrativeBoundary.shp").set_crs(4612).to_crs(4326)
    tokyo = shapely.union_all([g for g in shapely.make_valid(tk.geometry.values) if g.centroid.y > 35.3])

    # 区域（郡・京）と AID の対応は build_geometry.py と同じ規則による。ここでは村の点が属する郡を使い、
    # 京の村は点の位置で判定する。
    dist = json.loads((GEO / "geometry" / "districts.geojson").read_text())["features"]
    dist_by_name = {(f["properties"]["province_1868"], f["properties"]["name"]): f["properties"]["id"] for f in dist}
    zone = json.loads((GEO / "geometry" / "zones.geojson").read_text())["features"]
    kyo = shape(zone[0]["geometry"])

    pt = pd.read_csv(RAW / "kyudaka_v2" / "01_Village_point_data_v2.csv", encoding="cp932", dtype=str).fillna("")
    pt = pt[pt["郡名"] != ""]
    va = pd.read_csv(RAW / "kyudaka_v2" / "04_RekihakuRecord_VID_AID.csv", encoding="cp932", dtype=str)
    vid2aid = dict(zip(va["VID"], va["AID"]))
    # AID の面積（農業集落の面積の和）
    import glob, os
    parts = []
    for z in sorted(glob.glob(str(RAW / "maff_shuraku_2015" / "*.zip"))):
        n = os.path.basename(z)[:-4]
        parts.append(gpd.read_file(f"zip://{z}!{n}/rcom.shp", columns=["KEY"]))
    sh = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), crs=parts[0].crs).to_crs(6933)
    sh["area"] = sh.geometry.area
    ka = pd.read_csv(RAW / "kyudaka_v2" / "03_KEY_AID.csv", dtype=str).drop_duplicates("KEY")
    aid_area = sh.merge(ka, on="KEY").groupby("AID")["area"].sum()
    aid_nvil = pd.Series(list(vid2aid.values())).value_counts()

    def ou_name(k):
        return {"陸中": "陸奥", "陸前": "陸奥", "岩代": "陸奥", "磐城": "陸奥", "羽前": "出羽", "羽後": "出羽"}.get(k, k)

    cols = [c for c in pt.columns if c.startswith("領分")]
    shares = defaultdict(lambda: defaultdict(float))       # unit -> holder -> area
    pending_shaji = defaultdict(float)                     # unit -> area（社寺領だけの村）
    flags = defaultdict(set)
    for _, r in pt.iterrows():
        aid = vid2aid.get(r["VID"])
        if aid is None or aid not in aid_area:
            continue
        a = aid_area[aid] / aid_nvil.get(aid, 1)
        prov = ou_name(r["国名"])
        unit = dist_by_name.get((prov, r["郡名"]))
        from shapely.geometry import Point
        if r["国名"] == "山城" and kyo.contains(Point(float(r["Longitude"]), float(r["Latitude"]))):
            unit = "zone_kyo"
        if unit is None:
            continue
        labels = [r[c] for c in cols if r[c]]
        holders = []
        for lb in labels:
            hid = rmap[lb]["house_id"] if lb in rmap else "unknown"
            if hid in ("house_tokugawa_mito", "house_nakayama"):
                # 旧水戸藩領（下野那須郡を含む）は那珂川家（那須郡の分は作者確定、2026年12月）
                hid = "house_nakagawa"; flags[unit].add("nakagawa")
                if r["国名"] != "常陸":
                    flags[unit].add("mito_nasu")
            if unit == "zone_kyo":
                hid = "imperial_direct"; flags[unit].add("kyo")
            elif hid in IMPERIAL_LABELS or (hid.startswith("house_") and rmap.get(lb, {}).get("label", "").startswith(("交代寄合", "高家"))):
                lon, lat = float(r["Longitude"]), float(r["Latitude"])
                if r["郡名"] in SOKE.get(r["国名"], ()) or (r["国名"] == "武蔵" and shapely.contains_xy(tokyo, lon, lat)):
                    hid = "house_tokugawa"; flags[unit].add("soke")
                elif r["国名"] == "甲斐" and r["郡名"] in MITO_KAI and hid == "kogi_bakuryo":
                    hid = "mito_kai"; flags[unit].add("mito_kai")
                else:
                    hid = "imperial_direct"
            elif hid == "other":
                hid = "unknown"; flags[unit].add("other")
            holders.append(hid)
        gov = [h for h in holders if h != "religious_shaji"]
        if not gov:
            pending_shaji[unit] += a
            flags[unit].add("shaji")
            continue
        if len(gov) < len(holders):
            flags[unit].add("shaji")
        for h in gov:
            if h == "mito_kai":
                shares[unit]["house_tokugawa_mito"] += a / len(gov) * MITO_KAI_SHARE
                shares[unit]["imperial_direct"] += a / len(gov) * (1 - MITO_KAI_SHARE)
            else:
                shares[unit][h] += a / len(gov)

    for unit, a in pending_shaji.items():
        top = max(shares[unit].items(), key=lambda kv: kv[1])[0] if shares[unit] else "unknown"
        shares[unit][top] += a

    # 主体
    houses = {}
    for r in rmap.values():
        hid = r["house_id"]
        if hid in NONHOUSE or hid in houses or r["label"].startswith(("交代寄合", "高家")):
            continue
        houses[hid] = {"id": hid, "kind": "house", "name": r["house_name_wiki"] or r["house_name"],
                       "han": [r["han_id"]] if r["han_id"] else [], "ryobun": [r["label"]]}
    for r in rmap.values():
        if r["house_id"] in houses and r["label"] not in houses[r["house_id"]]["ryobun"] and not r["label"].startswith(("交代寄合", "高家")):
            houses[r["house_id"]]["ryobun"].append(r["label"])
            if r["han_id"]:
                houses[r["house_id"]]["han"].append(r["han_id"])
    houses["house_tokugawa"] = {"id": "house_tokugawa", "kind": "house", "name": "徳川宗家", "han": [], "ryobun": []}
    houses["house_nakagawa"] = {"id": "house_nakagawa", "kind": "house", "name": "那珂川家", "han": [], "ryobun": []}
    houses["house_sho"] = {"id": "house_sho", "kind": "house", "name": "尚家", "han": [], "ryobun": []}
    houses["house_shimazu"]["name"] = "島津家"
    for hid, w in WIKI_HOUSE.items():
        if hid in houses:
            houses[hid]["wiki"] = w
    colors = {"house_tokugawa": "#c8a43c", "house_nakagawa": "#a33b72", "house_shimazu": "#3d6fb0", "house_sho": "#d2694a"}
    for hid, c in colors.items():
        houses[hid]["color"] = c
    houses_doc = {"description": "領主家（RFC 0001 5.3）。1867年の領主家（大名271家・徳川宗家・那珂川家・御三卿）を、近世村の領分の表記（ryobun）と藩ID（han, CODH）で対応づける。家名は wiki の表記を優先した。", "license": "CC BY-SA 4.0",
                  "entities": sorted(houses.values(), key=lambda e: e["id"])}
    (GEO / "entities" / "houses.json").write_text(json.dumps(houses_doc, ensure_ascii=False, indent=1))
    auth = {"description": "帝国の直轄・機関と、帰属を表すための特別な主体。", "license": "CC BY-SA 4.0", "entities": [
        {"id": "imperial_direct", "kind": "imperial_direct", "name": "帝国直轄地", "wiki": "institutions/kogi-tokugawa-separation.md", "color": "#7d8fa8"},
        {"id": "imperial_special", "kind": "imperial_direct", "name": "帝国特別領", "wiki": "institutions/new-territory-governance.md", "color": "#5f7f9e"},
        {"id": "imperial_mandate", "kind": "imperial_direct", "name": "委任統治地域（帝国が統治）", "wiki": "diplomacy/paris-peace-league.md", "color": "#8aa6b8"},
        {"id": "imperial_occupation", "kind": "imperial_direct", "name": "帝国軍の占領地", "color": "#a3a3c2"},
        {"id": "condominium_karafuto", "kind": "unknown", "name": "日露雑居地（国境未画定）", "wiki": "regions/karafuto.md", "color": "#d8cfa8"},
        {"id": "unknown", "kind": "unknown", "name": "未定・不明", "color": "#bdbdbd"},
    ]}
    (GEO / "entities" / "authorities.json").write_text(json.dumps(auth, ensure_ascii=False, indent=1))

    # 帰属の記録
    NOTES = {
        "soke": "宗家領の範囲（武蔵はのちの東京府の範囲、下総千葉・相模鎌倉・三浦・伊豆田方・君沢郡）の幕府領・旗本知行は徳川宗家領（作者確定）。",
        "nakagawa": "旧水戸藩領は那珂川家（1861年ごろ授封、1866年に実質的な領主権）。",
        "mito_nasu": "下野那須郡の旧水戸藩領も那珂川家（作者確定）。",
        "mito_kai": "八代・巨摩郡の旧御料所の一部は水戸徳川家の陣屋領8万石（郡は作者確定、持分は旧御料所の面積の半分とした近似）。",
        "shaji": "社寺領は統治権を所在の領主に移した（社寺は収益権のみ）。",
        "kyo": "京は国に属さない帝国直轄区域。",
        "other": "近世村データの「その他領分」は未定とした。",
    }
    recs = []
    for unit in sorted(shares):
        tot = sum(shares[unit].values())
        lst = sorted(((h, a / tot) for h, a in shares[unit].items()), key=lambda x: -x[1])
        lst = [(h, round(s, 4)) for h, s in lst if round(s, 4) > 0]
        diff = round(1 - sum(s for _, s in lst), 4)
        lst[0] = (lst[0][0], round(lst[0][1] + diff, 4))
        fl = flags[unit]
        status = "provisional" if fl & {"mito_kai"} else "confirmed"
        method = "estimated" if fl & {"soke", "shaji", "kyo", "mito_kai"} else "historical"
        srcs = list(BASE_SOURCES)
        if fl & {"soke"} or any(h == "imperial_direct" for h, _ in lst):
            srcs.append("wiki:institutions/kogi-tokugawa-separation.md")
        if "shaji" in fl:
            srcs.append("wiki:institutions/shrine-temple-fiefs.md")
        if fl & {"nakagawa", "mito_nasu"}:
            srcs.append("wiki:people/nakagawa-ducal-house.md")
        if "mito_kai" in fl:
            srcs.append("wiki:people/mito-tokugawa.md")
        if "kyo" in fl:
            srcs.append("wiki:regions/kyoto-edo.md")
        rec = {"from": "1868", "to": None,
               "lordship": [{"holder": h, "share": s, "basis": "area"} for h, s in lst],
               "status": status, "method": method, "sources": srcs}
        note = "".join(NOTES[k] for k in ("nakagawa", "mito_nasu", "mito_kai", "soke", "kyo", "shaji", "other") if k in fl)
        if note:
            rec["note"] = note
        recs.append({"territory_id": unit, "history": [rec]})

    # 周辺区域
    def one(holder, share=1):
        return [{"holder": holder, "share": share}]
    recs += [
        {"territory_id": "terr_ezochi", "history": [
            {"from": "1868", "to": "1869", "lordship": [{"holder": "imperial_direct", "share": 0.98, "basis": "area"}, {"holder": "house_matsumae", "share": 0.02, "basis": "area"}],
             "status": "provisional", "method": "estimated", "sources": ["wiki:regions/hokkaido.md", "wiki:institutions/kogi-tokugawa-separation.md"],
             "note": "松前家領（渡島南部）のほかは旧幕府直轄を帝国が承継（箱館は当初帝国直轄）。持分は面積の概算。1869年に北海道11国86郡となる。"}]},
    ]
    # 北海道の郡（1869年〜）。松前家は旧領（史実の館藩が分領支配の外で保った津軽・福島・檜山・爾志郡）を保つ。
    # ほかの郡の授封・加増・帝国直轄の割当ては未定。
    hk = json.loads((GEO / "geometry" / "districts.geojson").read_text())["features"]
    MATSUMAE_GUN = {"dist_hk_tsugaru", "dist_hk_fukushima", "dist_hk_hiyama", "dist_hk_nishi"}
    for f in sorted(hk, key=lambda f: f["properties"]["id"]):
        uid = f["properties"]["id"]
        if not uid.startswith("dist_hk_"):
            continue
        start = f["properties"]["from"]
        if start != "1869":  # 千島北部（1875年〜）
            recs.append({"territory_id": uid, "history": [{"from": start, "to": None, "lordship": one("imperial_direct"), "status": "confirmed",
                         "method": "stated", "sources": ["wiki:regions/karafuto.md", "wiki:editorial/dice-rolls-geography.md"],
                         "note": "1875年の樺太・千島交換で日本領。千島は帝国直轄（作者確定）。"}]})
            continue
        if uid in MATSUMAE_GUN:
            h = {"from": "1869", "to": None, "lordship": one("house_matsumae"), "status": "provisional", "method": "historical",
                 "sources": ["wiki:regions/hokkaido.md", "wiki:institutions/new-enfeoffment.md"],
                 "note": "松前家が既存の領主権を保つ（wiki）。郡の範囲は史実の館藩領（1869〜71年）による。"}
        else:
            h = {"from": "1869", "to": None, "lordship": one("imperial_direct"), "status": "provisional", "method": "stated",
                 "sources": ["wiki:regions/hokkaido.md", "wiki:institutions/new-enfeoffment.md"],
                 "note": "授封・加増までは帝国直轄（開拓の委託地を含む）。授封は scripts/roll_hokkaido.py の出来事で当てる。"}
        recs.append({"territory_id": uid, "history": [h]})
    recs += [
        {"territory_id": "terr_karafuto", "history": [
            {"from": "1868", "to": "1875", "lordship": one("condominium_karafuto"), "status": "confirmed", "method": "stated",
             "sources": ["wiki:regions/karafuto.md", "wiki:institutions/new-territory-governance.md"],
             "note": "日露雑居の国境未画定地。日本側は帝国直轄の国境地帯とし、領主家には開拓事業だけを委託した。島全体を日本の管轄としたのではない。"}]},
        {"territory_id": "terr_taiwan", "history": [
            {"from": "1889", "to": None, "lordship": one("imperial_special"), "status": "confirmed", "method": "stated",
             "sources": ["wiki:diplomacy/shimonoseki-treaty-1889.md", "wiki:regions/taiwan.md", "wiki:institutions/new-territory-governance.md"],
             "note": "帝国特別領（台湾統治例、文官総督と台湾評議会）。割譲の月日は未定。鎮定は1891年ごろまで（実効支配の範囲は表さない）。"}]},
        {"territory_id": "terr_nanyo", "history": [
            {"from": "1914", "to": "1920", "lordship": one("imperial_occupation"), "status": "provisional", "method": "historical",
             "sources": ["wiki:diplomacy/paris-peace-league.md", "wiki:events/world-war-one.md"],
             "note": "大戦初期に海軍が占領（検討案。史実は1914年10月）。"},
            {"from": "1920", "to": None, "lordship": one("imperial_mandate"), "status": "confirmed", "method": "dice",
             "sources": ["wiki:diplomacy/paris-peace-league.md"],
             "note": "C式委任統治。帝国が直接統治し、どの領主にも封じない。年は史実（1920年）による。"}]},
        {"territory_id": "terr_ryukyu", "history": [
            {"from": "1868", "to": "1890", "lordship": one("house_shimazu"), "status": "confirmed", "method": "stated", "sources": ["wiki:regions/ryukyu.md"],
             "note": "島津家の領主権のもとで琉球王府が内政を保つ。"},
            {"from": "1890", "to": None, "lordship": one("house_sho"), "status": "confirmed", "method": "dice",
             "sources": ["wiki:regions/ryukyu.md", "wiki:editorial/dice-rolls-geography.md"], "note": "尚家の世襲領主領（侯爵）。"}]},
        {"territory_id": "terr_amami", "history": [
            {"from": "1868", "to": None, "lordship": one("house_shimazu"), "status": "draft", "method": "stated", "sources": ["wiki:people/houses-kyushu.md"],
             "note": "島津家領。1890年の琉球分離後も島津領に残る（検討案）。"}]},
        {"territory_id": "dist_izu_islands", "history": [
            {"from": "1868", "to": None, "lordship": one("imperial_direct"), "status": "unknown", "method": "historical", "sources": ["wiki:institutions/kogi-tokugawa-separation.md"],
             "note": "伊豆諸島は wiki に記述がない。史実の幕府領（韮山代官支配）を帝国直轄地として当てた。"}]},
        {"territory_id": "terr_ogasawara", "history": [
            {"from": "1868", "to": "1876", "lordship": one("unknown"), "status": "undecided", "method": "stated", "sources": ["wiki:institutions/new-territory-governance.md"],
             "note": "旧幕府の開拓事業の承継前。"},
            {"from": "1876", "to": None, "lordship": one("imperial_direct"), "status": "confirmed", "method": "stated", "date_label": "1870年代", "date_status": "draft",
             "sources": ["wiki:institutions/new-territory-governance.md", "wiki:editorial/dice-rolls-geography.md"], "note": "旧幕府の開拓事業を公儀の資産として帝国が承継し帝国直轄。年は「1870年代」で、1876は仮置き。"}]},
    ]
    doc = {"attribute": "lordship",
           "description": "領主権の帰属の時系列（RFC 0001 5.2）。1868年の記録は scripts/derive_baseline_1868.py が近世村の幕末の領分から導いた（持分は面積比）。以後の変化はこのファイルを直接編集して加える。",
           "license": "CC BY-SA 4.0", "records": recs}
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=1))
    print(f"houses: {len(houses)}, records: {len(recs)}")


if __name__ == "__main__":
    main()
