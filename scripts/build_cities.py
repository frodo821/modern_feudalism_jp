#!/usr/bin/env python3
"""都市の市域（の広がり）を、1920年と1950年の市区町村界から作る（作者承認の方針、2026年12月）。

方法（史実の市制の市域を都市の広がりの近似として使う。本世界線の法的な「市」かどうかは別の属性で、未定）:
  - 1920年の市（東京・大阪などの区は市にまとめる。北海道の区も含む）の範囲を、その市の1920年の市域とする。
    市の始まりは1920年のデータの存続期間の始まり（多くは1889年の市制）。
  - 1950年の市の範囲にある1920年の町村のうち、存続期間が1937年末までに終わったもの（市への編入など）を加えた範囲を、
    1937年ごろの市域とする。加える町村が終わった最後の年を、市域が広がった年とする（近似。町村どうしの合併を経て
    1938年以後に市に入った町村を含みうる）。
  - 1920年に市でなく、1937年までに市になった都市は、同名の町・村が1937年までに終わったものに限り、その年から置く。
  - 海岸線は江戸末期のもの：各版の始まりの年に陸でない埋立地・干拓地（scripts/reclamation.py）を除く。
  - 京（zone_kyo）は既にあるため除く。江戸（東京）は宗家領の範囲（東京府）にとどまる。
出力: geography/geometry/cities.geojson（zone_city_<1950年の市区町村コード>）

使い方: python scripts/build_cities.py
"""
import json
import pathlib
import zipfile

import geopandas as gpd
import pandas as pd
import shapely

import reclamation as REC

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
RAW = GEO / "raw" / "mlit_n03_1920"
CUT = pd.Timestamp("1937-12-31")
SIMPLIFY = 0.0003
PREC = 5
SKIP = {"京都市"}  # 京（zone_kyo）


def read(prefix, n):
    z = RAW / f"{prefix}_{n:02d}_GML.zip"
    shp = next(x for x in zipfile.ZipFile(z).namelist() if x.endswith(".shp"))
    g = gpd.read_file(f"zip://{z}!{shp}").set_crs(4612, allow_override=True).to_crs(4326)
    g["geometry"] = shapely.make_valid(g.geometry.values)
    return g


def city_name(r, pref):
    gun, name = r["N03_003"], r["N03_004"]
    if isinstance(gun, str) and gun.endswith("市"):
        return gun
    if not isinstance(gun, str) and isinstance(name, str):
        if name.endswith("市"):
            return name
        if name.endswith("区"):
            # 1950年の東京の区部は東京市。北海道の1920年の区（札幌区など）は1922年に市となるので市と同じ都市として扱う
            return "東京市" if pref == 13 else name[:-1] + "市"
    return None


def main():
    feats, gone = [], {}
    for n in range(1, 48):
        a = read("N03-200101", n)
        b = read("N03-501001", n)
        a["city"] = [city_name(r, n) for _, r in a.iterrows()]
        b["city"] = [city_name(r, n) for _, r in b.iterrows()]
        a["end"] = pd.to_datetime(a["N03_006"], errors="coerce")
        a["start"] = pd.to_datetime(a["N03_005"], errors="coerce")
        rp = a.geometry.representative_point()
        pref = a["N03_001"].dropna().iloc[0]
        for cname, grp in b[b["city"].notna()].groupby("city"):
            if cname in SKIP:
                continue
            area50 = shapely.union_all(grp.geometry.values)
            codes = grp["N03_007"].dropna().astype(str)
            codes = codes[~codes.str.endswith("000")]
            code = codes.iloc[0] if len(codes) else f"{n:02d}x{sorted(b['city'].dropna().unique()).index(cname):02d}"
            if cname == "東京市":
                code = "13100"
            inside = a[shapely.contains_xy(area50.buffer(0.0005), rp.x.values, rp.y.values)]
            core = inside[inside["city"] == cname]
            added = inside[(inside["city"] != cname) & inside["end"].notna() & (inside["end"] <= CUT)]
            fid = f"zone_city_{code}"
            base = {"name": cname.removesuffix("市") if cname != "東京市" else "江戸", "pref": pref, "status": "provisional",
                    "method": "historical", "geometry_method": "estimated", "sources": ["ext:mlit_n03_1920"]}
            versions = []
            if not core.empty:
                start = core["start"].min()
                frm = str(start.year) if pd.notna(start) else "1889"
                g1 = shapely.union_all(core.geometry.values)
                if not added.empty:
                    y2 = str(added["end"].max().year)
                    g2 = shapely.union_all(list(core.geometry.values) + list(added.geometry.values))
                    versions = [(frm, y2, g1, "1920年の市域。"), (y2, None, g2, f"1937年までに編入された町村を加えた市域（最後の編入 {y2}年）。")]
                else:
                    versions = [(frm, None, g1, "1920年の市域（1937年まで変わらない）。")]
            elif not added.empty and not added[added["N03_004"].isin({cname[:-1] + "町", cname[:-1] + "村"})].empty:
                # 1920年以後に市となった都市：同名の町・村が1937年までに終わったものに限る（1938年以後の市制を除く）
                y1 = str(added[added["N03_004"].isin({cname[:-1] + "町", cname[:-1] + "村"})]["end"].min().year)
                versions = [(y1, None, shapely.union_all(added.geometry.values), f"1920年以後に市となった都市（{y1}年ごろ）。1937年までに終わった町村の範囲。")]
            for v, (f, t, gm, note) in enumerate(versions, 1):
                if f not in gone:
                    gone[f] = REC.removed(f)
                gm = shapely.make_valid(gm).difference(gone[f])
                gm = shapely.set_precision(shapely.make_valid(gm.simplify(SIMPLIFY, preserve_topology=True)), 10 ** -PREC)
                if gm.geom_type == "GeometryCollection":
                    gm = shapely.make_valid(shapely.union_all([x for x in shapely.get_parts(gm) if x.geom_type in ("Polygon", "MultiPolygon")]))
                if gm.is_empty:
                    continue
                note2 = note + ("宗家領の首府。市域は宗家領（東京府）の境で止まる。" if cname == "東京市" else "") + \
                    "史実の市制の市域を都市の広がりの近似として使う（本世界線の法的な市かどうかは未定）。"
                feats.append({"type": "Feature", "id": fid, "properties": dict(base, id=fid, version=v, **{"from": f, "to": t}, note=note2),
                              "geometry": shapely.geometry.mapping(gm)})
        print(n, pref, sum(1 for f in feats if f["properties"]["pref"] == pref))
    fc = {"type": "FeatureCollection", "license": "CC BY-SA 4.0",
          "attribution": "「国土数値情報（行政区域データ）」（国土交通省）を加工", "features": feats}
    (GEO / "geometry" / "cities.geojson").write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")))
    ids = {f["properties"]["id"] for f in feats}
    print(f"cities: {len(ids)} 都市, {len(feats)} 版")


if __name__ == "__main__":
    main()
