#!/usr/bin/env python3
"""geography/ の地理データを検証する（RFC 0001 第12節）。

検証項目:
  - 形状：識別子（id, version）の一意性、GeoJSONの妥当性、predecessors/successors の参照
  - 主体：識別子の一意性、wiki 参照の実在
  - 帰属：区域・主体の参照、status/method の値、有効期間の順序と重なり、領主権の持分の合計
  - 典拠：wiki: の記事の実在、ext: の sources/<id>.json の実在と利用条件の記録
  - wiki の frontmatter の geo の識別子の実在
  - map/data が再生成の結果と一致すること（build_map.py --check）
未確定の区域はエラーにせず、基準年ごとに帰属の記録がない区域の数を報告する。

使い方: python scripts/validate_geography.py [--no-map]
"""
import json
import pathlib
import re
import subprocess
import sys

import shapely
import shapely.validation
from shapely.geometry import shape

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
WIKI = ROOT / "wiki"
STATUS = {"confirmed", "provisional", "draft", "undecided", "unknown"}
LEGAL = {"territory", "leased", "railway_zone", "port_zone", "concession", "foreign",
         "occupied", "mandate", "condominium", "legation_quarter", "special_zone"}
METHOD = {"stated", "estimated", "dice", "historical"}
REPORT_YEARS = (1868, 1890, 1914, 1937, 1940)

errors, warnings = [], []
err = errors.append
warn = warnings.append


def ykey(s):
    """期間の比較用：(年, 月, 日)。精度の低い値は欠けた部分を0とする。"""
    parts = [int(x) for x in str(s).split("-")]
    return tuple(parts + [0] * (3 - len(parts)))


def check_source(s, where):
    if s.startswith("wiki:"):
        if not (WIKI / s[5:]).exists():
            err(f"{where}: wiki 記事がない: {s}")
    elif s.startswith("ext:"):
        p = GEO / "sources" / f"{s[4:]}.json"
        if not p.exists():
            err(f"{where}: 外部データの記録がない: {s}")
    elif not re.fullmatch(r"[uepc]\d{3}", s):
        err(f"{where}: 典拠の表記が不正: {s}")


def main():
    # 外部データの記録
    for p in sorted((GEO / "sources").glob("*.json")):
        d = json.loads(p.read_text())
        for k in ("id", "name", "url", "license", "status", "checked"):
            if k not in d:
                err(f"sources/{p.name}: {k} がない")

    # 形状
    units = {}
    for layer in ("provinces", "districts", "territories", "zones", "foreign", "cities", "industry_zones", "facilities", "railways", "roads"):
        p = GEO / "geometry" / f"{layer}.geojson"
        fc = json.loads(p.read_text())
        for f in fc["features"]:
            pr = f["properties"]
            key = (pr["id"], pr.get("version", 1))
            if key in units:
                err(f"{layer}: 識別子の重複 {key}")
            units[key] = (layer, pr)
            if not re.fullmatch(r"(prov|dist|vil|zone|terr|rail|road)_[a-z0-9_]+", pr["id"]):
                err(f"{layer}: 識別子の形式 {pr['id']}")
            if f["geometry"] is not None:
                g = shape(f["geometry"])
                if not g.is_valid:
                    err(f"{layer}: 形状が不正 {pr['id']}: {shapely.validation.explain_validity(g)}")
            for s in pr.get("sources", []):
                check_source(s, f"{layer}:{pr['id']}")
    ids = {k[0] for k in units}
    for (uid, _), (layer, pr) in units.items():
        for k in ("predecessors", "successors"):
            for x in pr.get(k, []) or []:
                if x not in ids:
                    err(f"{layer}:{uid}: {k} の参照先がない {x}")

    # 主体
    ents = {}
    for p in sorted((GEO / "entities").glob("*.json")) if (GEO / "entities").exists() else []:
        for e in json.loads(p.read_text())["entities"]:
            if e["id"] in ents:
                err(f"entities: 識別子の重複 {e['id']}")
            ents[e["id"]] = e
            if e.get("wiki") and not (WIKI / e["wiki"]).exists():
                err(f"entities:{e['id']}: wiki 記事がない {e['wiki']}")

    # 帰属
    covered = {y: set() for y in REPORT_YEARS}
    for p in sorted((GEO / "assignments").glob("*.json")):
        doc = json.loads(p.read_text())
        attr = doc["attribute"]
        seen = set()
        for r in doc["records"]:
            tid = r["territory_id"]
            where = f"{p.name}:{tid}"
            if tid in seen:
                err(f"{where}: 同じ区域のレコードが二つある")
            seen.add(tid)
            if tid not in ids:
                err(f"{where}: 区域がない")
            hist = r["history"]
            for i, h in enumerate(hist):
                if h.get("status") not in STATUS:
                    err(f"{where}: status が不正 {h.get('status')}")
                if h.get("method") and h["method"] not in METHOD:
                    err(f"{where}: method が不正 {h['method']}")
                for s in h.get("sources", []):
                    check_source(s, where)
                if h.get("to") is not None and ykey(h["to"]) <= ykey(h["from"]) and h["to"] != h["from"]:
                    err(f"{where}: 期間が逆 {h['from']}〜{h['to']}")
                if i and ykey(h["from"]) < ykey(hist[i - 1]["from"]):
                    err(f"{where}: レコードが時系列順でない")
                if i:
                    prev = hist[i - 1]
                    if prev.get("to") is None:
                        err(f"{where}: 終わりのないレコードの後にレコードがある")
                    elif prev["to"] != h["from"] and not h.get("gap_allowed"):
                        err(f"{where}: 期間が途切れる・重なる {prev['to']} / {h['from']}")
                if attr == "lordship":
                    tot = sum(x.get("share", 1) for x in h["lordship"])
                    if abs(tot - 1) > 1e-6:
                        err(f"{where}: 持分の合計が1でない ({tot})")
                    for x in h["lordship"]:
                        if x["holder"] not in ents:
                            err(f"{where}: 主体がない {x['holder']}")
                    for y in REPORT_YEARS:
                        if ykey(h["from"])[0] <= y and (h.get("to") is None or y < ykey(h["to"])[0]):
                            covered[y].add(tid)
                elif attr == "legal_status":
                    if h[attr] not in LEGAL:
                        err(f"{where}: legal_status が不正 {h[attr]}")
                elif attr in ("administration", "first_instance_court", "taxation", "applicable_law", "fief_diet", "sovereignty"):
                    if h[attr] not in ents:
                        err(f"{where}: 主体がない {h[attr]}")
                elif attr == "province":
                    if h[attr] not in ids:
                        err(f"{where}: 国がない {h[attr]}")

    # wiki の geo
    for p in WIKI.rglob("*.md"):
        if "simulation-checkpoints" in p.parts:
            continue
        m = re.match(r"---\n(.*?)\n---", p.read_text(), re.S)
        if not m:
            continue
        g = re.search(r"^geo:\s*\[(.*?)\]", m.group(1), re.M)
        if g:
            for x in [y.strip() for y in g.group(1).split(",") if y.strip()]:
                if x not in ids and x not in ents:
                    err(f"wiki/{p.relative_to(WIKI)}: geo の識別子がない {x}")

    # map/data
    if "--no-map" not in sys.argv:
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_map.py"), "--check"], capture_output=True, text=True)
        if r.returncode:
            err("map/data: " + r.stdout.strip())

    # 報告
    def exists(pr, y):
        return ykey(pr.get("from", "0"))[0] <= y and (pr.get("to") is None or y < ykey(pr["to"])[0])
    for y in REPORT_YEARS:
        lord_units = {k[0] for k, (layer, pr) in units.items() if layer in ("districts", "territories", "zones") and exists(pr, y)}
        miss = sorted(lord_units - covered[y])
        print(f"{y}年に領主権の記録がない区域: {len(miss)}/{len(lord_units)}")
    for w in warnings:
        print("警告:", w)
    for e in errors:
        print("エラー:", e)
    print(f"errors: {len(errors)}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
