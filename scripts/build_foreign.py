#!/usr/bin/env python3
"""中国の外国施政区域（租界・公使館区域など）の形状と施政主体を作る（RFC 0001 の zone）。

史実どおりに描ける区域だけを置く（作者承認、2026年12月）。本世界線では中国全土を実効支配する政府が成立せず、
租界は返還されずに1930年ごろ準国家化する（wiki: diplomacy/china-concessions.md）ため、1940年まで終わりを置かない。

入力:
  - henriot_shanghai: 上海の共同租界・仏租界の拡張段階ごとの増分（CC BY 3.0）。段階ごとに累積して版を作る
  - ohm_concessions : 天津英租界（4版）・天津仏租界・漢口英租界（OpenHistoricalMap、CC0）
  - 北京の公使館区域・広州の沙面・厦門の鼓浪嶼は公開の形状がないため、条約の記述と位置から矩形・円で近似する
出力:
  - geography/geometry/foreign.geojson
  - geography/entities/foreign.json（施政主体）
  - geography/assignments/administration_foreign.json（attribute: administration）

使い方: python scripts/build_foreign.py
"""
import json
import math
import pathlib

import geopandas as gpd
import shapely
import shapely.affinity
from shapely.geometry import box, mapping, shape, Point

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
RAW = GEO / "raw"
PREC = 6

ENTS = [
    {"id": "foreign_uk", "kind": "foreign", "name": "英国", "color": "#c0504d"},
    {"id": "foreign_fr", "kind": "foreign", "name": "フランス", "color": "#4f6fb0"},
    {"id": "foreign_shanghai_council", "kind": "foreign", "name": "上海工部局（共同租界）", "color": "#b5715a"},
    {"id": "foreign_legations", "kind": "foreign", "name": "公使団（公使館区域）", "color": "#8a6fae"},
    {"id": "foreign_gulangyu_council", "kind": "foreign", "name": "鼓浪嶼工部局（共同租界）", "color": "#a0806a"},
    {"id": "foreign_de", "kind": "foreign", "name": "ドイツ", "color": "#5a5a5a"},
    {"id": "foreign_it", "kind": "foreign", "name": "イタリア", "color": "#5a9a5a"},
    {"id": "foreign_at", "kind": "foreign", "name": "オーストリア＝ハンガリー", "color": "#c9a227"},
    {"id": "foreign_qingdao_commission", "kind": "foreign", "name": "青島行政委員会", "color": "#9c6b8e", "wiki": "regions/qingdao.md"},
]
WIKI = "wiki:diplomacy/china-concessions.md"


def henriot(name):
    return shapely.union_all(gpd.read_file(RAW / "henriot_shanghai" / f"{name}.fgb").to_crs(4326).geometry.values)


def ohm():
    d = json.loads((RAW / "ohm_concessions" / "concessions.json").read_text())
    out = {}
    for e in d["elements"]:
        if e["type"] == "way":
            ring = [(p["lon"], p["lat"]) for p in e["geometry"]]
            out[e["id"]] = shapely.Polygon(ring)
        else:
            lines = [shapely.LineString([(p["lon"], p["lat"]) for p in m["geometry"]]) for m in e["members"]
                     if m["type"] == "way" and m.get("role") in ("outer", "") and len(m.get("geometry", [])) > 1]
            polys = shapely.polygonize(lines)
            out[e["id"]] = shapely.union_all(list(polys.geoms))
    return out


def feat(fid, version, name, frm, to, gm, sources, note, status="confirmed"):
    gm = shapely.set_precision(shapely.make_valid(gm), 10 ** -PREC)
    return {"type": "Feature", "id": fid, "properties": {
        "id": fid, "version": version, "name": name, "from": frm, "to": to, "status": status, "method": "historical",
        "geometry_method": "estimated", "sources": sources, "note": note}, "geometry": mapping(gm)}


def main():
    feats, recs = [], []

    def adm(fid, holder, frm, note, srcs):
        recs.append({"territory_id": fid, "history": [{"from": frm, "to": None, "administration": holder, "status": "confirmed",
                                                         "method": "historical", "sources": srcs, "note": note}]})

    # 上海
    S = ["ext:henriot_shanghai", WIKI]
    is_parts = [("1868", "1899", ["InternationalSettlement_1846_1848", "InternationalSettlement_1848_1863", "InternationalSettlement_1863_1899"]),
                ("1899", None, ["InternationalSettlement_1899_1943"])]
    acc = []
    for v, (a, b, names) in enumerate(is_parts, 1):
        acc += [henriot(n) for n in names]
        feats.append(feat("zone_shanghai_intl", v, "上海共同租界", a, b, shapely.union_all(acc), S,
                          "英米居留地（1863年に合併）。1899年に拡張。越界築路の区域は含まない。"))
    adm("zone_shanghai_intl", "foreign_shanghai_council", "1868", "上海工部局が施政する共同租界。", S)
    fc_parts = [("1868", "1900", ["FrenchConcession_1849_1861", "FrenchConcession_1861_1900"]),
                ("1900", "1914", ["FrenchConcession_1900_1914", "FrenchConcession_UnderControlSince1849"]),
                ("1914", None, ["FrenchConcession_1914_1943"])]
    acc = []
    for v, (a, b, names) in enumerate(fc_parts, 1):
        acc += [henriot(n) for n in names]
        feats.append(feat("zone_shanghai_fr", v, "上海仏租界", a, b, shapely.union_all(acc), S,
                          "1849年設置、1861・1900・1914年に拡張。"))
    adm("zone_shanghai_fr", "foreign_fr", "1868", "フランス領事と公董局が施政する専管租界。", S)

    # 天津・漢口（OpenHistoricalMap）
    O = ["ext:ohm_concessions", WIKI]
    g = ohm()
    tj_uk = [("1868", "1897", 2901234), ("1897", "1902", 2901233), ("1902", "1903", 2901232), ("1903", None, 2901231)]
    for v, (a, b, rid) in enumerate(tj_uk, 1):
        feats.append(feat("zone_tianjin_uk", v, "天津英租界", a, b, g[rid], O,
                          "1860年設置。1897年に拡張、1902年に旧米国租界を編入、1903年に再拡張。"))
    adm("zone_tianjin_uk", "foreign_uk", "1868", "英国の専管租界。", O)
    feats.append(feat("zone_tianjin_fr", 1, "天津仏租界", "1868", None, g[200816596], O,
                      "1861年設置。形状は最終的な範囲で、1900・1916年の拡張の段階を表さない。", status="provisional"))
    adm("zone_tianjin_fr", "foreign_fr", "1868", "フランスの専管租界。", O)
    feats.append(feat("zone_hankou_uk", 1, "漢口英租界", "1868", None, g[2901238], O,
                      "1861年設置、1898年に拡張（拡張の段階は表さない）。本世界線では1927年の返還は起きない。", status="provisional"))
    adm("zone_hankou_uk", "foreign_uk", "1868", "英国の専管租界。", O)

    # 近似で置く区域
    feats.append(feat("zone_beijing_legation", 1, "北京公使館区域", "1901", None, box(116.3995, 39.899, 116.4165, 39.9065),
                      ["wiki:events/boxer-rebellion.md", WIKI],
                      "1901年の北京議定書の附属文書で、正陽門の東から皇城の壁・崇文門・内城の南壁で囲む。形状は矩形の近似。", status="confirmed"))
    adm("zone_beijing_legation", "foreign_legations", "1901", "各国公使館が共同で管理し、駐兵する。", ["wiki:events/boxer-rebellion.md"])
    cx, cy, hx, hy = 113.2394, 23.1094, 0.0044, 0.00135
    feats.append(feat("zone_shamian_uk", 1, "沙面英租界", "1868", None, box(cx - hx, cy - hy, cx - hx + 2 * hx * 0.6, cy + hy), [WIKI],
                      "1859年に沙面を造成し、西の5分の3を英国、東の5分の2をフランスの租界とした。形状は矩形の近似。"))
    adm("zone_shamian_uk", "foreign_uk", "1868", "英国の専管租界。", [WIKI])
    feats.append(feat("zone_shamian_fr", 1, "沙面仏租界", "1868", None, box(cx - hx + 2 * hx * 0.6, cy - hy, cx + hx, cy + hy), [WIKI],
                      "沙面の東の5分の2。形状は矩形の近似。"))
    adm("zone_shamian_fr", "foreign_fr", "1868", "フランスの専管租界。", [WIKI])
    feats.append(feat("zone_gulangyu", 1, "鼓浪嶼共同租界", "1902", None, Point(118.067, 24.447).buffer(0.0075, 16), [WIKI],
                      "1902年の地界章程による共同租界（島全体）。形状は円の近似。"))
    adm("zone_gulangyu", "foreign_gulangyu_council", "1902", "各国領事と工部局が施政する。", [WIKI])

    # ダイスで有無を決めた租界（scripts/roll_foreign.py → events/foreign_rolls.json。wiki: editorial/dice-rolls-foreign.md）
    rolls = json.loads((GEO / "events" / "foreign_rolls.json").read_text())
    exists = {c["id"]: c for c in rolls["cases"] if c["exists"]}
    ended = {t: e for e in rolls["ends"] if e["happens"] for t in e["targets"]}
    D = [WIKI, "wiki:editorial/dice-rolls-foreign.md"]
    holder = {"de": "foreign_de", "it": "foreign_it", "at": "foreign_at", "fr": "foreign_fr", "ru": None, "jp": None, "be": None}
    # 漢口：英租界から下流（北東）へ、史実の順（英・露・仏・独・日）に、面積比の幅の帯を並べる近似
    uk = g[2901238]
    rect = uk.minimum_rotated_rectangle
    xs, ys = rect.exterior.coords.xy
    edges = [((xs[i], ys[i]), (xs[i + 1], ys[i + 1])) for i in range(4)]
    (a0, a1) = max(edges, key=lambda e: (e[1][0] - e[0][0]) ** 2 + (e[1][1] - e[0][1]) ** 2)
    ux, uy = a1[0] - a0[0], a1[1] - a0[1]
    if ux + uy < 0:
        ux, uy = -ux, -uy
    n = (ux ** 2 + uy ** 2) ** 0.5
    ux, uy = ux / n, uy / n
    L_uk = n
    order = [("ru", 414), ("fr", 187), ("de", 600), ("jp", 247)]
    off = L_uk
    hankou = {}
    for k, mu in order:
        w = L_uk * mu / 795
        # 英租界を帯の方向に平行移動し、帯の方向の幅を面積比で伸縮する（回転して縮めて戻す）
        moved = shapely.affinity.translate(uk, ux * (off + w / 2 - L_uk / 2), uy * (off + w / 2 - L_uk / 2))
        ang = math.degrees(math.atan2(uy, ux))
        m2 = shapely.affinity.rotate(moved, -ang, origin="centroid")
        m2 = shapely.affinity.scale(m2, xfact=w / L_uk, yfact=1, origin="centroid")
        hankou[k] = shapely.affinity.rotate(m2, ang, origin="centroid")
        off += w
    tj = {"it": g[199889935], "at": g[200817338]}
    for zid, c in sorted(exists.items()):
        city, k = zid.split("_")[1], zid.split("_")[2]
        if holder.get(k) is None:
            continue
        gm = tj.get(k) if city == "tianjin" else hankou[k]
        end = ended.get(zid, {}).get("year")
        src = (["ext:ohm_concessions"] if city == "tianjin" else []) + D
        note = (f"ダイスで存在とした（出目{c['roll']}、{c['p']:.0%}）。史実の設置は{c['historical_from']}年。"
                + ("形状は OpenHistoricalMap の最終的な範囲。" if city == "tianjin" else "形状は英租界から下流へ、史実の順と面積比で帯を並べた近似。"))
        if zid in ("zone_hankou_de", "zone_tianjin_at"):
            note += "第一次世界大戦中の接収は起きなかった（ダイス）。講和での扱いは未定。"
        feats.append(feat(zid, 1, c["name"], c["from"], end, gm, src, note, status="provisional"))
        recs.append({"territory_id": zid, "history": [{"from": c["from"], "to": end, "administration": holder[k], "status": "provisional",
                                                         "method": "dice", "sources": D, "note": note}]})

    # 威海衛（英国の港湾権益、1889年〜）：劉公島と港だけ（作者確定、2026年12月）。1898年の租借地の形から切り出す
    W = ["ext:ohm_concessions", "wiki:diplomacy/china-concessions.md", "wiki:diplomacy/shimonoseki-treaty-1889.md"]
    whw = g[2848211].intersection(shapely.union_all([Point(122.185, 37.50).buffer(0.022), Point(122.12, 37.51).buffer(0.012)]))
    feats.append(feat("zone_weihaiwei", 1, "威海衛（英国の港湾区域）", "1889", None, whw, W,
                      "日本軍の一時占領の撤兵後、英国が港湾使用権・商業特許を得る。範囲は劉公島と港（作者確定）で、史実の1898年の租借地の形から切り出した近似。", status="provisional"))
    recs.append({"territory_id": "zone_weihaiwei", "history": [{"from": "1889", "to": None, "administration": "foreign_uk", "status": "provisional",
                                                                  "method": "stated", "sources": W, "note": "英国の港湾権益（正式な租借かどうかは未定）。"}]})
    # 青島（特別行政区域、1912年〜）：市街地だけ（作者確定、2026年12月）
    Q = ["ext:natural_earth_10m", "wiki:regions/qingdao.md"]
    ne = gpd.read_file(RAW / "natural_earth_10m" / "ne_10m_admin_0_countries.zip", bbox=(120.2, 36.0, 120.4, 36.15))
    qd = shapely.union_all(ne.geometry.values).intersection(box(120.285, 36.05, 120.36, 36.10))
    feats.append(feat("zone_qingdao", 1, "青島特別行政区域", "1912", None, qd, Q,
                      "青島行政委員会が施政する市街地（作者確定：市街地だけ）。形状は旧市街から台東・大鮑島までの矩形を陸地で切った近似。1898年ごろからの港区・居留区は表さない。", status="provisional"))
    recs.append({"territory_id": "zone_qingdao", "history": [{"from": "1912", "to": None, "administration": "foreign_qingdao_commission", "status": "provisional",
                                                                "method": "stated", "sources": ["wiki:regions/qingdao.md"],
                                                                "note": "山東政府・諸省聯合・英国領事当局の協定による行政委員会（英国主導）。領土主権は中国。"}]})

    fc = {"type": "FeatureCollection", "license": "CC BY-SA 4.0",
          "attribution": "Christian Henriot, Shanghai layers (Stanford Digital Repository, CC BY 3.0)、OpenHistoricalMap contributors (CC0) を加工",
          "features": feats}
    (GEO / "geometry" / "foreign.geojson").write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")))
    (GEO / "entities" / "foreign.json").write_text(json.dumps(
        {"description": "外国の施政主体（租界・公使館区域の施政者）。", "license": "CC BY-SA 4.0", "entities": ENTS}, ensure_ascii=False, indent=1))
    (GEO / "assignments" / "administration_foreign.json").write_text(json.dumps(
        {"attribute": "administration", "description": "外国施政区域の施政主体（RFC 0001 5.2 の administration）。scripts/build_foreign.py が書く。",
         "license": "CC BY-SA 4.0", "records": recs}, ensure_ascii=False, indent=1))
    print(f"foreign: {len(feats)} features")
    for f in feats:
        print(f["properties"]["id"], f["properties"]["version"], round(shape(f["geometry"]).area * 1e4, 3))


if __name__ == "__main__":
    main()
