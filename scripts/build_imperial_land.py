#!/usr/bin/env python3
"""帝国用地（軍用地・官庁と帝国の事業の敷地）の区域を置く（RFC 0001 3.2、13節の第4段階）。ダイスは使わない。

wiki で決まっているものだけを置く。
  - 江戸の帝国用地（wiki: regions/kyoto-edo.md）：旧幕府の軍艦操練所（築地）・講武所の調練場（越中島）・品川の台場。
    帝国の官庁の出先の具体的な範囲は未定のため置かない。
  - 軍港：施設の点（facilities.geojson の naval。横須賀を含む）のまわり。鎮守府級1.5km、要港・重点基地1.0km の円。
  - 帝国が経営する事業の敷地：帝国製鉄所・足尾銅山・佐渡金山・生野銀山。
区域は円の近似（陸の郡に重なる部分）。品川の台場は5つの島（正方形の近似）、越中島は島の形の近似。陸軍の鎮台・工廠の場所は wiki で未定のため置かない。
帰属：領主権は帝国用地（imperial_land）、行政は所管の官庁（海軍・陸軍・事業の所管官庁）。
出力：geography/geometry/zones.geojson に zone_iland_*（build_geometry.py の後）、geography/assignments/lordship_imperial_land.json、
  geography/entities/imperial_land.json
"""
import json
import pathlib

import numpy as np
import pyproj
import shapely
import shapely.affinity
from shapely.geometry import shape

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
EDO = [  # (id, 名前, lon, lat, 半径km, 所管, 年, 海上)
    ("edo_tsukiji", "江戸の帝国用地（築地・旧軍艦操練所）", 139.770, 35.664, 0.35, "admin_navy", "1868", False),
    ("edo_etchujima", "江戸の帝国用地（越中島・旧講武所調練場）", 139.789, 35.665, 0.5, "admin_army", "1868", False),
    ("edo_odaiba", "江戸の帝国用地（品川の台場）", 139.766, 35.630, 0.0, "admin_army", "1868", True),
]
# 品川の台場（1853〜54年に完成した第一・第二・第三・第五・第六台場の島）：(名前, lon, lat)。一辺 DAIBA_M の正方形の近似。位置は近似
DAIBA = [("第一台場", 139.7596, 35.6268), ("第二台場", 139.7651, 35.6296), ("第三台場", 139.7716, 35.6327),
         ("第五台場", 139.7570, 35.6240), ("第六台場", 139.7659, 35.6345)]
DAIBA_M = 170
# 越中島（江戸前期の埋立。講武所の調練場）は江戸末期海岸線（CODH）の縮尺では陸にないため、島の形を近似で置く
ETCHUJIMA = [(139.7855, 35.6688), (139.7935, 35.6684), (139.7932, 35.6650), (139.7860, 35.6656)]
ENTERPRISE = {"zone_fac_imperial_steel": 1.2, "zone_fac_ashio": 1.5, "zone_fac_sado": 1.5, "zone_fac_ikuno": 1.0}
ENTS = [
    {"id": "imperial_land", "kind": "imperial_land", "name": "帝国用地", "wiki": "regions/kyoto-edo.md", "color": "#4d5d73"},
    {"id": "admin_navy", "kind": "authority", "name": "帝国海軍（用地の所管）", "color": "#2f4f6f"},
    {"id": "admin_army", "kind": "authority", "name": "帝国陸軍（用地の所管）", "color": "#5a6b3a"},
    {"id": "admin_ministry", "kind": "authority", "name": "帝国の所管官庁（事業用地）", "color": "#6d5a7a"},
]


def main():
    tr = pyproj.Transformer.from_crs(4326, 6677, always_xy=True)
    inv = pyproj.Transformer.from_crs(6677, 4326, always_xy=True)
    to_m = lambda g: shapely.transform(g, lambda c: np.column_stack(tr.transform(c[:, 0], c[:, 1])))
    to_d = lambda g: shapely.transform(g, lambda c: np.column_stack(inv.transform(c[:, 0], c[:, 1])))
    land = [shape(f["geometry"]) for f in json.loads((GEO / "geometry" / "districts.geojson").read_text())["features"]]
    land += [shape(f["geometry"]) for f in json.loads((GEO / "geometry" / "territories.geojson").read_text())["features"]]
    tree = shapely.STRtree(land)

    def circle(lon, lat, r_km, sea=False):
        c = to_d(to_m(shapely.Point(lon, lat)).buffer(r_km * 1000, 32))
        if sea:
            return c
        near = [land[i] for i in tree.query(c)]
        g = c.intersection(shapely.union_all(near)) if near else c
        return g if not g.is_empty else c

    def daiba():
        sq = [shapely.affinity.rotate(to_m(shapely.Point(lon, lat)).buffer(DAIBA_M / 2, cap_style="square"), 25) for _, lon, lat in DAIBA]
        return to_d(shapely.union_all(sq))

    sites = []
    for sid, nm, lon, lat, r, adm, y, sea in EDO:
        if sid == "edo_etchujima":
            sites.append((sid, nm, shapely.union_all([circle(lon, lat, r, True).intersection(shapely.union_all([land[i] for i in tree.query(circle(lon, lat, r, True))])),
                                                        shapely.Polygon(ETCHUJIMA)]).intersection(circle(lon, lat, r, True)),
                          adm, y, "wiki:regions/kyoto-edo.md", "江戸の帝国用地（wiki で明示）。範囲は円の近似。越中島の島の形は近似（江戸末期海岸線のデータの縮尺では陸にない）。"))
            continue
        if sid == "edo_odaiba":
            sites.append((sid, nm, daiba(), adm, y, "wiki:regions/kyoto-edo.md",
                          "江戸の帝国用地（wiki で明示）。第一・第二・第三・第五・第六台場の島（一辺170m の正方形の近似。位置は近似）。"))
            continue
        sites.append((sid, nm, circle(lon, lat, r, sea), adm, y, "wiki:regions/kyoto-edo.md", "江戸の帝国用地（wiki で明示）。範囲は円の近似。"))
    for f in json.loads((GEO / "geometry" / "facilities.geojson").read_text())["features"]:
        p = f["properties"]
        lon, lat = f["geometry"]["coordinates"]
        if p["kind"] == "naval":
            r = 1.5 if ("鎮守府" in p["name"] or "横須賀" in p["name"]) else 1.0
            sites.append((p["id"].removeprefix("zone_fac_"), f"帝国用地（{p['name']}）", circle(lon, lat, r), "admin_navy", p["from"],
                          "wiki:editorial/dice-rolls-facilities.md", f"軍港の敷地。範囲は施設の点のまわり{r}km の円の近似。"))
        elif p["id"] in ENTERPRISE:
            r = ENTERPRISE[p["id"]]
            sites.append((p["id"].removeprefix("zone_fac_"), f"帝国用地（{p['name']}）", circle(lon, lat, r), "admin_ministry", p["from"],
                          "wiki:editorial/dice-rolls-facilities.md", f"帝国が経営する事業の敷地。範囲は施設の点のまわり{r}km の円の近似。"))
    zfc = json.loads((GEO / "geometry" / "zones.geojson").read_text())
    zfc["features"] = [f for f in zfc["features"] if not f["properties"]["id"].startswith("zone_iland_")]
    recs = []
    for sid, nm, g, adm, y, src, note in sites:
        zid = f"zone_iland_{sid}"
        zfc["features"].append({"type": "Feature", "properties": {
            "id": zid, "version": 1, "name": nm, "from": y, "to": None, "status": "provisional", "method": "stated",
            "geometry_method": "estimated", "sources": [src], "note": note}, "geometry": shapely.geometry.mapping(shapely.set_precision(g, 1e-6))})
        recs.append({"territory_id": zid, "history": [{"from": y, "to": None, "lordship": [{"holder": "imperial_land", "share": 1.0, "basis": "area"}],
                                                       "status": "provisional", "method": "stated", "sources": [src], "note": note, "admin": adm}]})
    (GEO / "geometry" / "zones.geojson").write_text(json.dumps(zfc, ensure_ascii=False, separators=(",", ":")) + "\n")
    lord = [{"territory_id": r["territory_id"], "history": [{k: v for k, v in h.items() if k != "admin"} for h in r["history"]]} for r in recs]
    (GEO / "assignments" / "lordship_imperial_land.json").write_text(json.dumps({
        "attribute": "lordship", "description": "帝国用地の領主権（imperial_land）。scripts/build_imperial_land.py が書く。行政は所管の官庁。",
        "license": "CC BY-SA 4.0", "records": lord, "admin": {r["territory_id"]: r["history"][0]["admin"] for r in recs}}, ensure_ascii=False, indent=1) + "\n")
    (GEO / "entities" / "imperial_land.json").write_text(json.dumps({
        "description": "帝国用地と、その所管の官庁。scripts/build_imperial_land.py が書く。", "license": "CC BY-SA 4.0", "entities": ENTS},
        ensure_ascii=False, indent=1) + "\n")
    for sid, nm, g, adm, y, *_ in sites:
        print(y, nm, adm, round(to_m(g).area / 1e6, 2), "km²")


if __name__ == "__main__":
    main()
