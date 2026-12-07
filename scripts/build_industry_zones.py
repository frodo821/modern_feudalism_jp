#!/usr/bin/env python3
"""炭田・油田・工業地帯・水力の流域を、1920年の郡・市の組み合わせで面にする（作者承認の方針、2026年12月）。

範囲は郡・市を単位とする粗い近似で、炭田の地質上の範囲や工場の立地を表すものではない。始まりの年は wiki の
年代の記述からの推定（検討案）。持ち主・経営者は wiki に書かれたものだけを置き、未定は空にする。
海岸線は江戸末期のもの（陸にしない埋立地・干拓地を除く。scripts/reclamation.py）。炭田は海底の採掘があるため除かない。
出力: geography/geometry/industry_zones.geojson（zone_ind_<id>）

使い方: python scripts/build_industry_zones.py
"""
import json
import pathlib
import zipfile

import geopandas as gpd
import shapely

import reclamation as REC

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
RAW = GEO / "raw" / "mlit_n03_1920"
PREF = {"北海道": 1, "岩手県": 3, "秋田県": 5, "福島県": 7, "茨城県": 8, "東京府": 13, "神奈川県": 14, "新潟県": 15,
        "長野県": 20, "岐阜県": 21, "愛知県": 23, "三重県": 24, "大阪府": 27, "兵庫県": 28, "奈良県": 29, "和歌山県": 30,
        "鳥取県": 31, "島根県": 32, "広島県": 34, "山口県": 35, "福岡県": 40, "佐賀県": 41, "熊本県": 43}
W = "wiki:"
# id, 名前, 種類, 始まり, 経営・持ち主（wiki）, 典拠, [(府県, "郡"|"市", 名前)]
ZONES = [
    ("chikuho", "筑豊炭田", "coalfield", "1870", "黒田家（筑豊）", [W + "economy/energy-1937.md", W + "people/houses-kyushu.md"],
     [("福岡県", "郡", "嘉穂郡"), ("福岡県", "郡", "鞍手郡"), ("福岡県", "郡", "田川郡")]),
    ("miike", "三池炭田", "coalfield", "1870", None, [W + "economy/energy-1937.md"],
     [("福岡県", "郡", "三池郡"), ("福岡県", "市", "大牟田市")]),
    ("ube", "宇部炭田", "coalfield", "1880", None, [W + "economy/energy-1937.md"],
     [("山口県", "郡", "厚狭郡"), ("山口県", "郡", "吉敷郡")]),
    ("joban", "常磐炭田", "coalfield", "1880", "那珂川家", [W + "economy/energy-1937.md", W + "people/nakagawa-ducal-house.md"],
     [("福島県", "郡", "石城郡"), ("茨城県", "郡", "多賀郡")]),
    ("ishikari", "石狩炭田", "coalfield", "1890", None, [W + "economy/energy-1937.md", W + "regions/hokkaido.md"],
     [("北海道", "郡", "夕張郡"), ("北海道", "郡", "空知郡")]),
    ("kushiro", "釧路炭田", "coalfield", "1900", None, [W + "economy/energy-1937.md", W + "regions/hokkaido.md"],
     [("北海道", "郡", "釧路郡"), ("北海道", "郡", "白糠郡")]),
    ("rumoi", "留萌炭田", "coalfield", "1910", None, [W + "economy/energy-1937.md", W + "regions/hokkaido.md"],
     [("北海道", "郡", "留萌郡")]),
    ("akita_oil", "秋田油田", "oilfield", "1910", "佐竹家", [W + "economy/energy-1937.md"],
     [("秋田県", "郡", "南秋田郡"), ("秋田県", "郡", "由利郡")]),
    ("niigata_oil", "新潟油田", "oilfield", "1890", "日本石油", [W + "economy/energy-1937.md"],
     [("新潟県", "郡", "刈羽郡"), ("新潟県", "郡", "中頸城郡"), ("新潟県", "郡", "三島郡")]),
    ("keihin", "京浜南部工業地帯（多摩川下流・鶴見）", "industrial", "1910", None, [W + "regions/kyoto-edo.md", W + "regions/urban-modernization.md"],
     [("神奈川県", "郡", "橘樹郡"), ("神奈川県", "市", "横浜市"), ("東京府", "郡", "荏原郡"), ("東京府", "郡", "南葛飾郡")]),
    ("hanshin", "阪神工業地帯", "industrial", "1890", None, [W + "economy/manufacturing-1937.md"],
     [("大阪府", "市", "大阪市"), ("大阪府", "郡", "西成郡"), ("大阪府", "郡", "東成郡"), ("兵庫県", "市", "神戸市"),
      ("兵庫県", "市", "尼崎市"), ("兵庫県", "郡", "武庫郡")]),
    ("chukyo", "中京工業地帯", "industrial", "1900", "尾張徳川家", [W + "economy/manufacturing-1937.md", W + "people/house-tokugawa.md"],
     [("愛知県", "市", "名古屋市"), ("愛知県", "郡", "愛知郡"), ("愛知県", "郡", "西春日井郡")]),
    ("kitakyushu", "北九州工業地帯", "industrial", "1900", None, [W + "economy/heavy-industrialization.md"],
     [("福岡県", "市", "門司市"), ("福岡県", "市", "小倉市"), ("福岡県", "市", "若松市"), ("福岡県", "市", "八幡市"), ("福岡県", "郡", "企救郡"),
      ("福岡県", "郡", "遠賀郡")]),
    ("hiroshima_kure", "広島・呉工業地帯", "industrial", "1890", "浅野家", [W + "people/houses-chugoku-shikoku.md"],
     [("広島県", "市", "広島市"), ("広島県", "市", "呉市"), ("広島県", "郡", "安芸郡")]),
    ("muroran", "室蘭工業地帯", "industrial", "1900", "福井松平家", [W + "regions/hokkaido.md"],
     [("北海道", "市", "室蘭区")]),
    ("kamaishi", "釜石", "industrial", "1880", "南部家（金融圏）", [W + "economy/heavy-industrialization.md", W + "people/houses-tohoku.md"],
     [("岩手県", "郡", "上閉伊郡")]),
    ("hii_hydro", "斐伊川水系の水力", "hydro", "1910", "松江松平家", [W + "economy/energy-1937.md"],
     [("島根県", "郡", "仁多郡"), ("島根県", "郡", "大原郡"), ("島根県", "郡", "飯石郡")]),
    ("hino_sendai_hydro", "日野川・千代川水系の水力", "hydro", "1910", "鳥取池田家", [W + "economy/energy-1937.md"],
     [("鳥取県", "郡", "日野郡"), ("鳥取県", "郡", "八頭郡")]),
    ("omono_yoneshiro_hydro", "雄物川・米代川水系の水力", "hydro", "1910", "佐竹家", [W + "economy/energy-1937.md"],
     [("秋田県", "郡", "仙北郡"), ("秋田県", "郡", "雄勝郡"), ("秋田県", "郡", "北秋田郡"), ("秋田県", "郡", "鹿角郡")]),
    ("kiso_hydro", "木曽川水系の水力", "hydro", "1910", None, [W + "economy/energy-1937.md"],
     [("長野県", "郡", "西筑摩郡"), ("岐阜県", "郡", "恵那郡"), ("岐阜県", "郡", "加茂郡")]),
    ("kii_hydro", "紀伊の水力（熊野川水系）", "hydro", "1910", "紀伊徳川家", [W + "economy/energy-1937.md"],
     [("和歌山県", "郡", "東牟婁郡"), ("奈良県", "郡", "吉野郡")]),
]


def read(n):
    z = RAW / f"N03-200101_{n:02d}_GML.zip"
    shp = next(x for x in zipfile.ZipFile(z).namelist() if x.endswith(".shp"))
    g = gpd.read_file(f"zip://{z}!{shp}").set_crs(4612, allow_override=True).to_crs(4326)
    g["geometry"] = shapely.make_valid(g.geometry.values)
    return g


def main():
    cache = {}
    feats = []
    gone = REC.removed()
    for zid, name, kind, frm, owner, srcs, members in ZONES:
        parts = []
        for pref, typ, nm in members:
            n = PREF[pref]
            g = cache.setdefault(n, read(n))
            if typ == "郡":
                sel = g[g["N03_003"] == nm]
            else:
                sel = g[(g["N03_003"] == nm) | (g["N03_004"] == nm)]
            assert not sel.empty, (zid, pref, nm)
            parts += list(sel.geometry.values)
        gm = shapely.union_all(parts)
        if kind != "coalfield":
            gm = shapely.make_valid(gm).difference(gone)
        gm = gm.simplify(0.001, preserve_topology=True)
        gm = shapely.set_precision(shapely.make_valid(gm), 1e-5)
        props = {"id": f"zone_ind_{zid}", "version": 1, "name": name, "kind": kind, "from": frm, "to": None,
                 "status": "draft", "method": "estimated", "geometry_method": "estimated",
                 "sources": ["ext:mlit_n03_1920"] + srcs,
                 "note": "範囲は1920年の郡・市を単位とする近似（" + "・".join(m[2] for m in members) + "）。始まりの年は wiki の年代からの推定。"}
        if owner:
            props["operator"] = owner
        feats.append({"type": "Feature", "id": props["id"], "properties": props, "geometry": shapely.geometry.mapping(gm)})
    fc = {"type": "FeatureCollection", "license": "CC BY-SA 4.0", "attribution": "「国土数値情報（行政区域データ）」（国土交通省）を加工", "features": feats}
    (GEO / "geometry" / "industry_zones.geojson").write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")))
    print(f"industry zones: {len(feats)}")


if __name__ == "__main__":
    main()
