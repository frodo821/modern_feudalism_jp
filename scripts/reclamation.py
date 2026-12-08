"""江戸末期の海岸線より外の陸地（埋立地・干拓地）を見つけ、年を付ける（作者承認、2026年12月）。build_geometry.py から使う。

郡の形状は現代の農業集落境界から作るため、海岸線は現代のもので、明治以後（戦後を含む）の埋立地・干拓地が1868年から陸になる。
江戸末期海岸線／水域データセット（CODH。輯製二十万分一図・伊能大図による）の陸地と比べ、外にはみ出す部分を取り出す。
  - 取り出す部分：はみ出しを幅150mで開いて（細い帯を除き、縮尺の違いによるずれを除く）、0.5km²以上の塊。
  - 江戸末期の陸地とほとんど重ならない（5%未満）陸の塊は、1920年の行政区域にもない（覆うのが5割未満）か、江戸末期の岸から
    3km 以内で最高点が12m 以下（国土地理院の標高）なら埋立地（運河で切り離された埋立の島など）として取り出し、
    それ以外は江戸末期のデータにない自然の島として陸のまま残す。
  - 取り出す塊から300m 以内のはみ出し（細い帯・小さな塊）もまとめて取り出す。
  - 取り出した後に江戸末期の陸から離れて残る切れ端（埋立地の先の防波堤・桟橋など）も、最高点が12m 以下なら取り出す
    （2ha 未満は岸から8km 以内、それ以上は3km 以内）。
  - 種別：
      after1920 … 1920年の行政区域（国土数値情報 N03）が覆うのが5割未満。戦後の埋立（夢の島・羽田沖・ポートアイランド・
                  関西空港・諫早湾など）や水域。陸にしない。
      dated     … 史実の主な干拓・築港の場所（DATED の点を含む塊）。その年から郡の形状に加える。塊に後の時代の部分を含むことがある。
      undated   … 年の分からない埋立地・干拓地。陸にしない（江戸末期の海岸線のまま）。
出力は build_geometry.py が geography/geometry/reclamation.geojson（記録）と郡の版に使う。
"""
import glob
import pathlib

import geopandas as gpd
import shapely

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "geography" / "raw"
CRS_M = 6677          # 距離・面積の計算用（平面直角座標系）
OPEN_M = 150          # 開きの幅（m）
MIN_KM2 = 0.5
ISLAND_OVERLAP = 0.05
ISLAND_MIN_KM2 = 0.02
ISLAND_NEAR_M = 3000   # 江戸末期の岸からこれ以内で
ISLAND_LOW_M = 12      # 最高点がこれ以下の塊は埋立地とみなす
SLIVER_M = 300
FRAG_NEAR_M = 8000     # 小さな切れ端（ISLAND_MIN_KM2 未満）はこれ以内なら除く
N03_MIN = 0.5
# 史実の主な干拓・築港：(名前, 経度, 緯度, 年, 注記)。点を含む塊をその年から陸にする
DATED = [
    ("宇品築港", 132.46, 34.355, 1889, "宇品築港（1884〜89年）の埋立地。"),
    ("大阪築港", 135.443, 34.658, 1903, "大阪築港（1897〜1903年の大桟橋）に伴う埋立地。大正・昭和の埋立を含む。"),
    ("尼崎・西成の臨海部", 135.40, 34.70, 1916, "大阪湾北岸の工場用地の埋立（大正期）。"),
    ("児島湾干拓（藤田組）", 133.895, 34.575, 1905, "藤田組の児島湾干拓（第1区1905年・第2区1912年）。戦後の区を含む近似。"),
    ("郡築新地（八代）", 130.572, 32.537, 1904, "八代郡の郡築新地の干拓（1900〜04年）。昭和の干拓を含む近似。"),
    ("三池港", 130.41, 33.01, 1908, "三池港（1902〜08年）の築港と埋立。"),
    ("名古屋港", 136.855, 35.089, 1907, "名古屋港（熱田港、1896〜1907年の第1期）の埋立地。大正・昭和の埋立を含む。"),
    ("鶴見・川崎の埋立（浅野）", 139.677, 35.491, 1920, "鶴見埋立組合（1913〜28年）の京浜の工場用地。"),
]


def edo_land():
    c = gpd.read_file(f"zip://{RAW / 'codh_edo_coast' / 'coast-polygon.zip'}!coast-polygon/coast-polygon.shp").to_crs(CRS_M)
    return shapely.union_all([shapely.make_valid(g).buffer(0) for g in c.geometry.values if g is not None])


def n03_land_1920():
    gs = []
    for z in sorted(glob.glob(str(RAW / "mlit_n03_1920" / "N03-200101_*_GML.zip"))):
        n = pathlib.Path(z).name[:-8]
        g = gpd.read_file(f"zip://{z}!{n}-g_AdministrativeBoundary.shp").set_crs(4612, allow_override=True).to_crs(CRS_M)
        gs.append(shapely.union_all(shapely.make_valid(g.geometry.values)))
    return shapely.union_all(gs)


class DemMax:
    """国土地理院の標高（ズーム9、約300m）で、形状の中の最高点を求める。"""

    def __init__(self):
        import numpy as np
        import pyproj
        d = np.load(RAW / "gsi_dem" / "dem_z9.npz")
        self.np, self.e, self.x0, self.y0, self.n = np, d["elev"], int(d["x0"]) * 256, int(d["y0"]) * 256, 2 ** int(d["z"]) * 256
        self.inv = pyproj.Transformer.from_crs(CRS_M, 4326, always_xy=True)

    def __call__(self, poly):
        np = self.np
        x0, y0, x1, y1 = poly.bounds
        xs, ys = np.meshgrid(np.arange(x0, x1 + 100, 100), np.arange(y0, y1 + 100, 100))
        xs, ys = xs.ravel(), ys.ravel()
        ok = shapely.contains_xy(poly, xs, ys)
        rp = poly.representative_point()
        xs, ys = np.r_[xs[ok], rp.x], np.r_[ys[ok], rp.y]
        lon, lat = self.inv.transform(xs, ys)
        lat = np.radians(lat)
        px = ((np.asarray(lon) + 180) / 360 * self.n - self.x0).astype(int)
        py = ((1 - np.log(np.tan(lat) + 1 / np.cos(lat)) / np.pi) / 2 * self.n - self.y0).astype(int)
        inb = (px >= 0) & (py >= 0) & (py < self.e.shape[0]) & (px < self.e.shape[1])
        v = self.e[py[inb], px[inb]]
        v = v[np.isfinite(v)]
        return float(v.max()) if len(v) else None


def find(units: gpd.GeoDataFrame, skip=()):
    """units（unit, geometry。EPSG:4326）から取り出す塊を返す。[(unit, 種別, 年, 名前, 注記, 形状4326, km²)]"""
    land = edo_land()
    l20 = n03_land_1920()
    shapely.prepare(land)
    shapely.prepare(l20)
    dem = DemMax()
    pts = gpd.GeoSeries(gpd.points_from_xy([d[1] for d in DATED], [d[2] for d in DATED]), crs=4326).to_crs(CRS_M)
    um = units.to_crs(CRS_M)
    out = []
    for uid, g in zip(um["unit"], um.geometry):
        if uid in skip:
            continue
        diff = g.difference(land)
        if diff.is_empty:
            continue
        op = diff.buffer(-OPEN_M).buffer(OPEN_M).intersection(diff)
        cand = [p for p in getattr(op, "geoms", [op]) if p.geom_type == "Polygon" and p.area >= MIN_KM2 * 1e6]
        # 江戸末期の陸とほとんど重ならない陸の塊：埋立の島か、江戸末期のデータにない自然の島か
        natural = []
        for c in getattr(g, "geoms", [g]):
            if c.area < ISLAND_MIN_KM2 * 1e6 or c.intersection(land).area / c.area >= ISLAND_OVERLAP:
                continue
            if c.intersection(l20).area / c.area < N03_MIN:
                cand.append(c)  # 1920年の行政区域にもない：人工島など
                continue
            hmax = dem(c)
            if c.distance(land) <= ISLAND_NEAR_M and hmax is not None and hmax <= ISLAND_LOW_M:
                cand.append(c)  # 岸に近く低く平らな塊：運河で切り離された埋立地
            else:
                natural.append(c)  # 自然の島として陸のまま
        nat = shapely.union_all(natural) if natural else None
        cand = [p if nat is None else p.difference(nat) for p in cand]
        # 取り出す塊に SLIVER_M 以内で接する細い部分・小さな部分もまとめて除く
        sel = diff.intersection(shapely.union_all(cand).buffer(SLIVER_M)) if cand else shapely.Polygon()
        if nat is not None:
            sel = sel.difference(nat)
        # 除いた後に江戸末期の陸から離れて残る低い切れ端（埋立地の先の防波堤・桟橋、小さな埋立の島）も除く
        rest = g.difference(sel)
        extra = []
        for c in getattr(rest, "geoms", [rest]):
            if c.geom_type != "Polygon" or c.is_empty or c.intersection(land).area / c.area >= ISLAND_OVERLAP:
                continue
            if nat is not None and c.intersection(nat).area / c.area >= 0.5:
                continue  # 自然の島
            small = c.area < ISLAND_MIN_KM2 * 1e6
            if c.distance(land) > (FRAG_NEAR_M if small else ISLAND_NEAR_M):
                continue
            hmax = dem(c)
            if hmax is not None and hmax > ISLAND_LOW_M:
                continue
            extra.append(c)
        if extra:
            sel = shapely.union_all([sel, *extra])
        if sel.is_empty:
            continue
        for p in getattr(sel, "geoms", [sel]):
            if p.geom_type != "Polygon" or p.area < 1:
                continue
            c20 = p.intersection(l20).area / p.area
            if c20 < N03_MIN:
                kind, year, name, note = "after1920", None, None, "1920年の行政区域にもない（戦後の埋立・水域など）。陸にしない。"
            else:
                hit = [d for d, q in zip(DATED, pts) if p.buffer(300).contains(q)]
                if hit:
                    kind, year, name, note = "dated", hit[0][3], hit[0][0], hit[0][4]
                else:
                    kind, year, name, note = "undated", None, None, "年の分からない埋立地・干拓地。陸にしない（江戸末期の海岸線のまま）。"
            out.append((uid, kind, year, name, note, p, round(p.area / 1e6, 2)))
    gs = gpd.GeoSeries([o[5] for o in out], crs=CRS_M).to_crs(4326)
    return [(*o[:5], g, o[6]) for o, g in zip(out, gs)]


def drop_fragments(geoms: dict, recl, skip=()):
    """簡略化の後、江戸末期の陸とほとんど重ならず、取り出した塊（recl）から SLIVER_M 以内にある切れ端を除く。
    geoms は {単位: 形状4326}。自然の島（取り出した塊から離れたもの）は残す。"""
    import numpy as np
    import pyproj
    land = edo_land()
    shapely.prepare(land)
    tr = pyproj.Transformer.from_crs(4326, CRS_M, always_xy=True)
    to_m = lambda g: shapely.transform(g, lambda c: np.column_stack(tr.transform(c[:, 0], c[:, 1])))
    rec = shapely.union_all([to_m(o[5]) for o in recl]).buffer(SLIVER_M)
    shapely.prepare(rec)
    out, n = {}, 0
    for u, g in geoms.items():
        if u in skip or g is None or g.is_empty:
            out[u] = g
            continue
        parts = list(getattr(g, "geoms", [g]))
        keep = []
        for p in parts:
            pm = to_m(p)
            if pm.area > 0 and rec.intersects(pm) and pm.intersection(land).area / pm.area < ISLAND_OVERLAP \
                    and pm.difference(rec).area / pm.area < 0.5:
                n += 1
                continue
            keep.append(p)
        if not keep:
            keep, n = parts, n - len(parts)  # 全部が切れ端なら残す
        out[u] = g if len(keep) == len(parts) else (shapely.MultiPolygon(keep) if len(keep) > 1 else keep[0])
    print("簡略化の後の切れ端を除いた：", n)
    return out


LAKE_MIN_KM2 = 0.1
LAKE_NAME = r"湖|沼|浦|潟|調整池"  # 農業集落の非認定地域（999）のうち湖面とみなす名前


def edo_lakes():
    """江戸末期の湖沼（CODH）。LAKE_MIN_KM2 以上。[(名前, 形状4326)]"""
    lk = gpd.read_file(RAW / "codh_edo_lake" / "lake_polygon.geojson")
    lk = lk[lk.geometry.notna()]
    lk["geometry"] = shapely.make_valid(lk.geometry.values)
    km2 = lk.to_crs(CRS_M).area / 1e6
    return [(n, g) for n, g, a in zip(lk["name"], lk.geometry, km2) if a >= LAKE_MIN_KM2]


def removed(year=None, lakes=True):
    """陸でない部分の和（geometry/reclamation.geojson と lakes.geojson から）。
    year を与えると、その年にまだ陸でない dated の塊も含める。"""
    import json
    from shapely.geometry import shape
    fc = json.loads((ROOT / "geography" / "geometry" / "reclamation.geojson").read_text())
    gs = [shape(f["geometry"]) for f in fc["features"]
          if f["properties"]["kind"] != "dated" or (year is not None and int(f["properties"]["from"]) > int(year))]
    if lakes:
        gs += [shape(f["geometry"]) for f in json.loads((ROOT / "geography" / "geometry" / "lakes.geojson").read_text())["features"]]
    return shapely.union_all(gs)
