#!/usr/bin/env python3
"""江戸末期の海岸線より外（陸にしない埋立地・干拓地）と湖沼を通る鉄道・道路の経路を引き直す。ダイスは使わず、ダイスの結果も変えない。

郡の海岸線を江戸末期のものにした（scripts/reclamation.py）ため、現代の地形で引いた経路の一部が海の上を通る。
geography/geometry/reclamation.geojson のうち陸にしない塊（after1920・undated）と lakes.geojson の湖沼を通れないマスとし、
経路がそこを通る所だけを、前後 PAD_KM 手前から最小コスト経路で引き直してつなぐ（ほかの部分と経由地はそのまま）。
費用の格子は元の推定と同じ（鉄道：Natural Earth の鉄道、道路：Natural Earth の道路と脇往還の宿場、高速国道：勾配を重くした格子）。
年の分かる塊（dated）は陸として扱う（その年より前に開業した線が通ることがある）。
湖沼は標高データでは平らな面のため、元の推定で湖を横切る経路があった（琵琶湖・サロマ湖・八郎潟など）。
浜名湖は通れるものとする（東海道線は弁天島の橋で湖口を渡り、東海道は今切の渡し）。
引き直すと大回りになる線（元の2倍超かつ8km超の延長）は、引き直さずに、元の経路の水上の部分を渡し（連絡船）の直線にする
（作者承認、2026年12月。琵琶湖・中海の渡しや、長浜–大津の鉄道連絡船〔1882〜89年〕にならう）。渡しの部分は距離に数えない。
鉄道で陸の部分が1km 未満になるものは鉄道連絡船（class ferry）とし、複線化・電化の年を外す（元の値は記録に残す）。
距離（km）と幹線の区間の位置（tracks の start・end・km）を引き直した経路で計り直す。需要・複線化・電化・改良のダイスはやり直さない。
台湾と連絡船は対象外。
出力：geography/geometry/railways.geojson・roads.geojson を書き換え、記録を geography/events/reroute_coast.json に書く。
"""
import json
import pathlib
import sys

import geopandas as gpd
import numpy as np
import shapely
from scipy import ndimage
from shapely.ops import substring

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import rail_routing as R  # noqa: E402
from roll_kosoku import GRADE_F  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
PAD_KM = 2.0
MIN_KM = 0.2  # これより短く触れるだけなら引き直さない
NE_ROADS = GEO / "raw" / "natural_earth_10m" / "ne_10m_roads.zip"
BBOX = (122, 23, 149, 46)
UNRESOLVED = []


PASSABLE_LAKES = {"浜名湖"}


def gone_union():
    r = gpd.read_file(GEO / "geometry" / "reclamation.geojson")
    lk = gpd.read_file(GEO / "geometry" / "lakes.geojson")
    return shapely.union_all(list(r[r["kind"] != "dated"].geometry.values) + list(lk[~lk["name"].isin(PASSABLE_LAKES)].geometry.values))


def mask(grid, polys):
    """塊の中に中心があるマス。"""
    m = np.zeros(grid.elev.shape, dtype=bool)
    for p in getattr(polys, "geoms", [polys]):
        x0, y0, x1, y1 = p.bounds
        r1, c0 = grid.rc(x0, y0)
        r0, c1 = grid.rc(x1, y1)
        r0, c0 = max(r0 - 1, 0), max(c0 - 1, 0)
        r1, c1 = min(r1 + 2, m.shape[0]), min(c1 + 2, m.shape[1])
        if r1 <= r0 or c1 <= c0:
            continue  # 格子の外
        rr, cc = np.mgrid[r0:r1, c0:c1]
        ll = np.array([grid.lonlat(r, c) for r, c in zip(rr.ravel(), cc.ravel())])
        if len(ll):
            m[rr.ravel(), cc.ravel()] |= shapely.contains_xy(p, ll[:, 0], ll[:, 1])
    return m


def block(cost, m):
    """塊のマスを通れなくする。塊で切り離された小さな陸のマス（10マス未満）も通れなくする（端の点がそこへ寄ると経路が引けないため）。"""
    out = np.where(m, np.inf, cost)
    lab0, _ = ndimage.label(np.isfinite(cost))
    lab1, n1 = ndimage.label(np.isfinite(out))
    size1 = np.bincount(lab1.ravel())
    size0 = np.bincount(lab0.ravel())
    small = np.zeros(n1 + 1, dtype=bool)
    for k in np.nonzero((size1 < 10) & (np.arange(n1 + 1) > 0))[0]:
        cell = np.argwhere(lab1 == k)[0]
        small[k] = size0[lab0[tuple(cell)]] > size1[k]
    out[small[lab1]] = np.inf
    return out


def rail_cost():
    g = R.Grid()
    ne = gpd.read_file(f"zip://{R.NE_RAIL}", bbox=BBOX)
    g.burn_history([x for gm in ne.geometry for x in getattr(gm, "geoms", [gm])])
    return g, g.cost()


def road_grid():
    g = R.Grid()
    ne = gpd.read_file(f"zip://{NE_ROADS}", bbox=BBOX)
    ref = [x for gm in ne.geometry for x in getattr(gm, "geoms", [gm])]
    posts = json.loads((GEO / "raw" / "posttowns" / "roads_posttowns.json").read_text())["routes"]
    for r in posts:
        st = [(s["lon"], s["lat"]) for s in r["stations"] if s["lon"] is not None]
        for a, b in zip(st[:-1], st[1:]):
            if R.length_km(shapely.LineString([a, b])) < 30:
                ref.append(shapely.LineString([a, b]))
    g.burn_history(ref)
    return g


def kosoku_cost(g):
    e = np.where(np.isnan(g.elev), 0, np.maximum(g.elev, 0))
    slope = (g.base - 1 - R.ALT_W * e) / R.SLOPE_W
    c = (1 + GRADE_F * R.SLOPE_W * slope + R.ALT_W * e) * g.cell_m / 1000.0
    cost = np.where(g.hist, c * R.HIST_F, c)
    cost[~np.isfinite(g.base)] = np.inf
    return cost


def intervals(line, gone):
    """経路が塊を通る区間（経路上の距離、度）。前後に PAD_KM を足して重なりをまとめる。"""
    inter = line.intersection(gone)
    if inter.is_empty:
        return []
    parts = [p for p in getattr(inter, "geoms", [inter]) if p.geom_type == "LineString" and R.length_km(p) >= MIN_KM]
    if not parts:
        return []
    deg_per_km = line.length / max(R.length_km(line), 1e-6)
    pad = PAD_KM * deg_per_km
    iv = sorted((max(min(line.project(shapely.Point(p.coords[0])), line.project(shapely.Point(p.coords[-1]))) - pad, 0),
                 min(max(line.project(shapely.Point(p.coords[0])), line.project(shapely.Point(p.coords[-1]))) + pad, line.length)) for p in parts)
    out = [list(iv[0])]
    for a, b in iv[1:]:
        if a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def reroute(geom, gone, grid, cost):
    """LineString か MultiLineString（2点の直線の部分は渡し船として触らない）。変えなければ None。"""
    if geom.geom_type == "MultiLineString":
        parts = [p if len(p.coords) <= 2 else (reroute_line(p, gone, grid, cost) or p) for p in geom.geoms]
        new = shapely.MultiLineString(parts)
        return None if new.equals(geom) else new
    return reroute_line(geom, gone, grid, cost)


def reroute_line(line, gone, grid, cost):
    iv = intervals(line, gone)
    if not iv:
        return None
    coords, pos = [], 0.0
    for a, b in iv:
        if a > pos:
            coords += list(substring(line, pos, a).coords)
        p, q = line.interpolate(a), line.interpolate(b)
        seg = None
        for mg in (40, 150):
            try:
                seg = list(grid.route([(p.x, p.y), (q.x, q.y)], cost, margin=mg).coords)
                break
            except ValueError:
                pass
        if seg is None:  # 陸の経路がない（島どうしなど）：元のまま
            UNRESOLVED.append(line)
            seg = list(substring(line, a, b).coords)
        # 端が陸にしない塊の中にあるときは、route が陸に寄せた点のままにする（同じ端を持つ線も同じ点に寄る）
        if a > 0:
            seg[0] = (p.x, p.y)
        if b < line.length:
            seg[-1] = (q.x, q.y)
        coords += seg if not coords else seg[1:]
        pos = b
    if pos < line.length:
        coords += list(substring(line, pos, line.length).coords)[1:]
    return shapely.LineString(coords)


FERRY_RATIO, FERRY_KM = 2.0, 8.0


def ferry_version(old, gone):
    """元の経路の、陸の部分をそのまま残し、水上の部分を2点の直線（渡し）にした MultiLineString。"""
    land = old.difference(gone)
    pieces = [x for x in getattr(land, "geoms", [land]) if x.geom_type == "LineString" and R.length_km(x) >= 0.3]
    pieces.sort(key=lambda x: old.project(shapely.Point(x.coords[0])))
    parts = []
    for i, x in enumerate(pieces):
        if i:
            a, b = parts[-1].coords[-1], x.coords[0]
            if a != b:
                parts.append(shapely.LineString([a, b]))
        parts.append(x)
    s, e = old.coords[0], old.coords[-1]
    if parts and parts[0].coords[0] != s:
        parts.insert(0, shapely.LineString([s, parts[0].coords[0]]))
    if parts and parts[-1].coords[-1] != e:
        parts.append(shapely.LineString([parts[-1].coords[-1], e]))
    return shapely.MultiLineString(parts) if parts else old


def is_detour(before, after):
    return after > FERRY_RATIO * before and after - before > FERRY_KM


def land_km(g):
    """距離（km）。MultiLineString の2点の直線（渡し船）は数えない（build_roads.py と同じ）。"""
    if g.geom_type == "MultiLineString":
        return sum(R.length_km(p) for p in g.geoms if len(p.coords) > 2)
    return R.length_km(g)


def main():
    gone = gone_union()
    shapely.prepare(gone)
    log = []
    # 鉄道
    rg, rc = rail_cost()
    rc = block(rc, mask(rg, gone))
    path = GEO / "geometry" / "railways.geojson"
    fc = json.loads(path.read_text())
    for f in fc["features"]:
        p = f["properties"]
        if p["id"].startswith("rail_tw") or p.get("class") == "ferry":
            continue
        old = shapely.geometry.shape(f["geometry"])
        new = reroute(old, gone, rg, rc)
        if new is None:
            continue
        before = p["km"]
        if p.get("tracks"):
            pts = [old.interpolate(t["start"], normalized=True) for t in p["tracks"]] + [old.interpolate(1.0, normalized=True)]
            fr = [new.project(x, normalized=True) for x in pts]
            fr[0], fr[-1] = 0.0, 1.0
            for i in range(1, len(fr)):
                fr[i] = max(fr[i], fr[i - 1])
            for t, a, b in zip(p["tracks"], fr[:-1], fr[1:]):
                t["start"], t["end"] = round(a, 4), round(b, 4)
                t["km"] = round(R.length_km(substring(new, a, b, normalized=True)), 1)
        ferry = not p.get("tracks") and is_detour(p["km"], land_km(new))
        extra = {}
        if ferry:
            new = ferry_version(old, gone)
            if land_km(new) < 1.0:
                # 陸の部分がほとんどない：鉄道連絡船にする（複線化・電化は当たらない。元の値は記録に残す）
                extra = {"class_before": p["class"], "double_from_before": p.get("double_from"), "electric_from_before": p.get("electric_from")}
                p["class"], p["double_from"], p["electric_from"] = "ferry", None, None
                p["note"] = p.get("note", "") + "経路のほとんどが湖・湾の上のため、鉄道連絡船とする。"
            else:
                p["note"] = p.get("note", "") + "湖・湾を渡る部分は渡し（連絡船）。"
        p["km"] = round(land_km(new), 1)
        f["geometry"] = shapely.geometry.mapping(new)
        log.append({"id": p["id"], "name": p.get("route") or p["name"], "layer": "railways", "ferry": ferry, **extra, "km_before": before, "km_after": p["km"],
                    "on_removed_km_before": round(R.length_km(old.intersection(gone)) if not old.intersection(gone).is_empty else 0, 1)})
    path.write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")) + "\n")
    # 道路
    dg = road_grid()
    m = mask(dg, gone)
    dc = block(dg.cost(), m)
    kc = block(kosoku_cost(dg), m)
    path = GEO / "geometry" / "roads.geojson"
    fc = json.loads(path.read_text())
    for f in fc["features"]:
        p = f["properties"]
        if p["id"].startswith("road_tw"):
            continue
        old = shapely.geometry.shape(f["geometry"])
        new = reroute(old, gone, dg, kc if p["class"] == "kosoku" else dc)
        if new is None:
            continue
        before = p["km"]
        ferry = old.geom_type == "LineString" and is_detour(p["km"], land_km(new))
        if ferry:
            new = ferry_version(old, gone)
            p["note"] = p.get("note", "") + "湖・湾を渡る部分は渡し。"
        p["km"] = round(land_km(new), 1)
        f["geometry"] = shapely.geometry.mapping(new)
        log.append({"id": p["id"], "name": p["name"], "layer": "roads", "ferry": ferry, "km_before": before, "km_after": p["km"],
                    "on_removed_km_before": round(R.length_km(old.intersection(gone)) if not old.intersection(gone).is_empty else 0, 1)})
    path.write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")) + "\n")
    summ = {}
    for x in log:
        s = summ.setdefault(x["layer"], {"features": 0, "km_before": 0.0, "km_after": 0.0})
        s["features"] += 1
        s["km_before"] += x["km_before"]
        s["km_after"] += x["km_after"]
    summ = {k: {kk: round(vv, 1) for kk, vv in v.items()} for k, v in summ.items()}
    (GEO / "events" / "reroute_coast.json").write_text(json.dumps({
        "description": "江戸末期の海岸線より外と湖沼を通る経路の引き直し（scripts/reroute_coast.py）。ダイスの結果は変えない。",
        "summary": summ, "features": log}, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(summ, ensure_ascii=False), "引けなかった区間", len(UNRESOLVED))
    for x in sorted(log, key=lambda x: -(x["km_after"] - x["km_before"]))[:15]:
        print(x["layer"], x["id"], x["name"], x["km_before"], "→", x["km_after"])


if __name__ == "__main__":
    main()
