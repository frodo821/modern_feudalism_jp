#!/usr/bin/env python3
"""台湾の鉄道の推定に使う外部データを取得する。

- 標高：AWS Terrain Tiles（terrarium 形式、ズーム9）。国土地理院の標高タイルは台湾を含まないため。
  出力 geography/raw/terrarium_tw/dem_z9.npz（rail_routing.Grid と同じ形式。海・0m以下は NaN）
- 地名：GeoNames の台湾の地名（TW.zip、CC BY 4.0）。出力 geography/raw/geonames_tw/TW.zip
どちらも MANIFEST.json に URL・大きさ・sha256 を記録する。
使い方: python scripts/fetch_taiwan_data.py
"""
import hashlib
import io
import json
import math
import pathlib
import time
import urllib.request

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "geography" / "raw"
Z = 9
BBOX = (119.3, 21.8, 122.1, 25.4)  # 西・南・東・北（台湾本島と澎湖）
UA = "historical-map-research/0.1"
TERRARIUM = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
GEONAMES = "https://download.geonames.org/export/dump/TW.zip"


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
        return r.read()


def tile(lon, lat):
    n = 2 ** Z
    return int((lon + 180) / 360 * n), int((1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n)


def main():
    out = RAW / "terrarium_tw"
    out.mkdir(parents=True, exist_ok=True)
    x0, y0 = tile(BBOX[0], BBOX[3])
    x1, y1 = tile(BBOX[2], BBOX[1])
    elev = np.full(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.nan, dtype=np.float32)
    files = []
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            url = TERRARIUM.format(z=Z, x=x, y=y)
            b = get(url)
            a = np.asarray(Image.open(io.BytesIO(b)).convert("RGB")).astype(np.float64)
            h = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
            h[h <= 0] = np.nan
            elev[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = h
            files.append({"file": f"{Z}/{x}/{y}.png", "url": url, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()})
            time.sleep(0.05)
    np.savez_compressed(out / "dem_z9.npz", elev=elev, x0=x0, y0=y0, z=Z)
    (out / "MANIFEST.json").write_text(json.dumps({"id": "aws_terrain_tiles", "version": "terrarium z9", "files": files}, ensure_ascii=False, indent=2) + "\n")
    print("tiles", len(files), elev.shape)

    gout = RAW / "geonames_tw"
    gout.mkdir(parents=True, exist_ok=True)
    b = get(GEONAMES)
    (gout / "TW.zip").write_bytes(b)
    (gout / "MANIFEST.json").write_text(json.dumps({"id": "geonames_tw", "version": time.strftime("%Y-%m-%d"),
                                                    "files": [{"file": "TW.zip", "url": GEONAMES, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}]},
                                                   ensure_ascii=False, indent=2) + "\n")
    print("geonames", len(b))


if __name__ == "__main__":
    main()
