#!/usr/bin/env python3
"""国土地理院の標高タイル（dem_png、ズーム9）を取得し、日本の範囲の標高格子（Web メルカトル）を作る。

出力: geography/raw/gsi_dem/dem_z9.npz（elev: float32 [m]、海・データなしは NaN。x0, y0: 左上のタイル番号）
使い方: python scripts/fetch_dem.py
"""
import io
import math
import pathlib
import time
import urllib.error
import urllib.request

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "geography" / "raw" / "gsi_dem"
Z = 9
BBOX = (122.5, 23.5, 149.0, 46.0)  # 西・南・東・北（台湾は含まない）
UA = "historical-map-research/0.1"


def tile(lon, lat):
    n = 2 ** Z
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n)
    return x, y


def decode(img):
    a = np.asarray(img.convert("RGB")).astype(np.int64)
    v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(v < 2 ** 23, v, v - 2 ** 24).astype(np.float64) * 0.01
    h[v == 2 ** 23] = np.nan
    return h.astype(np.float32)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    x0, y0 = tile(BBOX[0], BBOX[3])
    x1, y1 = tile(BBOX[2], BBOX[1])
    W, H = (x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256
    elev = np.full((H, W), np.nan, dtype=np.float32)
    got = 0
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            url = f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/{Z}/{x}/{y}.png"
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                    img = Image.open(io.BytesIO(r.read()))
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    continue
                raise
            elev[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = decode(img)
            got += 1
            time.sleep(0.05)
    np.savez_compressed(OUT / "dem_z9.npz", elev=elev, x0=x0, y0=y0, z=Z)
    print(f"tiles: {got}, grid: {W}x{H}")


if __name__ == "__main__":
    main()
