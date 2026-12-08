#!/usr/bin/env python3
"""近世村データと農業集落境界から、国・郡・周辺区域の形状を作る（RFC 0001 第3節・第13節の1〜3）。

入力（geography/raw/、scripts/fetch_sources.py で取得）:
  - kyudaka_v2: 近世村の点データ・領域の属性データ、KEY_AID（農業集落KEY→近世村領域AID）
  - maff_shuraku_2015: 農業集落境界（形状）
  - mlit_n03_1920: 1920年の北海道の市町村界（郡名つき）。北海道の郡の割当てと千島の形状
  - geography/assignments/ou_province_split.json: 陸奥・出羽の郡の所属国の時系列

出力（geography/geometry/）:
  - districts.geojson   郡（1868年時点の郡。郡は分割しない）
  - provinces.geojson   国（陸奥・出羽は分割前と分割後を別の単位として持つ）
  - territories.geojson 国郡制の外の区域（蝦夷地〔1869年まで〕・琉球・奄美・小笠原）
  - zones.geojson       国に属さない区域・村より小さい区域（京）
  - reclamation.geojson 江戸末期の海岸線より外の陸地の塊と、その扱い（記録。ビューアは読まない）
  - lakes.geojson       湖沼（郡から除いた湖面。ビューアは水面として描く）

方法:
  - 郡の所属は、近世村の国名・郡名（史実の所属）による。データの郡IDは位置による区分で、
    飛地の村（白山麓十八ヶ村など）を含むため使わない。郡の識別子には、その郡の村で
    最も多い郡IDを小文字にして使う（dist_k17g04 など）。
  - 近世村に割り当てられていない農業集落は、北海道→蝦夷地、沖縄→琉球、鹿児島→奄美、
    東京の小笠原村→小笠原、伊豆諸島→伊豆国の附島とし、残り（埋立地・湖面など）は
    接する郡のうち境界を最も長く共有する郡に入れる。
  - 江戸末期の海岸線より外の陸地（埋立地・干拓地）は郡から除き、史実の主な干拓・築港の場所だけをその年から
    郡の新しい版として加える（scripts/reclamation.py。記録は reclamation.geojson）。
  - 湖沼は郡から除く：江戸末期の湖沼（CODH。八郎潟・巨椋池・印旛沼などの干拓前の湖面を含む）と、農業集落の
    非認定地域（999）のうち湖沼の名前のもの（琵琶湖・霞ヶ浦など）。もともと集落の形状のない湖（猪苗代湖など）は穴のまま。
    1868〜1940年に干拓の記録がある湖沼は7つ・約17km²（中田沼1912年・広淵沼1928年など）と小さいため、すべて湖のまま扱う（巨椋池は1941年）。
  - 形状は TopoJSON の位相を保ったまま簡略化し、国は簡略化した郡を融合して作る。
    隣り合う郡・国の境界は同じ線を共有する。

使い方: python scripts/build_geometry.py
"""
import glob
import json
import os
import pathlib
import sys

import geopandas as gpd
import pandas as pd
import shapely
import topojson as tp

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import reclamation as REC  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "geography" / "raw"
OUT = ROOT / "geography" / "geometry"
SIMPLIFY = 0.0005  # 度（約50m）。位相を保った簡略化の許容誤差
PREC = 5           # 座標の小数点以下の桁数（約1m）

# 国名 → 識別子。陸奥・出羽の分割前は prov_mutsu_undivided / prov_dewa。
PROV_ID = {
    "陸奥": "prov_mutsu", "陸中": "prov_rikuchu", "陸前": "prov_rikuzen", "岩代": "prov_iwashiro",
    "磐城": "prov_iwaki", "羽前": "prov_uzen", "羽後": "prov_ugo",
    "常陸": "prov_hitachi", "上総": "prov_kazusa", "下総": "prov_shimousa", "安房": "prov_awa_boso",
    "上野": "prov_kozuke", "下野": "prov_shimotsuke", "武蔵": "prov_musashi", "相模": "prov_sagami",
    "伊豆": "prov_izu", "佐渡": "prov_sado", "越後": "prov_echigo", "越中": "prov_etchu",
    "能登": "prov_noto", "加賀": "prov_kaga", "越前": "prov_echizen", "甲斐": "prov_kai",
    "信濃": "prov_shinano", "飛騨": "prov_hida", "駿河": "prov_suruga", "遠江": "prov_totomi",
    "三河": "prov_mikawa", "尾張": "prov_owari", "美濃": "prov_mino", "伊勢": "prov_ise",
    "志摩": "prov_shima", "伊賀": "prov_iga", "若狭": "prov_wakasa", "近江": "prov_omi",
    "山城": "prov_yamashiro", "大和": "prov_yamato", "紀伊": "prov_kii", "河内": "prov_kawachi",
    "摂津": "prov_settsu", "和泉": "prov_izumi", "播磨": "prov_harima", "備前": "prov_bizen",
    "備中": "prov_bitchu", "備後": "prov_bingo", "美作": "prov_mimasaka", "安芸": "prov_aki",
    "丹波": "prov_tamba", "丹後": "prov_tango", "但馬": "prov_tajima", "因幡": "prov_inaba",
    "伯耆": "prov_hoki", "出雲": "prov_izumo", "隠岐": "prov_oki", "石見": "prov_iwami",
    "周防": "prov_suo", "長門": "prov_nagato", "淡路": "prov_awaji", "阿波": "prov_awa",
    "讃岐": "prov_sanuki", "伊予": "prov_iyo", "土佐": "prov_tosa", "豊前": "prov_buzen",
    "豊後": "prov_bungo", "壱岐": "prov_iki", "対馬": "prov_tsushima", "筑前": "prov_chikuzen",
    "筑後": "prov_chikugo", "肥前": "prov_hizen", "肥後": "prov_higo", "日向": "prov_hyuga",
    "大隅": "prov_osumi", "薩摩": "prov_satsuma",
}
OU_HIST = {"陸奥": "陸奥", "陸中": "陸奥", "陸前": "陸奥", "岩代": "陸奥", "磐城": "陸奥", "羽前": "出羽", "羽後": "出羽"}

TERRITORIES = {
    "terr_ezochi": "蝦夷地",
    "terr_ryukyu": "琉球",
    "terr_amami": "奄美（道之島）",
    "terr_ogasawara": "小笠原諸島",
}
IZU_ISLANDS = ("dist_izu_islands", "伊豆国附島（伊豆諸島）")

# 北海道11国86郡（1869年。wiki: regions/hokkaido.md）。国 → [(郡名, 識別子の語)]。
# 1920年の行政区域（国土数値情報 N03）の郡名から組み直す。1920年までの変更（網尻→網走 1881、津軽・福島→松前 1881、
# 当縁の廃止 1906）は村単位で戻す。振別郡（1923年に択捉郡へ）は1920年のデータで択捉郡に含まれるため分けない。
# 得撫・新知・占守（1876年に千島国へ）は形状の素材がないため置かない。
HOKKAIDO = {
    "渡島": [("亀田郡", "kameda"), ("茅部郡", "kayabe"), ("上磯郡", "kamiiso"), ("福島郡", "fukushima"), ("津軽郡", "tsugaru"), ("檜山郡", "hiyama"), ("爾志郡", "nishi")],
    "後志": [("久遠郡", "kudo"), ("奥尻郡", "okushiri"), ("太櫓郡", "futoro"), ("瀬棚郡", "setana"), ("島牧郡", "shimamaki"), ("寿都郡", "suttsu"), ("歌棄郡", "utasutsu"), ("磯谷郡", "isoya"), ("岩内郡", "iwanai"), ("古宇郡", "furuu"), ("積丹郡", "shakotan"), ("美国郡", "bikuni"), ("古平郡", "furubira"), ("余市郡", "yoichi"), ("忍路郡", "oshoro"), ("高島郡", "takashima"), ("小樽郡", "otaru")],
    "石狩": [("石狩郡", "ishikari"), ("札幌郡", "sapporo"), ("夕張郡", "yubari"), ("樺戸郡", "kabato"), ("空知郡", "sorachi"), ("上川郡", "kamikawa_ishikari"), ("厚田郡", "atsuta"), ("浜益郡", "hamamasu"), ("雨竜郡", "uryu")],
    "天塩": [("増毛郡", "mashike"), ("留萌郡", "rumoi"), ("苫前郡", "tomamae"), ("天塩郡", "teshio"), ("中川郡", "nakagawa_teshio"), ("上川郡", "kamikawa_teshio")],
    "北見": [("宗谷郡", "soya"), ("利尻郡", "rishiri"), ("礼文郡", "rebun"), ("枝幸郡", "esashi_kitami"), ("紋別郡", "monbetsu"), ("常呂郡", "tokoro"), ("網走郡", "abashiri"), ("斜里郡", "shari")],
    "胆振": [("山越郡", "yamakoshi"), ("虻田郡", "abuta"), ("有珠郡", "usu"), ("室蘭郡", "muroran"), ("幌別郡", "horobetsu"), ("白老郡", "shiraoi"), ("勇払郡", "yufutsu"), ("千歳郡", "chitose")],
    "日高": [("沙流郡", "saru"), ("新冠郡", "niikappu"), ("静内郡", "shizunai"), ("三石郡", "mitsuishi"), ("浦河郡", "urakawa"), ("様似郡", "samani"), ("幌泉郡", "horoizumi")],
    "十勝": [("広尾郡", "hiroo"), ("当縁郡", "toberi"), ("上川郡", "kamikawa_tokachi"), ("中川郡", "nakagawa_tokachi"), ("河西郡", "kasai"), ("河東郡", "kato"), ("十勝郡", "tokachi")],
    "釧路": [("白糠郡", "shiranuka"), ("足寄郡", "ashoro"), ("釧路郡", "kushiro"), ("阿寒郡", "akan"), ("網尻郡", "amishiri"), ("川上郡", "kawakami"), ("厚岸郡", "akkeshi")],
    "根室": [("花咲郡", "hanasaki"), ("根室郡", "nemuro"), ("野付郡", "notsuke"), ("標津郡", "shibetsu"), ("目梨郡", "menashi")],
    "千島": [("国後郡", "kunashiri"), ("択捉郡", "etorofu"), ("紗那郡", "shana"), ("蘂取郡", "shibetoro"), ("色丹郡", "shikotan")],
}
HK_PROV_ID = {"渡島": "prov_oshima", "後志": "prov_shiribeshi", "石狩": "prov_ishikari", "天塩": "prov_teshio", "北見": "prov_kitami",
              "胆振": "prov_iburi", "日高": "prov_hidaka", "十勝": "prov_tokachi", "釧路": "prov_kushiro", "根室": "prov_nemuro", "千島": "prov_chishima"}
HK_FROM = "1869"
HK_CITY = {"札幌区": "札幌郡", "小樽区": "小樽郡", "函館区": "亀田郡", "室蘭区": "室蘭郡", "旭川区": "上川郡"}
HK_VILLAGE = {  # 1920年の郡から1869年の郡へ戻す村
    ("網走郡", "美幌村"): "網尻郡", ("網走郡", "津別村"): "網尻郡",
    ("松前郡", "福島村"): "福島郡", ("松前郡", "吉岡村"): "福島郡",
    ("広尾郡", "大樹村"): "当縁郡",
}
HK_TESHIO_KAMIKAWA = {"上士別村", "剣淵村", "名寄町", "和寒村", "士別町", "多寄村", "風連村"}
HK_TESHIO_NAKAGAWA = {"下名寄村", "中川村", "常盤村"}
HK_KURILS = {"国後郡", "択捉郡", "紗那郡", "蘂取郡", "色丹郡"}

# 海外の区域と千島北部（Natural Earth 1:10m の国の形状から島を選ぶ）
NE_ZIP = RAW / "natural_earth_10m" / "ne_10m_admin_0_countries.zip"
KURIL_NORTH = [  # 1875年の樺太・千島交換で千島国に入る（1876年に郡を置く）。緯度で郡を分ける近似
    ("dist_hk_uruppu", "得撫郡", 45.0, 46.3), ("dist_hk_shimushiru", "新知郡", 46.3, 48.5), ("dist_hk_shumushu", "占守郡", 48.5, 51.0)]
KURIL_FROM = "1875"
OVERSEAS = {
    "terr_karafuto": {"name": "樺太", "from": "1868", "to": "1875", "successors": [],
                      "note": "日露雑居の国境未画定地で、日本側は帝国直轄の国境地帯とした（wiki: regions/karafuto.md）。形状は島全体。1875年の樺太・千島交換条約でロシア領となる。",
                      "sources": ["ext:natural_earth_10m", "wiki:regions/karafuto.md"]},
    "terr_taiwan": {"name": "台湾・澎湖", "from": "1889", "to": None,
                    "note": "1889年の下関条約で割譲され帝国特別領となる（月日は未定）。金門・馬祖は含まない。",
                    "sources": ["ext:natural_earth_10m", "wiki:diplomacy/shimonoseki-treaty-1889.md", "wiki:regions/taiwan.md"]},
    "terr_nanyo": {"name": "南洋諸島", "from": "1914", "to": None,
                   "note": "赤道以北の旧ドイツ領（マリアナ〔グアムを除く〕・カロリン・パラオ・マーシャル）。1914年に海軍が占領し、1920年に委任統治。形状は現代の国境で、小さな島は欠ける。",
                   "sources": ["ext:natural_earth_10m", "wiki:diplomacy/paris-peace-league.md"]},
}


def overseas_geoms():
    """Natural Earth から、千島北部の3郡と海外の区域の形状を作る。"""
    ne = gpd.read_file(f"zip://{NE_ZIP}")
    parts = lambda name: list(getattr(ne[ne.NAME == name].geometry.iloc[0], "geoms", [ne[ne.NAME == name].geometry.iloc[0]]))  # noqa: E731
    ru = parts("Russia")
    out = {}
    for uid, _, lo, hi in KURIL_NORTH:
        ps = [p for p in ru if 149.0 < p.representative_point().x < 157.0 and lo <= p.representative_point().y < hi and p.area < 1]
        out[uid] = shapely.union_all(ps)
    out["terr_karafuto"] = shapely.union_all([p for p in ru if 141.0 < p.representative_point().x < 145.5 and 45.8 < p.representative_point().y < 54.5])
    out["terr_taiwan"] = shapely.union_all([p for p in parts("Taiwan") if p.representative_point().x > 119.0])
    out["terr_nanyo"] = shapely.union_all([g for n in ("Palau", "Micronesia", "Marshall Is.", "N. Mariana Is.") for g in parts(n)])
    return {k: shapely.set_precision(shapely.make_valid(v.simplify(SIMPLIFY, preserve_topology=True)), 10 ** -PREC) for k, v in out.items()}


def hokkaido_n03():
    """1920年の北海道の市町村界に、1869年の郡の識別子と国名を付ける。"""
    g = n03_1920("01")
    ids, prov = {}, {}
    for pname, lst in HOKKAIDO.items():
        for gun, key in lst:
            ids[(pname, gun)] = "dist_hk_" + key
    out_id, out_prov = [], []
    for _, r in g.iterrows():
        vil = r["N03_004"]
        gun = HK_CITY[vil] if pd.isna(r["N03_003"]) else r["N03_003"]
        gun = HK_VILLAGE.get((gun, vil), "津軽郡" if gun == "松前郡" else gun)
        if gun == "上川郡":
            pn = "天塩" if vil in HK_TESHIO_KAMIKAWA else ("十勝" if r["N03_002"] == "河西支庁" else "石狩")
        elif gun == "中川郡":
            pn = "天塩" if vil in HK_TESHIO_NAKAGAWA else "十勝"
        else:
            pn = next(p for p, lst in HOKKAIDO.items() if gun in {x for x, _ in lst})
        out_id.append(ids[(pn, gun)])
        out_prov.append(pn)
    g["unit"], g["hk_prov"] = out_id, out_prov
    names = {v: k for k, v in ids.items()}
    return g[["unit", "hk_prov", "N03_003", "geometry"]], names


# 京：旧洛中と、その周辺の山城国愛宕・葛野・紀伊郡の一部（wiki: regions/kyoto-edo.md n4・n5）。
# 範囲は1918年に愛宕・葛野・紀伊郡の一部を編入した後の京都市域（1920年の行政区域）とする（作者確定、2026年12月）。
KYO = {"id": "zone_kyo", "name": "京"}


def n03_1920(pref):
    z = RAW / "mlit_n03_1920" / f"N03-200101_{pref}_GML.zip"
    g = gpd.read_file(f"zip://{z}!N03-200101_{pref}-g_AdministrativeBoundary.shp").set_crs(4612).to_crs(4326)
    g["geometry"] = shapely.make_valid(g.geometry.values)
    return g


def kyoto_city_1920():
    g = n03_1920("26")
    return shapely.union_all(g[g["N03_003"] == "京都市"].geometry.values)


def poly_only(g):
    """面の部分だけを残す（make_valid・set_precision で線や点がまじることがある）。"""
    ps = [q for x in shapely.get_parts(g) if x.geom_type in ("Polygon", "MultiPolygon") for q in shapely.get_parts(x) if not q.is_empty]
    out = shapely.make_valid(shapely.union_all(ps))
    if out.geom_type == "GeometryCollection":  # 和をとって再び線がまじったとき
        return poly_only(out)
    return out


def read_shuraku() -> gpd.GeoDataFrame:
    parts = []
    for z in sorted(glob.glob(str(RAW / "maff_shuraku_2015" / "*.zip"))):
        n = os.path.basename(z)[:-4]
        parts.append(gpd.read_file(f"zip://{z}!{n}/rcom.shp", columns=["KEY", "PREF", "KCITY_NAME", "RCOM_NAME"]))
    g = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), crs=parts[0].crs).to_crs(4326)
    g["geometry"] = shapely.make_valid(g.geometry.values)
    return g


def district_table():
    """(国名, 郡名) → 郡の識別子。AID → (国名, 郡名)。"""
    pt = pd.read_csv(RAW / "kyudaka_v2" / "01_Village_point_data_v2.csv", encoding="cp932", dtype=str).fillna("")
    pt = pt[pt["郡名"] != ""]
    canon = pt.groupby(["国名", "郡名"])["郡ID"].agg(lambda s: s.value_counts().index[0])
    ids = "dist_" + canon.str.lower()
    assert ids.is_unique, "郡の識別子が重複する"
    pf = pd.read_csv(RAW / "kyudaka_v2" / "02_Village_polygon_field_v2.csv", encoding="cp932", dtype=str).fillna("")
    pf = pf[pf["郡名"] != ""]
    aid = pf.set_index("AID")[["国名", "郡名"]]
    return ids, aid


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ids, aid = district_table()
    ka = pd.read_csv(RAW / "kyudaka_v2" / "03_KEY_AID.csv", dtype=str).drop_duplicates("KEY")
    g = read_shuraku().merge(ka, on="KEY", how="left")
    g = g.join(aid, on="AID")
    g["unit"] = [ids.get((k, d)) if isinstance(k, str) else None for k, d in zip(g["国名"], g["郡名"])]

    # 京（村の領域の代表点が矩形に入る、山城国愛宕・葛野・紀伊郡の村）
    rp = g.geometry.representative_point()
    kc = kyoto_city_1920()
    kyo = (g["PREF"] == "26") & ((g["国名"] == "山城") | g["国名"].isna()) & shapely.contains_xy(kc, rp.x.values, rp.y.values)
    g.loc[kyo, "unit"] = KYO["id"]

    # 近世村に割り当てられていない集落
    c = g.geometry.representative_point()
    un = g["unit"].isna()
    # 北海道：集落の代表点が入る1920年の市町村の郡（1869年の郡に組み直したもの）。千島は集落データにないので市町村界を足す
    hk, hk_names = hokkaido_n03()
    hk01 = g[un & (g.PREF == "01")]
    j = gpd.sjoin(gpd.GeoDataFrame(geometry=hk01.geometry.representative_point(), crs=4326), hk[["unit", "geometry"]], predicate="within")
    j = j[~j.index.duplicated()]
    g.loc[j.index, "unit"] = j["unit"]
    miss = g[un & (g.PREF == "01") & g["unit"].isna()]
    if not miss.empty:
        nn = gpd.sjoin_nearest(miss[["geometry"]].to_crs(6680), hk[["unit", "geometry"]].to_crs(6680))
        nn = nn[~nn.index.duplicated()]
        g.loc[nn.index, "unit"] = nn["unit"]
    kur = hk[hk["N03_003"].isin(HK_KURILS)][["unit", "geometry"]]
    g = pd.concat([g, gpd.GeoDataFrame(kur, crs=4326)], ignore_index=True)
    g.loc[un & (g.PREF == "47"), "unit"] = "terr_ryukyu"
    g.loc[un & (g.PREF == "46") & (c.y < 29.0), "unit"] = "terr_amami"
    g.loc[un & (g.PREF == "13") & (g.KCITY_NAME == "小笠原村"), "unit"] = "terr_ogasawara"
    g.loc[un & (g.PREF == "13") & g["unit"].isna() & (c.y < 34.9), "unit"] = IZU_ISLANDS[0]

    # 湖面：近世村に割り当てられていない非認定地域（999）のうち湖沼の名前のもの。郡に入れず、湖として残す
    is_lake = g["unit"].isna() & g["KEY"].astype(str).str.endswith("999") & g["RCOM_NAME"].fillna("").str.contains(REC.LAKE_NAME)
    lake999 = g[is_lake][["RCOM_NAME", "geometry"]]
    g = g[~is_lake].copy()

    # 残りは接する郡へ（境界を最も長く共有する郡、なければ最も近い郡）
    for _ in range(10):
        rest = g[g["unit"].isna()]
        if rest.empty:
            break
        known = g[g["unit"].notna() & g["unit"].str.startswith("dist_")]
        sidx = known.sindex
        changed = 0
        for i, geom in rest.geometry.items():
            cand = sidx.query(geom, predicate="intersects")
            best, blen = None, 0.0
            for j in cand:
                L = geom.boundary.intersection(known.geometry.iloc[j].boundary).length
                if L > blen:
                    best, blen = known["unit"].iloc[j], L
            if best:
                g.at[i, "unit"] = best
                changed += 1
        if changed == 0:
            break
    rest = g[g["unit"].isna()]
    if not rest.empty:
        known = g[g["unit"].notna() & g["unit"].str.startswith("dist_")]
        near = gpd.sjoin_nearest(rest[["geometry"]].to_crs(6677), known[["unit", "geometry"]].to_crs(6677))
        near = near[~near.index.duplicated()]
        g.loc[near.index, "unit"] = near["unit"]
    assert g["unit"].notna().all()

    units = g.dissolve(by="unit")[["geometry"]].reset_index()
    units["geometry"] = shapely.make_valid(units.geometry.values)

    # 湖沼（江戸末期の湖沼 CODH と、農業集落の非認定地域の湖面）を除く
    elakes = REC.edo_lakes()
    lake_u = shapely.union_all([g for _, g in elakes] + list(lake999.geometry.values))
    units["geometry"] = [shapely.make_valid(g.difference(lake_u)) for g in units.geometry]
    units = units[~units.geometry.is_empty].reset_index(drop=True)

    # 江戸末期の海岸線より外の陸地を除き、年の分かる塊は別の単位として簡略化に加える
    recl = REC.find(units, skip={KYO["id"]})
    cut = {}
    for o in recl:
        cut.setdefault(o[0], []).append(o[5])
    units["geometry"] = [shapely.make_valid(g.difference(shapely.union_all(cut[u]))) if u in cut else g
                         for u, g in zip(units["unit"], units.geometry)]
    dated = [(f"recl_{i:03d}", o) for i, o in enumerate(o for o in recl if o[1] == "dated" and o[0].startswith("dist_"))]
    if dated:
        units = pd.concat([units, gpd.GeoDataFrame({"unit": [k for k, _ in dated]}, geometry=[o[5] for _, o in dated], crs=4326)],
                          ignore_index=True)

    # 位相を保った簡略化
    topo = tp.Topology(units, prequantize=False, toposimplify=SIMPLIFY, topology=True)
    simp = topo.to_gdf()
    simp["geometry"] = shapely.set_precision(shapely.make_valid(simp.geometry.values), 10 ** -PREC)
    simp = simp.set_crs(4326, allow_override=True)
    geom = {u: poly_only(g) for u, g in zip(simp["unit"], simp.geometry)}
    # 簡略化で除いた塊の縁に残る切れ端を除く
    geom = REC.drop_fragments(geom, recl, skip={k for k, _ in dated})
    # 郡の版：埋立地・干拓地を年ごとに加える。{郡: [(年, 名前, 形状)]}
    adds = {}
    for k, o in dated:
        adds.setdefault(o[0], []).append((str(o[2]), o[3], geom.pop(k)))

    def versions(uid, first):
        """[(from, to, 形状, 注記)]。最初の版は江戸末期の海岸線まで。"""
        gm, note = geom[uid], ""
        out = [(first, None, gm, "")]
        for y in sorted({a[0] for a in adds.get(uid, [])}):
            gm = poly_only(shapely.set_precision(shapely.union_all([gm] + [a[2] for a in adds[uid] if a[0] == y]), 10 ** -PREC))
            note += f"{y}年から{'・'.join(a[1] for a in adds[uid] if a[0] == y)}の埋立地・干拓地を加える。"
            out[-1] = out[-1][:1] + (y,) + out[-1][2:]
            out.append((y, None, gm, note))
        return out
    ov = overseas_geoms()
    geom.update(ov)
    for uid, name, _, _ in KURIL_NORTH:
        hk_names[uid] = ("千島", name)

    # 郡の属性
    names = {v: k for k, v in ids.items()}
    ou = json.loads((ROOT / "geography" / "assignments" / "ou_province_split.json").read_text())
    ou_split = {d["district_name"]: d["history"] for d in ou["records"]}

    dist_feats, members = [], {}
    for uid, gm in geom.items():
        if not uid.startswith("dist_"):
            continue
        if uid.startswith("dist_hk_"):
            pname, dist_name = hk_names[uid]
            assert uid not in adds, uid
            members.setdefault(HK_PROV_ID[pname], []).append([(None, None, gm, "")])
            dist_feats.append({
                "type": "Feature", "id": uid,
                "properties": {
                    "id": uid, "version": 1, "name": dist_name, "province_1868": pname,
                    "from": KURIL_FROM if uid in {k for k, *_ in KURIL_NORTH} else HK_FROM, "to": None,
                    "predecessors": [] if uid in {k for k, *_ in KURIL_NORTH} else ["terr_ezochi"], "status": "confirmed", "method": "historical", "geometry_method": "estimated",
                    "sources": ["ext:natural_earth_10m", "wiki:regions/karafuto.md"] if uid in {k for k, *_ in KURIL_NORTH} else ["ext:mlit_n03_1920", "ext:maff_shuraku_2015", "wiki:regions/hokkaido.md"],
                    "note": "1869年の北海道の郡。1920年の市町村界の郡を、網尻・福島・当縁などの村を戻して組み直し、農業集落境界に当てた近似。"
                            + ("振別郡（1923年に択捉郡に編入）を含む。" if uid == "dist_hk_etorofu" else "")
                            + ("1869年は根室国花咲郡の一部で、1885年に色丹郡として千島国へ（ここでは千島国として扱う）。" if uid == "dist_hk_shikotan" else "")
                            + ("1875年の樺太・千島交換で日本領となり千島国に入る（郡の設置は1876年）。形状は Natural Earth の島を緯度で郡に分けた近似。" if uid in {k for k, *_ in KURIL_NORTH} else ""),
                },
                "geometry": shapely.geometry.mapping(gm),
            })
            continue
        if uid == IZU_ISLANDS[0]:
            prov_name, dist_name = "伊豆", "附島"
        else:
            prov_name, dist_name = names[uid]
        hist = OU_HIST.get(prov_name)
        vl = versions(uid, "1868")
        if hist:
            # 陸奥・出羽：1868年は分割前の国、分割後は ou_province_split の国
            members.setdefault("prov_mutsu_undivided" if hist == "陸奥" else "prov_dewa", []).append(vl)
            after = [h for h in ou_split.get(dist_name, []) if h["to"] is None]
            assert after, f"陸奥・出羽の郡の割当てがない: {dist_name}"
            members.setdefault(after[0]["province"], []).append(vl)
        else:
            members.setdefault(PROV_ID[prov_name], []).append(vl)
        for ver, (vf, vt, vg, vnote) in enumerate(vl, 1):
          dist_feats.append({
            "type": "Feature", "id": uid,
            "properties": {
                "id": uid, "version": ver, "name": dist_name, "province_1868": "陸奥" if hist == "陸奥" else ("出羽" if hist == "出羽" else prov_name),
                "from": vf, "to": vt,
                "status": "confirmed" if uid != IZU_ISLANDS[0] else "provisional",
                "method": "historical",
                "geometry_method": "estimated",
                "sources": ["ext:kyudaka_v2", "ext:maff_shuraku_2015"] + (["ext:codh_edo_coast"] if uid in cut else []),
                "note": "近世村の領域（農業集落境界の結合）を郡ごとに融合した近似。" + ("伊豆諸島は郡に属さない附島として仮に伊豆国の単位とした。" if uid == IZU_ISLANDS[0] else "")
                        + ("海岸線は江戸末期のもの（それより外の埋立地・干拓地を除く）。" if uid in cut else "") + vnote,
            },
            "geometry": shapely.geometry.mapping(vg),
          })

    # 国（簡略化済みの郡を融合する）
    split_from = "1878"
    prov_feats = []
    rev = {v: k for k, v in PROV_ID.items()} | {v: k for k, v in HK_PROV_ID.items()}
    north = [geom[k] for k, *_ in KURIL_NORTH]
    for pid, vls in sorted(members.items()):
        if pid == "prov_chishima":  # 千島国は1875年に北部を加えて版を改める
            gms = [vl[0][2] for vl in vls if not any(vl[0][2].equals(n) for n in north)]
            south = poly_only(shapely.set_precision(shapely.union_all(gms), 10 ** -PREC))
            whole = poly_only(shapely.set_precision(shapely.union_all(gms + north), 10 ** -PREC))
            base = {"id": pid, "name": "千島", "status": "confirmed", "method": "historical", "geometry_method": "estimated",
                    "sources": ["ext:mlit_n03_1920", "ext:natural_earth_10m", "wiki:regions/hokkaido.md", "wiki:regions/karafuto.md"]}
            prov_feats.append({"type": "Feature", "id": pid, "properties": dict(base, version=1, **{"from": HK_FROM, "to": KURIL_FROM},
                               predecessors=["terr_ezochi"], note="1869年の千島国（国後・択捉・振別・紗那・蘂取。色丹は1885年編入だがここでは含む）。"),
                               "geometry": shapely.geometry.mapping(south)})
            prov_feats.append({"type": "Feature", "id": pid, "properties": dict(base, version=2, **{"from": KURIL_FROM, "to": None},
                               note="1875年の樺太・千島交換で得撫・新知・占守を加えた千島国。"), "geometry": shapely.geometry.mapping(whole)})
            continue
        props = {"id": pid, "version": 1, "status": "confirmed", "method": "historical",
                 "geometry_method": "estimated", "sources": ["ext:kyudaka_v2", "ext:maff_shuraku_2015", "wiki:institutions/kokugun-system.md"]}
        if pid in ("prov_mutsu_undivided", "prov_dewa"):
            props.update(name="陸奥" if pid == "prov_mutsu_undivided" else "出羽", **{"from": "1868", "to": split_from},
                         successors=[PROV_ID[k] for k, v in OU_HIST.items() if (v == "陸奥") == (pid == "prov_mutsu_undivided")],
                         note="1878年に分割（作者確定。郡区町村編制例と同じ機会）。")
        elif rev[pid] in OU_HIST:
            props.update(name=rev[pid], **{"from": split_from, "to": None},
                         predecessors=["prov_mutsu_undivided" if OU_HIST[rev[pid]] == "陸奥" else "prov_dewa"],
                         method="stated", note="本世界線の分割（郡ごとの割当て）。史実の分割とは境が異なる。")
        elif rev[pid] in HK_PROV_ID:
            props.update(name=rev[pid], **{"from": HK_FROM, "to": None}, predecessors=["terr_ezochi"],
                         sources=["ext:mlit_n03_1920", "ext:maff_shuraku_2015", "wiki:regions/hokkaido.md"],
                         note="1869年の北海道11国の一つ。" + ("得撫・新知・占守郡（1876年〜）は形状がないため含まない。" if pid == "prov_chishima" else ""))
        else:
            props.update(name=rev[pid], **{"from": "1868", "to": None})
        # 郡の版（埋立地・干拓地の追加）に合わせて国の版を分ける
        pf, pt = props["from"], props["to"]
        cuts = sorted({v[0] for vl in vls for v in vl[1:] if v[0] > pf and (pt is None or v[0] < pt)})
        bounds = [pf] + cuts + [pt]
        for ver, (a, b) in enumerate(zip(bounds[:-1], bounds[1:]), 1):
            live = [next(v[2] for v in reversed(vl) if v[0] is None or v[0] <= a) for vl in vls]
            gm = poly_only(shapely.set_precision(shapely.union_all(live), 10 ** -PREC))
            pr = dict(props, version=ver, **{"from": a, "to": b})
            if ver > 1:
                pr["note"] = (props.get("note") or "") + f"{a}年から郡に埋立地・干拓地を加えた形状。"
            prov_feats.append({"type": "Feature", "id": pid, "properties": pr, "geometry": shapely.geometry.mapping(gm)})

    terr_feats = []
    geom["terr_ezochi"] = poly_only(shapely.set_precision(shapely.union_all([gm for u, gm in geom.items() if u.startswith("dist_hk_")]), 10 ** -PREC))
    for tid, name in TERRITORIES.items():
        if tid == "terr_ezochi":
            terr_feats.append({"type": "Feature", "id": tid, "properties": {
                "id": tid, "version": 1, "name": name, "from": "1868", "to": HK_FROM,
                "successors": [HK_PROV_ID[p] for p in HOKKAIDO], "status": "confirmed", "method": "historical", "geometry_method": "estimated",
                "sources": ["ext:mlit_n03_1920", "ext:maff_shuraku_2015", "wiki:regions/hokkaido.md"],
                "note": "1869年に北海道11国86郡となる。形状は北海道の郡を融合したもの（樺太と得撫島以北を含まない）。",
            }, "geometry": shapely.geometry.mapping(geom[tid])})
            continue
        terr_feats.append({"type": "Feature", "id": tid, "properties": {
            "id": tid, "version": 1, "name": name, "from": "1868", "to": None,
            "status": "confirmed", "method": "historical", "geometry_method": "estimated",
            "sources": ["ext:maff_shuraku_2015"],
            "note": "現代の農業集落境界（北海道・沖縄・奄美・小笠原）を融合した近似。区域の内部の区分は後で定める。",
        }, "geometry": shapely.geometry.mapping(geom[tid])})

    for tid, o in OVERSEAS.items():
        props = {"id": tid, "version": 1, "name": o["name"], "from": o["from"], "to": o["to"], "status": "confirmed",
                 "method": "historical", "geometry_method": "estimated", "sources": o["sources"], "note": o["note"]}
        terr_feats.append({"type": "Feature", "id": tid, "properties": props, "geometry": shapely.geometry.mapping(geom[tid])})

    zone_feats = [{"type": "Feature", "id": KYO["id"], "properties": {
        "id": KYO["id"], "version": 1, "name": KYO["name"], "from": "1868", "to": None,
        "status": "confirmed", "method": "stated", "geometry_method": "estimated",
        "sources": ["wiki:regions/kyoto-edo.md", "ext:mlit_n03_1920", "ext:maff_shuraku_2015"],
        "note": "国郡制のどの国にも属さない帝国直轄区域（京職）。区域は旧洛中と愛宕・葛野・紀伊郡の一部で、1918年の編入後の京都市域（1920年）とした（作者確定）。農業集落の代表点で判定した近似。1868年の設置年は検討案。",
    }, "geometry": shapely.geometry.mapping(geom[KYO["id"]])}]

    recl_feats = [{"type": "Feature", "id": f"recl_{i:04d}", "properties": {
        "id": f"recl_{i:04d}", "district": uid, "kind": kind, "from": str(y) if y else None, "name": nm, "km2": km2, "note": note},
        "geometry": shapely.geometry.mapping(shapely.set_precision(g.simplify(SIMPLIFY, preserve_topology=True), 10 ** -PREC))}
        for i, (uid, kind, y, nm, note, g, km2) in enumerate(sorted(recl, key=lambda o: (o[0], -o[6])), 1)]

    lake_items = [(n, g, "ext:codh_edo_lake") for n, g in elakes] + \
        [(n.replace("（非認定）", "").replace("(非認定)", ""), g, "ext:maff_shuraku_2015") for n, g in zip(lake999["RCOM_NAME"], lake999.geometry)]
    lake_feats = []
    for i, (n, gm, src) in enumerate(lake_items, 1):
        gm = shapely.set_precision(shapely.make_valid(gm.simplify(SIMPLIFY, preserve_topology=True)), 10 ** -PREC)
        if gm.is_empty:
            continue
        lake_feats.append({"type": "Feature", "id": f"lake_{i:04d}", "properties": {
            "id": f"lake_{i:04d}", "name": n, "from": "1868", "to": None, "sources": [src],
            "note": "江戸末期の湖沼（干拓前の湖面）。1940年まで湖として扱う。" if src == "ext:codh_edo_lake" else "農業集落の非認定地域の湖面。"},
            "geometry": shapely.geometry.mapping(gm)})

    def dump(name, feats):
        fc = {"type": "FeatureCollection", "license": "CC BY-SA 4.0",
              "attribution": "「幕末期近世村領域データ」（本田謙一）、農林水産省「農業集落境界データ（2015年）」、国土交通省「国土数値情報（行政区域データ）」、Natural Earth を加工",
              "features": sorted(feats, key=lambda f: f["id"])}
        s = json.dumps(fc, ensure_ascii=False, separators=(",", ":"))
        (OUT / name).write_text(s)
        print(f"{name}: {len(feats)} features, {len(s)/1e6:.1f} MB")

    dump("districts.geojson", dist_feats)
    dump("provinces.geojson", prov_feats)
    dump("territories.geojson", terr_feats)
    dump("zones.geojson", zone_feats)
    dump("reclamation.geojson", recl_feats)
    dump("lakes.geojson", lake_feats)
    k = {}
    for o in recl:
        k.setdefault(o[1], [0, 0.0])
        k[o[1]][0] += 1
        k[o[1]][1] += o[6]
    print("江戸末期の海岸線より外：", {a: (b[0], round(b[1])) for a, b in k.items()})


if __name__ == "__main__":
    main()
