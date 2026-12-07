#!/usr/bin/env python3
"""帝国用地（軍用地・官庁と帝国の事業の敷地）の区域を置く（RFC 0001 3.2、13節の第4段階）。ダイスは使わない。

wiki で決まっているものだけを置く。
  - 江戸の帝国用地（wiki: regions/kyoto-edo.md）：旧幕府の軍艦操練所（築地）・講武所の調練場（越中島）・品川の台場。
    帝国の官庁の出先の具体的な範囲は未定のため置かない。
  - 軍港：施設の点（facilities.geojson の naval。横須賀を含む）のまわり。鎮守府級1.5km、要港・重点基地1.0km の円。
  - 帝国が経営する事業の敷地：帝国製鉄所・足尾銅山・佐渡金山・生野銀山。
区域は円の近似（陸の郡に重なる部分。台場は海上のまま）。陸軍の鎮台・工廠の場所は wiki で未定のため置かない。
帰属：領主権は帝国用地（imperial_land）、行政は所管の官庁（海軍・陸軍・事業の所管官庁）。
出力：geography/geometry/zones.geojson に zone_iland_*（build_geometry.py の後）、geography/assignments/lordship_imperial_land.json、
  geography/entities/imperial_land.json
"""
import json
import pathlib

import numpy as np
import pyproj
import shapely
from shapely.geometry import shape

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
EDO = [  # (id, 名前, lon, lat, 半径km, 所管, 年, 海上)
    ("edo_tsukiji", "江戸の帝国用地（築地・旧軍艦操練所）", 139.770, 35.664, 0.35, "admin_navy", "1868", False),
    ("edo_etchujima", "江戸の帝国用地（越中島・旧講武所調練場）", 139.789, 35.665, 0.5, "admin_army", "1868", False),
    ("edo_odaiba", "江戸の帝国用地（品川の台場）", 139.776, 35.632, 0.6, "admin_army", "1868", True),
]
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

    sites = []
    for sid, nm, lon, lat, r, adm, y, sea in EDO:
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
