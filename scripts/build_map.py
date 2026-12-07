#!/usr/bin/env python3
"""geography/ の形状と帰属から、ビューア（map/）が読むデータを map/data/ に生成する（RFC 0001 第11.2節）。

生成物:
  - map/data/geometry.topojson  国・郡・周辺区域の形状（位相を共有するTopoJSON）
  - map/data/assignments.json   帰属の時系列（主体の参照を番号に置き換えた圧縮形式）
  - map/data/wiki_geo.json      wiki 記事の frontmatter の geo → 記事の一覧

時点の解決はブラウザで行う。生成物はコミットし、validate_geography.py が再生成との一致を確認する。

使い方: python scripts/build_map.py [--check]
  --check  生成せず、map/data/ の内容が再生成の結果と一致するかだけを確かめる（不一致なら終了コード1）
"""
import json
import pathlib
import re
import sys

import geopandas as gpd
import shapely
from shapely.geometry import shape
import topojson as tp

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
OUT = ROOT / "map" / "data"
WIKI = ROOT / "wiki"
LAYERS = ("provinces", "districts", "territories", "zones", "foreign", "cities", "industry_zones", "lakes")
NE_ZIP = GEO / "raw" / "natural_earth_10m" / "ne_10m_admin_0_countries.zip"
LAND_BBOX = (95.0, -5.0, 175.0, 60.0)  # 背景の陸地（東アジア・西太平洋）
STATUS = ["confirmed", "provisional", "draft", "undecided", "unknown"]
METHOD = ["stated", "estimated", "dice", "historical"]


def load_json(p):
    return json.loads(pathlib.Path(p).read_text())


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=False)


def build_geometry():
    gdfs, names = [], []
    for layer in LAYERS:
        g = gpd.read_file(GEO / "geometry" / f"{layer}.geojson")
        keep = [c for c in ("id", "name", "from", "to", "version", "status", "geometry_method", "province_1868", "kind", "operator") if c in g.columns]
        if layer in ("cities", "industry_zones", "facilities"):
            keep.append("note")
        gdfs.append(g[keep + ["geometry"]])
        names.append(layer)
    # 背景の陸地（Natural Earth。現代の国境は描かず、陸地だけ）
    ne = gpd.read_file(f"zip://{NE_ZIP}", bbox=LAND_BBOX)
    landg = shapely.simplify(shapely.union_all(ne.geometry.values), 0.02, preserve_topology=True)
    landg = shapely.clip_by_rect(landg, *LAND_BBOX)
    # 日本（Natural Earth の Japan）の背景は、郡・周辺区域の最初の版の和（江戸末期の海岸線、湖沼を除く）に置き換える。
    # 現代の海岸線の背景が、除いた埋立地・湖面に残らないようにする（年の分かる埋立地は、その年から郡の版が描く）
    jp = ne[ne["NAME"] == "Japan"].geometry.union_all().buffer(0.03)
    own = [shape(f["geometry"]) for name in ("districts", "territories", "zones")
           for f in load_json(GEO / "geometry" / f"{name}.geojson")["features"]
           if f["properties"].get("version", 1) == 1 and f["properties"]["id"] not in ("terr_karafuto", "terr_taiwan", "terr_nanyo")]
    ownu = shapely.simplify(shapely.union_all(own), 0.002, preserve_topology=True)
    landg = shapely.union_all([shapely.make_valid(landg).difference(jp), shapely.make_valid(ownu)])
    landg = shapely.MultiPolygon([q for x in shapely.get_parts(landg) if x.geom_type in ("Polygon", "MultiPolygon")
                                  for q in shapely.get_parts(x) if not q.is_empty])
    gdfs.append(gpd.GeoDataFrame({"id": ["land"]}, geometry=[landg], crs=4326))
    names.append("land")
    topo = tp.Topology(gdfs, object_name=names, topology=True, prequantize=1_000_000, presimplify=False, toposimplify=False)
    return topo.to_json()


def load_entities():
    ents = []
    d = GEO / "entities"
    if d.exists():
        for p in sorted(d.glob("*.json")):
            ents.extend(load_json(p)["entities"])
    return ents


def build_assignments(ents):
    idx = {e["id"]: i for i, e in enumerate(ents)}
    sources, sidx = [], {}

    def s_id(lst):
        out = []
        for s in lst or []:
            if s not in sidx:
                sidx[s] = len(sources)
                sources.append(s)
            out.append(sidx[s])
        return out

    attrs = {}
    for p in sorted((GEO / "assignments").glob("*.json")):
        doc = load_json(p)
        attr = doc["attribute"]
        recs = attrs.setdefault(attr, {})
        for r in doc["records"]:
            rows = recs.setdefault(r["territory_id"], [])
            for h in r["history"]:
                row = {"f": h["from"], "t": h.get("to"), "s": STATUS.index(h.get("status", "unknown")),
                       "m": METHOD.index(h["method"]) if h.get("method") else None, "src": s_id(h.get("sources"))}
                if attr == "lordship":
                    row["v"] = [[idx.get(x["holder"], -1), x.get("share", 1)] for x in h["lordship"]]
                else:
                    v = h[attr]
                    row["v"] = idx[v] if v in idx else v
                for k in ("date_label", "date_status", "note"):
                    if h.get(k):
                        row[k] = h[k]
                rows.append(row)
    for recs in attrs.values():
        for rows in recs.values():
            rows.sort(key=lambda r: r["f"])
    ent_out = [{k: e[k] for k in ("id", "kind", "name", "color", "wiki") if k in e} for e in ents]
    return {"status": STATUS, "method": METHOD, "entities": ent_out, "sources": sources, "attributes": attrs}


def build_wiki_geo():
    out = {}
    for p in sorted(WIKI.rglob("*.md")):
        if "simulation-checkpoints" in p.parts:
            continue
        text = p.read_text()
        m = re.match(r"---\n(.*?)\n---", text, re.S)
        if not m:
            continue
        fm = m.group(1)
        g = re.search(r"^geo:\s*\[(.*?)\]", fm, re.M)
        if not g:
            continue
        title = re.search(r"^title:\s*(.+)$", fm, re.M)
        rel = str(p.relative_to(WIKI))
        for x in [y.strip() for y in g.group(1).split(",") if y.strip()]:
            out.setdefault(x, []).append({"path": rel, "title": title.group(1).strip() if title else rel})
    return out


def split_ferry(geom):
    """MultiLineString の2点の直線（渡し・連絡船）を切り分ける。(陸の部分の形状, [渡しの形状])"""
    from shapely.geometry import mapping, shape
    if geom["type"] != "MultiLineString":
        return geom, []
    parts = list(shape(geom).geoms)
    land = [x for x in parts if len(x.coords) > 2]
    sea = [mapping(x) for x in parts if len(x.coords) <= 2]
    if not sea or not land:
        return geom, []
    return mapping(shapely.MultiLineString(land) if len(land) > 1 else land[0]), sea


def build_railways():
    """鉄道の地物。幹線の複線区間（tracks）は、表示用に class "double" の地物として切り出して足す。"""
    from shapely.geometry import mapping, shape
    from shapely.ops import substring
    keys = ("id", "name", "class", "route", "route_id", "from", "to", "owners", "km", "status", "note", "tracks", "electric_from", "double_from", "company")
    feats = []
    for f in load_json(GEO / "geometry" / "railways.geojson")["features"]:
        pr = f["properties"]
        geom, sea = split_ferry(f["geometry"]) if pr.get("class") != "ferry" else (f["geometry"], [])
        feats.append({"type": "Feature", "properties": {k: pr.get(k) for k in keys if k not in ("tracks", "electric_from", "double_from", "company") or pr.get(k)},
                      "geometry": geom})
        for k, g in enumerate(sea):  # 湖・湾を渡る部分（連絡船）は連絡船として描く
            feats.append({"type": "Feature", "properties": {
                "id": f"{pr['id']}_fy{k}", "parent": pr["id"], "name": f"{pr.get('route') or pr['name']}の連絡船", "class": "ferry",
                "from": pr["from"], "to": pr.get("to"), "owners": pr["owners"], "km": 0, "note": "湖・湾を渡る部分（連絡船）。"}, "geometry": g})
        if pr.get("double_from"):  # 支線・地域線の複線区間
            feats.append({"type": "Feature", "properties": {
                "id": f"{pr['id']}_dt", "parent": pr["id"], "name": pr["name"], "class": "double", "from": pr["double_from"],
                "to": None, "owners": pr["owners"], "km": pr["km"]}, "geometry": geom})
        line = shape(f["geometry"]) if pr.get("tracks") else None
        for k, t in enumerate(pr.get("tracks") or []):
            if not t["double_from"]:
                continue
            g = substring(line, t["start"], t["end"], normalized=True)
            feats.append({"type": "Feature", "properties": {
                "id": f"{pr['id']}_dt{k}", "parent": pr["id"], "name": pr["name"], "class": "double", "from": t["double_from"],
                "to": None, "owners": pr["owners"], "section": f"{t['a']}–{t['b']}", "km": t["km"]},
                "geometry": mapping(shapely.set_precision(g, 1e-5))})
    return {"type": "FeatureCollection", "features": feats}


def build_roads():
    """道路の地物。渡し（2点の直線）は class "ferry" の地物として切り出す。"""
    keys = ("id", "name", "class", "from", "to", "ranks", "km", "status", "note", "improved_from")
    feats = []
    for f in load_json(GEO / "geometry" / "roads.geojson")["features"]:
        pr = f["properties"]
        geom, sea = split_ferry(f["geometry"])
        feats.append({"type": "Feature", "properties": {k: pr.get(k) for k in keys},
                      "geometry": shapely.set_precision(shape(geom), 1e-4).__geo_interface__})
        for k, g in enumerate(sea):
            feats.append({"type": "Feature", "properties": {
                "id": f"{pr['id']}_fy{k}", "parent": pr["id"], "name": f"{pr['name']}の渡し", "class": "ferry", "from": pr["from"],
                "to": pr.get("to"), "ranks": pr["ranks"], "km": 0, "note": "海・湖を渡る部分（渡し）。"},
                "geometry": shapely.set_precision(shape(g), 1e-4).__geo_interface__})
    return {"type": "FeatureCollection", "features": feats}


def main():
    check = "--check" in sys.argv
    ents = load_entities()
    outputs = {
        "geometry.topojson": build_geometry(),
        "assignments.json": dumps(build_assignments(ents)),
        "wiki_geo.json": dumps(build_wiki_geo()),
        # 点の地物は TopoJSON の位相に入れず、GeoJSON のまま出す
        "facilities.geojson": dumps({"type": "FeatureCollection", "features": [
            {"type": "Feature", "properties": {k: f["properties"].get(k) for k in ("id", "name", "kind", "operator", "from", "to", "version", "status", "note")},
             "geometry": f["geometry"]} for f in load_json(GEO / "geometry" / "facilities.geojson")["features"]]}),
        "railways.geojson": dumps(build_railways()),
        "roads.geojson": dumps(build_roads()),
    }
    bad = []
    for name, s in outputs.items():
        p = OUT / name
        if check:
            if not p.exists() or p.read_text() != s:
                bad.append(name)
        else:
            OUT.mkdir(parents=True, exist_ok=True)
            p.write_text(s)
            print(f"{name}: {len(s)/1e6:.2f} MB")
    if check:
        if bad:
            print("再生成の結果と一致しない:", ", ".join(bad))
            sys.exit(1)
        print("map/data は最新")


if __name__ == "__main__":
    main()
