#!/usr/bin/env python3
"""標高から鉄道の経路を推定する（最小コスト経路）。

コスト（格子1マスを通る費用）= 距離 ×（1 + SLOPE_W × 傾斜 + ALT_W × 標高）× 史実の路線の近くなら HIST_F
  - 傾斜：隣のマスとの標高差の最大値 ÷ マスの大きさ（地形の険しさの目安で、線路の勾配そのものではない）
  - 海・データなしは通れない
  - 現代の主要な鉄道（Natural Earth 1:10m、パブリックドメイン）から HIST_R マス以内は HIST_F 倍（史実の経路を参照）。
    国土数値情報の鉄道時系列データは非商用の条件があるため使わない
格子は標高タイル（ズーム9）を DOWN 倍に間引いたもの（約600m）。経由地を順に結ぶ。
"""
import math
import pathlib

import numpy as np
import shapely
from skimage.graph import MCP_Geometric
from scipy import ndimage

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEM = ROOT / "geography" / "raw" / "gsi_dem" / "dem_z9.npz"
DEM_TW = ROOT / "geography" / "raw" / "terrarium_tw" / "dem_z9.npz"  # 台湾（AWS Terrain Tiles。fetch_taiwan_data.py）
NE_RAIL = ROOT / "geography" / "raw" / "natural_earth_10m" / "ne_10m_railroads.zip"
DOWN = 2
SLOPE_W = 40.0
ALT_W = 0.0008
HIST_F = 0.35
HIST_R = 1


class Grid:
    def __init__(self, dem=DEM):
        d = np.load(dem)
        e = d["elev"]
        h, w = e.shape[0] // DOWN * DOWN, e.shape[1] // DOWN * DOWN
        e = e[:h, :w].reshape(h // DOWN, DOWN, w // DOWN, DOWN)
        land = np.isfinite(e).sum(axis=(1, 3))
        self.elev = np.where(land * 2 >= DOWN * DOWN, np.nansum(np.where(np.isfinite(e), e, 0), axis=(1, 3)) / np.maximum(land, 1), np.nan).astype(np.float32)
        self.x0, self.y0, self.z = int(d["x0"]), int(d["y0"]), int(d["z"])
        self.px = 256 // DOWN  # 1タイルあたりのマス数
        self.n = 2 ** self.z * self.px
        H, W = self.elev.shape
        rows = np.arange(H)
        lat = np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * (self.y0 * self.px + rows + 0.5) / self.n))))
        self.cell_m = (40075016.686 * np.cos(np.radians(lat)) / self.n)[:, None] * np.ones((1, W))
        e2 = np.where(np.isnan(self.elev), 0, self.elev)
        dmax = np.zeros_like(e2)
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            dmax = np.maximum(dmax, np.abs(e2 - np.roll(np.roll(e2, dy, 0), dx, 1)))
        slope = dmax / self.cell_m
        self.base = 1 + SLOPE_W * slope + ALT_W * np.maximum(e2, 0)
        self.base[np.isnan(self.elev)] = np.inf
        self.hist = np.zeros_like(self.base, dtype=bool)

    def rc(self, lon, lat):
        x = (lon + 180) / 360 * self.n - self.x0 * self.px
        y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * self.n - self.y0 * self.px
        return int(y), int(x)

    def lonlat(self, r, c):
        x = (c + 0.5 + self.x0 * self.px) / self.n
        y = (r + 0.5 + self.y0 * self.px) / self.n
        return x * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y))))

    def burn_history(self, lines):
        for ln in lines:
            coords = np.asarray(ln.coords)
            for (a, b), (c, d) in zip(coords[:-1], coords[1:]):
                r0, c0 = self.rc(a, b)
                r1, c1 = self.rc(c, d)
                k = max(abs(r1 - r0), abs(c1 - c0), 1)
                rr = np.linspace(r0, r1, k + 1).round().astype(int)
                cc = np.linspace(c0, c1, k + 1).round().astype(int)
                ok = (rr >= 0) & (rr < self.hist.shape[0]) & (cc >= 0) & (cc < self.hist.shape[1])
                self.hist[rr[ok], cc[ok]] = True
        if HIST_R:
            self.hist = ndimage.binary_dilation(self.hist, iterations=HIST_R)

    def cost(self):
        c = self.base * self.cell_m / 1000.0
        return np.where(self.hist, c * HIST_F, c)

    def snap(self, rc, cost):
        """海の上の点を、近い陸のマスへ寄せる。"""
        r, c = rc
        if np.isfinite(cost[r, c]):
            return rc
        for k in range(1, 30):
            win = cost[max(r - k, 0):r + k + 1, max(c - k, 0):c + k + 1]
            idx = np.argwhere(np.isfinite(win))
            if len(idx):
                i = idx[np.argmin(((idx - [min(k, r), min(k, c)]) ** 2).sum(1))]
                return (max(r - k, 0) + i[0], max(c - k, 0) + i[1])
        raise ValueError("陸に寄せられない")

    def route(self, pts, cost=None, margin=60):
        """経由地（lon, lat）を順に結ぶ経路を LineString（経度緯度）で返す。"""
        cost = self.cost() if cost is None else cost
        out = []
        for (a, b) in zip(pts[:-1], pts[1:]):
            s, t = self.snap(self.rc(*a), cost), self.snap(self.rc(*b), cost)
            r0, r1 = max(min(s[0], t[0]) - margin, 0), min(max(s[0], t[0]) + margin, cost.shape[0])
            c0, c1 = max(min(s[1], t[1]) - margin, 0), min(max(s[1], t[1]) + margin, cost.shape[1])
            sub = cost[r0:r1, c0:c1]
            m = MCP_Geometric(sub, fully_connected=True)
            m.find_costs([(s[0] - r0, s[1] - c0)], [(t[0] - r0, t[1] - c0)])
            path = m.traceback((t[0] - r0, t[1] - c0))
            seg = [self.lonlat(r + r0, c + c0) for r, c in path]
            out += seg if not out else seg[1:]
        line = shapely.LineString(out)
        return line.simplify(0.003)


def length_km(line):
    import pyproj
    g = pyproj.Geod(ellps="GRS80")
    return g.geometry_length(line) / 1000
