#!/usr/bin/env python3
"""北海道などの新規授封35家のうち、独立分家24家の本家・授封年・爵位をダイスで決める。

wiki の枠（[新規授封と加増](wiki/institutions/new-enfeoffment.md)、[華族家数の推移](wiki/institutions/kazoku-demography.md)）:
  - 時期別：1867〜76年 分家10・非華族2／1877〜89年 9・3／1890〜99年 4・3（非華族のうち1家は1890年の尚家）／1914〜20年 1・3
  - 累計新規授封（改選年）：1870年3・1876年12・1882年18・1888年23・1894年28・1900年31・1924年35
  - 分家24家の爵位は子爵12・男爵12
本家の重み（北海道開拓の成否。[北海道（分領支配）](wiki/regions/hokkaido.md)の主要25家の表）:
  際立って成功 3／成功 2／失敗 0.5。伊達家（「独立分家への授封も一定数」）と徳川宗家（「独立分家や開拓功労者への融資を併用」）は1.5倍。
  中堅20家のうち北海道の資産を持つ4家（新発田溝口・高田榊原・柳川立花・唐津小笠原）は1、ほかの中堅16家は0.3。
  同じ本家が選ばれるたびに、その本家の重みを0.6倍にする。
年: 北海道の国郡設置（1869年）以後。各時期の授封（非華族を含む）を改選の区間に振り分け、区間の中で一様に選ぶ。
爵位: 本家が公爵・侯爵の分家は子爵になりやすい重み（2:1）で、子爵12家を選ぶ。

使い方: python scripts/roll_branches.py [--write]
  --write  geography/events/enfeoffments.json に書く（非華族の枠は年だけ置き、出自は未定のまま残す）
"""
import json
import pathlib
import random
import sys
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
SEED = 20261206

RESULT = {"exc": 3.0, "ok": 2.0, "fail": 0.5}
CORE = {
    "house_tsugaru_hirosaki": "exc", "house_matsudaira_fukui": "exc",
    "house_mori_choshu": "ok", "house_kuroda_fukuoka": "ok", "house_tokugawa": "ok", "house_ii_hikone": "ok",
    "house_sakai_shonai": "ok", "house_nabeshima_saga": "ok", "house_hachisuka": "ok", "house_yamauchi_kochi": "ok",
    "house_ikeda_tottori": "ok", "house_ikeda_okayama": "ok", "house_asano": "ok", "house_maeda_kaga": "ok",
    "house_satake": "ok", "house_date_sendai": "ok",
    "house_hosokawa_kumamoto": "fail", "house_tokugawa_kii": "fail", "house_matsudaira_matsue": "fail", "house_so": "fail",
    "house_nakagawa": "fail", "house_shimazu": "fail", "house_nanbu_morioka": "fail", "house_tokugawa_owari": "fail",
    "house_todo_tsu": "fail",
}
BONUS = {"house_date_sendai": 1.5, "house_tokugawa": 1.5}
MID_HOKKAIDO = {"house_mizoguchi", "house_sakakibara", "house_tachibana_yanagawa", "house_ogasawara_karatsu"}
MID_OTHER = {
    "house_uesugi", "house_niwa_nihonmatsu", "house_nanbu_hachinohe", "house_hotta_sakura", "house_matsudaira_kawagoe",
    "house_sanada", "house_toda_ogaki", "house_sakai_himeji", "house_matsudaira_akashi", "house_matsudaira_tsuyama",
    "house_matsudaira_takamatsu", "house_matsudaira_iyomatsuyama", "house_date_uwajima", "house_kato_ozu",
    "house_arima_kurume", "house_okudaira",
}
PERIODS = [  # (時期, 分家, 非華族, [(最初の年, 最後の年, 件数)])
    ("1867-1876", 10, 2, [(1869, 1870, 3), (1871, 1876, 9)]),
    ("1877-1889", 9, 3, [(1877, 1882, 6), (1883, 1888, 5), (1889, 1889, 1)]),
    ("1890-1899", 4, 3, [(1890, 1894, 4), (1895, 1899, 3)]),
    ("1914-1920", 1, 3, [(1919, 1920, 4)]),  # 1918年の累計31・本文の「1919〜1922年頃」から1919〜20年
]


def main():
    rng = random.Random(SEED)
    koku = {}
    import csv
    for r in csv.DictReader((GEO / "entities" / "omotedaka_1867.csv").open()):
        koku[r["house_id"]] = int(r["omotedaka_koku"])
    ents = {e["id"]: e for e in json.loads((GEO / "entities" / "houses.json").read_text())["entities"]}
    w = {h: RESULT[r] * BONUS.get(h, 1) for h, r in CORE.items()}
    w.update({h: 1.0 for h in MID_HOKKAIDO})
    w.update({h: 0.3 for h in MID_OTHER})

    parents = []
    for _ in range(24):
        hs = sorted(w)
        h = rng.choices(hs, weights=[w[x] for x in hs])[0]
        parents.append(h)
        w[h] *= 0.6

    # 時期と年
    items = []
    k = 0
    for period, nb, nn, wins in PERIODS:
        kinds = ["branch"] * nb + ["commoner"] * nn
        rng.shuffle(kinds)
        slots = [(a, b) for a, b, n in wins for _ in range(n)]
        if period == "1890-1899":  # 尚家は1890年の非華族の授封
            i = kinds.index("commoner")
            kinds.pop(i)
            slots.pop(0)
            items.append({"kind": "commoner", "period": period, "year": 1890, "fixed": "house_sho"})
        for kind, (a, b) in zip(kinds, slots):
            it = {"kind": kind, "period": period, "year": rng.randint(a, b)}
            if kind == "branch":
                it["parent"] = parents[k]
                k += 1
            items.append(it)
    assert k == 24

    # 爵位：子爵12家
    br = [it for it in items if it["kind"] == "branch"]
    keyed = sorted(br, key=lambda it: rng.random() ** (1 / (2.0 if koku.get(it["parent"], 0) >= 300_000 else 1.0)), reverse=True)
    for i, it in enumerate(keyed):
        it["rank"] = "子爵" if i < 12 else "男爵"

    items.sort(key=lambda it: (it["year"], it["kind"]))
    n = Counter()
    for it in items:
        if it["kind"] == "branch":
            n[it["parent"]] += 1
            it["id"] = f"house_branch_{it['parent'].removeprefix('house_')}_{n[it['parent']]}"
        print(it["year"], it["kind"], it.get("parent", it.get("fixed", "")), ents.get(it.get("parent"), {}).get("name", ""), it.get("rank", ""))
    print(Counter(ents[p]["name"] for p in parents).most_common())
    cum = Counter(it["year"] for it in items)
    for y in (1870, 1876, 1882, 1888, 1894, 1900, 1924):
        print(y, sum(v for kk, v in cum.items() if kk <= y))

    if "--write" in sys.argv:
        p = GEO / "events" / "enfeoffments.json"
        doc = {"description": "新規授封35家の計画（本家・年・爵位）。授封地は未定。scripts/roll_branches.py が書く。",
               "license": "CC BY-SA 4.0", "seed": SEED, "items": items}
        p.write_text(json.dumps(doc, ensure_ascii=False, indent=1))
        print("書き込み:", p)


if __name__ == "__main__":
    main()
