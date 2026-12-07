#!/usr/bin/env python3
"""領主権奉還60家をダイスで選び、geography/events/house_events.json に書く。

wiki で確定している枠（[領主権奉還](wiki/institutions/lordship-surrender.md)、
[華族家数の推移](wiki/institutions/kazoku-demography.md)、[領主金融圏](wiki/economy/lord-financial-spheres.md)）:
  - 時期別・階層別の家数（表高による階層。30万石以上と特例公爵家からは出ない）
  - 元老院改選年ごとの累計（1870年6・1876年20・1882年24・1888年28・1894年31・1900年34・1906年37・
    1912年39・1918年39・1924年40・1930年49・1936年58・1937年60）
  - 1936〜37年の2家は黒田系・島津系の金融圏から1家ずつ
  - 1927〜37年の減少は黒田系・島津系に偏る
対象から外す家: 主要25家・中堅20家・wiki に1937年までの存続が書かれた家・個別審査の家（PROTECTED）。

選び方（経済力による重み付き抽選。乱数の種 SEED で再現できる）:
  - 重み = 階層の上限 / 表高（同じ階層の中で表高が小さいほど奉還しやすい）
  - 1927〜37年は黒田系・島津系の地域（筑前・豊前・豊後・壱岐・対馬／薩摩・大隅・日向）の家から少なくとも6家を選び（1937年の2家を含む）、残りの枠でも重みを3倍
  - 各時期の中の改選区間に家を無作為に振り分け、区間内の年を一様に選ぶ（年の精度）

使い方: python scripts/roll_surrenders.py [--write]
  --write  house_events.json の奉還の出来事を書き換える（ほかの種類の出来事は残す）
"""
import csv
import json
import pathlib
import random
import sys
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
SEED = 20261204

TIERS = [("t10", 100_000, 300_000), ("t3", 30_000, 100_000), ("t0", 0, 30_000)]
# 時期 → 階層 → 家数（lordship-surrender.md の表）
QUOTA = {
    "1867-1876": {"t10": 0, "t3": 4, "t0": 16},
    "1877-1889": {"t10": 0, "t3": 2, "t0": 7},
    "1890-1913": {"t10": 1, "t3": 3, "t0": 6},
    "1914-1926": {"t10": 0, "t3": 0, "t0": 1},
    "1927-1937": {"t10": 1, "t3": 6, "t0": 13},
}
# 時期 → [(最初の年, 最後の年, 家数)]（改選年ごとの累計から。1867年の奉還は基準年1868より前になるので避ける）
WINDOWS = {
    "1867-1876": [(1868, 1870, 6), (1871, 1876, 14)],
    "1877-1889": [(1877, 1882, 4), (1883, 1888, 4), (1889, 1889, 1)],
    "1890-1913": [(1890, 1894, 2), (1895, 1900, 3), (1901, 1906, 3), (1907, 1912, 2)],
    "1914-1926": [(1919, 1924, 1)],
    "1927-1937": [(1927, 1930, 9), (1931, 1936, 9), (1937, 1937, 2)],
}
KURODA = {"筑前", "豊前", "豊後", "壱岐", "対馬"}
SHIMAZU = {"薩摩", "大隅", "日向"}
KYUSHU_MIN = 6  # wiki の金融圏の増減（黒田系−11・島津系−8、他圏への移籍は最大13）から、20家のうち少なくとも6家
MULT_KYUSHU = 3.0  # 残りの枠でも黒田系・島津系の地域の家を重くする

CORE = {  # 主要25家（lord-houses-economy.md）
    "house_tokugawa", "house_nakagawa", "house_tokugawa_owari", "house_tokugawa_kii", "house_maeda_kaga",
    "house_shimazu", "house_date_sendai", "house_hosokawa_kumamoto", "house_kuroda_fukuoka", "house_asano",
    "house_mori_choshu", "house_nabeshima_saga", "house_ikeda_okayama", "house_ikeda_tottori", "house_todo_tsu",
    "house_matsudaira_fukui", "house_ii_hikone", "house_satake", "house_nanbu_morioka", "house_yamauchi_kochi",
    "house_hachisuka", "house_matsudaira_matsue", "house_sakai_shonai", "house_tsugaru_hirosaki", "house_so",
}
MIDDLE = {  # 中堅20家（minor-lords.md）
    "house_uesugi", "house_niwa_nihonmatsu", "house_nanbu_hachinohe", "house_hotta_sakura", "house_matsudaira_kawagoe",
    "house_sanada", "house_sakakibara", "house_mizoguchi", "house_toda_ogaki", "house_sakai_himeji",
    "house_matsudaira_akashi", "house_matsudaira_tsuyama", "house_matsudaira_takamatsu", "house_matsudaira_iyomatsuyama",
    "house_date_uwajima", "house_kato_ozu", "house_arima_kurume", "house_tachibana_yanagawa", "house_okudaira",
    "house_ogasawara_karatsu",
}
OTHER_NAMED = {  # wiki に名前が出て、存続が前提になっている家・個別審査の家
    "house_matsumae", "house_tokugawa_mito", "house_tokugawa_hitotsubashi", "house_tokugawa_tayasu",
    "house_tsuchiya", "house_kitsuregawa", "house_inaba_yodo",
}
PROTECTED = CORE | MIDDLE | OTHER_NAMED


def home_province():
    """家ごとの本拠の国。領分の表記（例：豊後臼杵藩）の先頭の国名による。読めなければ持分の面積が最大の国（1868年）。"""
    names = {f["properties"]["province_1868"] for f in json.loads((GEO / "geometry" / "districts.geojson").read_text())["features"]}
    by_label = {}
    for e in json.loads((GEO / "entities" / "houses.json").read_text())["entities"]:
        for lab in e.get("ryobun", []):
            for n in sorted(names, key=len, reverse=True):
                if lab.startswith(n):
                    by_label.setdefault(e["id"], n)
                    break
    dist = json.loads((GEO / "geometry" / "districts.geojson").read_text())
    prov = {f["properties"]["id"]: f["properties"].get("province_1868") for f in dist["features"]}
    lord = json.loads((GEO / "assignments" / "lordship.json").read_text())
    acc = defaultdict(Counter)
    for r in lord["records"]:
        h = r["history"][0]
        if h["from"] != "1868":
            continue
        for x in h["lordship"]:
            acc[x["holder"]][prov.get(r["territory_id"])] += x["share"]
    out = {k: v.most_common(1)[0][0] for k, v in acc.items()}
    return {k: by_label.get(k, v) for k, v in out.items()}


def load_omotedaka():
    p = GEO / "entities" / "omotedaka_1867.csv"
    return {r["house_id"]: int(r["omotedaka_koku"]) for r in csv.DictReader(p.open()) if r["omotedaka_koku"]}


def tier_of(k):
    for t, lo, hi in TIERS:
        if lo <= k < hi:
            return t
    return None


def main():
    rng = random.Random(SEED)
    koku = load_omotedaka()
    home = home_province()
    ents = {e["id"]: e for e in json.loads((GEO / "entities" / "houses.json").read_text())["entities"]}
    pool = {t: [] for t, _, _ in TIERS}
    for hid, k in koku.items():
        # 1万石未満（交代寄合・高家など）と、1868年の領分を持たない家は除く
        if hid in PROTECTED or hid not in ents or k < 10_000 or hid not in home:
            continue
        t = tier_of(k)
        if t:
            pool[t].append(hid)
    for t in pool:
        pool[t].sort()
        print(f"{t}: 候補 {len(pool[t])} 家")

    upper = {t: hi for t, _, hi in TIERS}
    chosen = []  # (period, house)
    taken = set()

    def draw(t, mult=lambda h: 1.0, only=None):
        cands = [h for h in pool[t] if h not in taken and (only is None or only(h))]
        w = [upper[t] / koku[h] * mult(h) for h in cands]
        h = rng.choices(cands, weights=w)[0]
        taken.add(h)
        return h

    for period, q in QUOTA.items():
        picks = []
        if period == "1927-1937":
            mult = lambda h: MULT_KYUSHU if home.get(h) in KURODA | SHIMAZU else 1.0
            # 1937年の2家：黒田系・島津系から1家ずつ（3万石未満の階層から）
            last = [draw("t0", only=lambda h: home.get(h) in KURODA), draw("t0", only=lambda h: home.get(h) in SHIMAZU)]
            q = dict(q, t0=q["t0"] - 2)
            # 黒田系・島津系の地域から少なくとも KYUSHU_MIN 家（1937年の2家を含む）。階層は残りの枠から重み付きで選ぶ
            for _ in range(KYUSHU_MIN - 2):
                ts = [t for t in q if q[t] > 0 for h in pool[t] if h not in taken and home.get(h) in KURODA | SHIMAZU]
                t = rng.choice(ts)
                picks.append(draw(t, only=lambda h: home.get(h) in KURODA | SHIMAZU))
                q[t] -= 1
        else:
            mult, last = (lambda h: 1.0), []
        for t, n in q.items():
            picks += [draw(t, mult) for _ in range(n)]
        rng.shuffle(picks)
        wins = WINDOWS[period]
        # 1937年の枠は黒田系・島津系の2家（last）に当てる
        slots = [(a, b) for a, b, n in wins if a != 1937 or period != "1927-1937" for _ in range(n)]
        for h, (a, b) in zip(picks, slots):
            chosen.append((period, h, rng.randint(a, b)))
        for h in last:
            chosen.append((period, h, 1937))

    chosen.sort(key=lambda x: (x[2], x[1]))
    events = []
    for period, h, y in chosen:
        events.append({
            "id": f"surrender_{y}_{h.removeprefix('house_')}", "type": "surrender", "house": h, "date": str(y),
            "status": "provisional", "method": "dice",
            "sources": ["wiki:institutions/lordship-surrender.md", "wiki:editorial/dice-rolls-surrenders.md"],
            "note": f"{ents[h]['name']}（表高{koku[h] / 10000:.1f}万石）が領主権を奉還（{period}）。",
        })
    for e in events:
        print(e["date"], e["house"], ents[e["house"]]["name"], koku[e["house"]], home.get(e["house"]))
    cum = Counter()
    for e in events:
        cum[int(e["date"])] += 1
    for y in (1870, 1876, 1882, 1888, 1894, 1900, 1906, 1912, 1918, 1924, 1930, 1936, 1937):
        print(y, sum(v for k, v in cum.items() if k <= y))
    assert len(events) == 60

    if "--write" in sys.argv:
        p = GEO / "events" / "house_events.json"
        doc = json.loads(p.read_text()) if p.exists() else {
            "description": "領主家の出来事（奉還・断絶・加増・授封）。scripts/apply_house_events.py が lordship.json に当てる。",
            "license": "CC BY-SA 4.0", "events": []}
        doc["events"] = [e for e in doc["events"] if e["type"] != "surrender"] + events
        p.parent.mkdir(exist_ok=True)
        p.write_text(json.dumps(doc, ensure_ascii=False, indent=1))
        print("書き込み:", p)


if __name__ == "__main__":
    main()
