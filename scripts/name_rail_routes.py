#!/usr/bin/env python3
"""支線・地域線の系統に正式な名前をつける（作者承認の規則、2026年12月）。ダイスは使わない。

規則
  - 系統の両端の拠点：村・施設・炭田等の拠点は、8km 以内の町・都市の名前に置き換える。名前の末尾の「町」「村」は落とす。
    両端の順は、重みの大きい拠点が先（同じなら西が先）。
  - 帝国の線：
      40km 以上で両端の国が違えば、国の略称2字（武総線・播但線。上野と下野は両毛線）。略称が同じなら次の規則。
      15km 以上なら、両端の町の頭文字（八高線・水郡線。大・小・上・下・中・東・西・南・北・新で始まる名前は2字目）。
      15km 未満なら、先の端（ほかの線とつながらない側）の町の名前（初瀬線）。
  - 領国政府の線：会社名は「〇〇領国鉄道」（〇〇は家の本拠）。線の名前は帝国の線と同じ規則（国の略称は使わない）。
  - 民間の線：
      北海道の領主系・共同出資会社は国ごとの「〇〇拓殖鉄道」（〇〇は国名）、線の名前は帝国の線と同じ規則（国の略称は使わない）。
      ほかは系統ごとに一社とし、会社名は両端の町の頭文字＋「鉄道」（開業時から電化なら「電気鉄道」）。15km 未満は先の端の町の名前＋「鉄道」。
  - 台湾：拠点名を GeoNames の漢字表記に置き換える（末尾の市・區・鎮・鄉・里・村は落とす）。総督府鉄道は帝国の線と同じ規則、
    民間は製糖会社が「〇〇製糖」、特許会社が「〇〇鉄道」（〇〇は両端の頭文字）。
  - 名前が重なるときは、両端の町の名前をつないだ形にする。
出力：railways.geojson の支線の地物の route（表示名）と company（会社名、帝国は「帝国鉄道」「台湾総督府鉄道」）、
  台湾の支線の区間名。対照表は geography/events/route_names.json
使い方：python scripts/name_rail_routes.py（電化の判定の後）
"""
import json
import math
import pathlib
import pickle
import re
import zipfile
from collections import defaultdict

import numpy as np
import pandas as pd
import shapely
from scipy.spatial import cKDTree
from shapely.geometry import shape

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
ABBR = {"山城": "城", "大和": "和", "河内": "河", "和泉": "泉", "摂津": "摂", "伊賀": "伊", "伊勢": "勢", "志摩": "志", "尾張": "尾", "三河": "三",
        "遠江": "遠", "駿河": "駿", "伊豆": "豆", "甲斐": "甲", "相模": "相", "武蔵": "武", "安房": "房", "上総": "総", "下総": "総", "常陸": "常",
        "近江": "江", "美濃": "濃", "飛騨": "飛", "信濃": "信", "上野": "上", "下野": "野", "磐城": "磐", "岩代": "岩", "陸前": "陸", "陸中": "陸",
        "陸奥": "奥", "羽前": "羽", "羽後": "羽", "出羽": "羽", "若狭": "若", "越前": "越", "加賀": "加", "能登": "能", "越中": "越", "越後": "越",
        "佐渡": "佐", "丹波": "丹", "丹後": "丹", "但馬": "但", "因幡": "因", "伯耆": "伯", "出雲": "雲", "石見": "石", "隠岐": "隠", "播磨": "播",
        "美作": "作", "備前": "備", "備中": "備", "備後": "備", "安芸": "芸", "周防": "防", "長門": "長", "紀伊": "紀", "淡路": "淡", "阿波": "阿",
        "讃岐": "讃", "伊予": "予", "土佐": "土", "筑前": "筑", "筑後": "筑", "豊前": "豊", "豊後": "豊", "肥前": "肥", "肥後": "肥", "日向": "日",
        "大隅": "隅", "薩摩": "薩", "壱岐": "壱", "対馬": "対", "渡島": "渡", "後志": "後", "石狩": "石", "天塩": "塩", "北見": "北", "胆振": "胆",
        "日高": "日", "十勝": "勝", "釧路": "釧", "根室": "根", "千島": "千"}
SKIP = set("大小上下中東西南北新")
SEAT = {"徳川宗家": "江戸"}  # 藩の記録がない家の本拠
TW_RENAME = {"高雄": "打狗"}  # 台湾：幹線の経由地の表記にそろえる


def tw_clean(nm):
    nm = nm[:-1] if len(nm) > 2 and nm[-1] in "市區区鎮鄉里村" else nm
    return TW_RENAME.get(nm, nm)
CJK = re.compile(r"^[一-鿿]{2,6}$")


def short(nm):
    nm = re.sub(r"[（(].*?[）)]", "", nm)
    return nm[:-1] if len(nm) > 2 and nm[-1] in "町村" else nm


def initial(nm):
    return nm[1] if len(nm) >= 2 and nm[0] in SKIP else nm[0]


def main():
    fc = json.loads((GEO / "geometry" / "railways.geojson").read_text())
    feats = {f["properties"]["id"]: f for f in fc["features"]}
    df, _ = pickle.loads((GEO / "raw" / "cache_branch_candidates.pkl").read_bytes())
    lines = {l["id"]: l for l in json.loads((GEO / "events" / "branch_rolls.json").read_text())["lines"]}
    tw = json.loads((GEO / "events" / "taiwan_rail_rolls.json").read_text())
    houses = {e["name"]: e for p in (GEO / "entities").glob("*houses.json") for e in json.loads(p.read_text())["entities"]}
    provs = [(f["properties"]["name"], shape(f["geometry"])) for f in json.loads((GEO / "geometry" / "provinces.geojson").read_text())["features"]
             if int(str(f["properties"]["from"])[:4]) <= 1937 and (f["properties"].get("to") is None or int(str(f["properties"]["to"])[:4]) > 1937)]
    for _, g in provs:
        shapely.prepare(g)

    # 本土・北海道の拠点：名前と、町・都市への置き換え
    kx = math.cos(math.radians(36)) * 111
    big = df[df.type.isin(["city", "town"])]
    tbig = cKDTree(np.c_[big.x * kx, big.y * 111])

    def town_name(i):
        r = df.loc[i]
        if r.type in ("city", "town"):
            return short(r["name"])
        d, j = tbig.query((r.x * kx, r.y * 111))
        return short(big.iloc[j]["name"] if d <= 8 else r["name"])

    def province(x, y):
        p = shapely.Point(x, y)
        for nm, g in provs:
            if g.contains(p):
                return nm
        return None

    # 台湾の拠点：GeoNames の漢字
    gn = pd.read_csv(zipfile.ZipFile(GEO / "raw" / "geonames_tw" / "TW.zip").open("TW.txt"), sep="\t", header=None, low_memory=False)
    gn = gn[gn[6] == "P"]
    kanji, kpts, kname, loc = {}, [], [], {}
    for _, r in gn.iterrows():
        loc.setdefault(r[1], (r[5], r[4]))
        alts = [a for a in str(r[3]).split(",") if CJK.match(a)]
        if alts and r[1] not in kanji:
            a = alts[0]
            kanji[r[1]] = a[:-1] if len(a) > 2 and a[-1] in "市區鎮鄉里村" else a
            kpts.append((r[5] * 102, r[4] * 111)); kname.append(kanji[r[1]])
    tk = cKDTree(np.array(kpts))
    for nm, (x, y) in loc.items():  # 漢字のない地名は、3km 以内の漢字のある地名で代える
        if nm not in kanji:
            d, j = tk.query((x * 102, y * 111))
            if d <= 3:
                kanji[nm] = kname[j]

    # 区間 → 系統、系統ごとの両端
    deg = defaultdict(int)  # 本土・北海道の網での拠点の次数
    for l in lines.values():
        for n in l["nodes"]:
            deg[n] += 1
    routes = defaultdict(list)
    for f in fc["features"]:
        p = f["properties"]
        if p["class"] == "branch":
            routes[p["route_id"]].append(p["id"])

    used = defaultdict(set)  # 名前空間（会社）ごとの線の名前
    out = {}

    def unique(space, cands):
        for c in cands:
            if c not in used[space]:
                used[space].add(c)
                return c
        c = cands[-1]
        k = 2
        while f"{c}（{k}）" in used[space]:
            k += 1
        used[space].add(f"{c}（{k}）")
        return f"{c}（{k}）"

    tw_nodes = None
    for rid in sorted(routes):
        secs = routes[rid]
        p0 = feats[secs[0]]["properties"]
        km = sum(feats[s]["properties"]["km"] for s in secs)
        kind = p0["owners"][0]["kind"]
        owner = p0["owners"][0]["owner"]
        taiwan = p0["id"].startswith("rail_twbr")
        # 両端
        cnt = defaultdict(int)
        if taiwan:
            if tw_nodes is None:
                tw_nodes = {b["id"]: b for b in tw["branch"]}
            names_of = {}
            for s in secs:
                b = tw_nodes[s]
                a_nm, b_nm = feats[s]["properties"]["name"].split("–", 1)
                names_of[b["a"]], names_of[b["b"]] = a_nm, b_nm
                cnt[b["a"]] += 1; cnt[b["b"]] += 1
            ends = [v for v, c in cnt.items() if c == 1] or list(cnt)[:2]
            ends = ends[:1] + ends[-1:] if len(ends) > 1 else ends * 2
            nm = [tw_clean(kanji.get(names_of[v], names_of[v])) for v in ends]
            far = nm[-1]
            space = "台湾総督府鉄道" if kind == "imperial" else None
        else:
            for s in secs:
                for n in lines[s]["nodes"]:
                    cnt[n] += 1
            ends = [v for v, c in cnt.items() if c == 1] or list(cnt)[:2]
            if len(ends) > 2:
                pts = np.array([(df.x[v], df.y[v]) for v in ends])
                dd = ((pts[:, None] - pts[None]) ** 2).sum(-1)
                i, j = np.unravel_index(dd.argmax(), dd.shape)
                ends = [ends[i], ends[j]]
            if len(ends) == 1:
                ends = ends * 2
            ends.sort(key=lambda v: (-df.w[v], df.x[v]))
            nm = [town_name(v) for v in ends]
            far_v = min(ends, key=lambda v: deg[v])
            far = town_name(far_v)
        if nm[0] == nm[-1] and not taiwan:
            nm = [short(df["name"][v]) for v in ends]
        ini = initial(nm[0]) + initial(nm[-1])
        full = nm[0] + nm[-1]

        def line_name(use_prov):
            c = []
            if use_prov and km >= 40 and not taiwan:
                pa, pb = (province(df.x[v], df.y[v]) for v in ends)
                if pa and pb and pa != pb:
                    if {pa, pb} == {"上野", "下野"}:
                        c.append("両毛線")
                    elif ABBR.get(pa) != ABBR.get(pb):
                        c.append(ABBR[pa] + ABBR[pb] + "線")
            if km >= 15:
                c += [ini + "線", full + "線"]
            else:
                c += [far + "線", full + "線"]
            return c

        if kind == "imperial":
            company = "台湾総督府鉄道" if taiwan else "帝国鉄道"
            line = unique(company, line_name(not taiwan))
            disp = line
        elif kind == "fief":
            hname = re.search(r"（(.+)）", owner).group(1)
            h = houses.get(hname, {})
            seat = ""
            if h.get("ryobun"):
                rb = h["ryobun"][0]
                m = re.search(r"（(.+?)領?）", rb)
                seat = m.group(1) if m else (re.sub(r"藩$", "", rb)[2:] or rb[:2])
            if not seat and hname in SEAT:
                seat = SEAT[hname]
            if not seat:
                m = re.search(r"（(.+)）", hname)
                seat = m.group(1) if m else hname.replace("家", "")
            company = f"{seat}領国鉄道"
            line = unique(company, line_name(False))
            disp = f"{company} {line}"
        elif owner.startswith("民間（領主系・共同出資会社）"):
            pv = province(df.x[ends[0]], df.y[ends[0]]) or "北海道"
            company = f"{pv}拓殖鉄道"
            line = unique(company, line_name(False))
            disp = f"{company} {line}"
        elif taiwan and "製糖" in owner:
            company = unique("会社", [f"{initial(nm[0])}{initial(nm[-1])}製糖", f"{full}製糖"])
            line = unique(company, line_name(False))
            disp = f"{company} {line}"
        else:
            elec = feats[secs[0]]["properties"].get("electric_from")
            first = min(int(feats[s]["properties"]["from"]) for s in secs)
            kindname = "電気鉄道" if elec and int(elec) <= first else "鉄道"
            base = [far + kindname, full + kindname] if km < 15 else [ini + kindname, full + kindname]
            company = unique("会社", base)
            line = None
            disp = company
        out[rid] = {"route": disp, "company": company, "line": line, "km": round(km, 1), "kind": kind, "ends": nm, "old": p0.get("route")}
        for s in secs:
            pr = feats[s]["properties"]
            pr["route"], pr["company"] = disp, company
            if taiwan:
                a_nm, b_nm = pr["name"].split("–", 1)
                pr["name"] = f"{tw_clean(kanji.get(a_nm, a_nm))}–{tw_clean(kanji.get(b_nm, b_nm))}"
                pr["note"] = pr["note"].replace("拠点名は GeoNames の現代の表記。", "拠点名は GeoNames の漢字表記（現代）。")
    (GEO / "geometry" / "railways.geojson").write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")) + "\n")
    (GEO / "events" / "route_names.json").write_text(json.dumps({"routes": out}, ensure_ascii=False, indent=1) + "\n")
    comp = defaultdict(int)
    for v in out.values():
        comp[v["company"]] += 1
    print("系統", len(out), "会社", len(comp))
    print(sorted(comp.items(), key=lambda kv: -kv[1])[:20])
    for rid in list(out)[::97]:
        print(rid, out[rid]["old"], "→", out[rid]["route"], out[rid]["km"])
    roman = [f["properties"]["name"] for f in fc["features"] if f["properties"]["id"].startswith("rail_twbr") and re.search(r"[A-Za-z]", f["properties"]["name"])]
    print("台湾でローマ字が残る区間", len(roman), roman[:10])


if __name__ == "__main__":
    main()
