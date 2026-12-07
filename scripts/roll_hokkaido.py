#!/usr/bin/env python3
"""北海道の授封・加増をダイスで決め、授封地の郡を割り当てる（作者承認の方針。wiki: editorial/dice-rolls-hokkaido.md）。

入力: geography/events/enfeoffments.json（roll_branches.py が決めた独立分家24家と、非華族の授封の年）
出力: enfeoffments.json に非華族10家の出自・本土領主家の北海道領を加え、house_events.json に授封（grant）の出来事を書く。
      新しい家は geography/entities/hokkaido_houses.json。

1. 非華族の開拓功労者10家（尚家を除く）：時期ごとの候補から重み付きで選ぶ（同じ候補は二度選ばない）。
   1919〜20年の3家のうち2家が伯爵。ほかは子爵3・男爵5（wiki の爵位別の内訳）。
2. 本土領主家の北海道領：松前・福井松平・島津・徳川宗家・毛利は確定。津軽・黒田は60%、ほかの北海道開拓に成功した家は25%。
   1889年の日清戦争後の加増は1〜3家（主要25家から、徳川宗家・那珂川家・島津家を除いて一様に）。
3. 授封地：開拓の進み方による郡の段階（沿岸 1869〜／下流域 1877〜／内陸 1889〜）から、授封の年に開いている未授封の郡を選ぶ。
   史実の入植地などの縁のある郡があればそれを優先し、なければ本家・同じ家の既存の領地に隣接する郡を3倍の重みで選ぶ。
   独立分家と非華族は1郡（独立分家は50%で隣接する2郡目）、本土の家は家ごとの郡数による。
   縁のある郡はその家のために先に予約する。札幌郡と千島国は帝国直轄（検討案・作者確定）。
4. 授封されずに残った郡は、隣接する新しい家（または福井松平家）の領国の拡大（加増、1910年まで）とする。

使い方: python scripts/roll_hokkaido.py [--write]
"""
import json
import pathlib
import random
import sys

import shapely
from shapely.geometry import shape

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
SEED = 20261207

D = lambda k: "dist_hk_" + k  # noqa: E731
COAST = [D(k) for k in (
    "kameda kayabe kamiiso "
    "kudo okushiri futoro setana shimamaki suttsu utasutsu isoya iwanai furuu shakotan bikuni furubira yoichi oshoro takashima otaru "
    "ishikari atsuta hamamasu mashike rumoi tomamae teshio "
    "soya rishiri rebun esashi_kitami monbetsu tokoro abashiri shari "
    "yamakoshi abuta usu muroran horobetsu shiraoi yufutsu "
    "saru niikappu shizunai mitsuishi urakawa samani horoizumi "
    "hiroo toberi tokachi shiranuka kushiro akkeshi hanasaki nemuro notsuke shibetsu menashi").split()]
LOWER = [D(k) for k in "chitose yubari kabato sorachi uryu nakagawa_tokachi kasai kato akan amishiri kawakami".split()]
INTERIOR = [D(k) for k in "kamikawa_ishikari kamikawa_teshio nakagawa_teshio kamikawa_tokachi ashoro".split()]
DIRECT = [D(k) for k in "sapporo kunashiri etorofu shana shibetoro shikotan uruppu shimushiru shumushu".split()]
MATSUMAE = [D(k) for k in "tsugaru fukushima hiyama nishi".split()]


def opened(y):
    return COAST + (LOWER if y >= 1877 else []) + (INTERIOR if y >= 1889 else [])


# 非華族の候補：(id, 名前, 重み, 縁のある郡)
COMMONER_POOLS = {
    "early": [  # 1870・1873：分領支配の士族団の指導者
        ("watari_date", "亘理伊達家（伊達邦成の家）", 3, [D("usu")]),
        ("inada", "稲田家（稲田邦植の家）", 3, [D("shizunai"), D("niikappu")]),
        ("iwadeyama_date", "岩出山伊達家（伊達邦直の家）", 2, [D("ishikari")]),
        ("katakura", "片倉家（片倉邦憲の家）", 1.5, [D("horobetsu")]),
        ("kakuda_ishikawa", "角田石川家（石川邦光の家）", 0.5, [D("muroran")]),
    ],
    "1880s": [
        ("bakushin", "旧幕臣の移住団の指導者の家（家名未定）", 2, [D("yamakoshi")]),
        ("fishery", "場所請負から出た漁業資本の家（家名未定）", 2, []),
        ("kaitakushi", "開拓使の官吏・技術者の家（家名未定）", 1.5, []),
        ("kaikon", "民間の開墾結社の家（晩成社型・家名未定）", 1.5, [D("kasai")]),
    ],
    "1890s": [
        ("coal_rail", "炭鉱・鉄道の実業家の家（家名未定）", 2.5, [D("yubari")]),
        ("tondenhei", "屯田兵の指揮官の家（家名未定）", 1.5, [D("kamikawa_ishikari")]),
        ("farm", "大農場の民間資本の家（家名未定）", 1.5, []),
        ("shokumin", "殖民地選定の技術官僚の家（家名未定）", 1, []),
        ("fishery2", "漁業資本の家（家名未定）", 1, []),
    ],
    "ww1": [
        ("navy", "海軍軍人の家（家名未定）", 2, []),
        ("shipping", "海運業者の家（家名未定）", 2, []),
        ("munitions", "軍需工業家の家（家名未定）", 1.5, []),
        ("finance", "対外金融家の家（家名未定）", 1.5, []),
        ("army", "陸軍軍人の家（家名未定）", 1, []),
    ],
}
# 本土領主家：(家, 確率, 年の範囲, 郡数, 縁のある郡, 根拠)
MAINLAND = [
    ("house_matsudaira_fukui", 1.0, (1869, 1889), 2, [D("muroran"), D("horobetsu")], "wiki: 胆振国の室蘭周辺（1900年代に本拠を移す）"),
    ("house_tokugawa", 1.0, (1869, 1876), 2, [D("yamakoshi")], "wiki: 北海道で直接領国を広げる（旧幕臣の移住対策）"),
    ("house_mori_choshu", 1.0, (1869, 1889), 2, [], "wiki: 土地取得の規模が大きい（山林・農場・炭鉱・港湾・鉄道）"),
    ("house_tsugaru_hirosaki", 0.6, (1869, 1889), 1, [D("kameda"), D("kamiiso"), D("kayabe")], "wiki: 北海道南部に企業・金融拠点（土地か否かは未定）"),
    ("house_kuroda_fukuoka", 0.6, (1877, 1899), 1, [D("sorachi"), D("yubari"), D("kushiro")], "wiki: 炭鉱・鉱業"),
    ("house_ii_hikone", 0.25, (1869, 1899), 1, [], ""),
    ("house_sakai_shonai", 0.25, (1869, 1899), 1, [], ""),
    ("house_nabeshima_saga", 0.25, (1869, 1899), 1, [D("kushiro")], "史実: 佐賀藩の分領（釧路）"),
    ("house_hachisuka", 0.25, (1889, 1899), 1, [D("uryu")], "史実: 蜂須賀農場（雨竜、1893年）"),
    ("house_yamauchi_kochi", 0.25, (1869, 1899), 1, [], ""),
    ("house_ikeda_tottori", 0.25, (1889, 1899), 1, [D("nakagawa_tokachi")], "史実: 池田農場（十勝、1896年）"),
    ("house_ikeda_okayama", 0.25, (1869, 1899), 1, [], ""),
    ("house_asano", 0.25, (1869, 1899), 1, [D("amishiri")], "史実: 広島藩の分領（網尻）"),
    ("house_maeda_kaga", 0.25, (1877, 1899), 1, [D("iwanai")], "史実: 前田農場（共和、1884年）"),
    ("house_satake", 0.25, (1869, 1899), 1, [], ""),
    ("house_date_sendai", 0.25, (1869, 1899), 1, [D("saru")], "史実: 仙台藩の分領（沙流）"),
]
WAR_POOL = ["house_tokugawa_owari", "house_tokugawa_kii", "house_maeda_kaga", "house_date_sendai", "house_hosokawa_kumamoto",
            "house_kuroda_fukuoka", "house_asano", "house_mori_choshu", "house_nabeshima_saga", "house_ikeda_okayama",
            "house_ikeda_tottori", "house_todo_tsu", "house_matsudaira_fukui", "house_ii_hikone", "house_satake",
            "house_nanbu_morioka", "house_yamauchi_kochi", "house_hachisuka", "house_matsudaira_matsue", "house_sakai_shonai",
            "house_tsugaru_hirosaki", "house_so"]


def main():
    rng = random.Random(SEED)
    plan = json.loads((GEO / "events" / "enfeoffments.json").read_text())
    items = plan["items"]
    for it in items:  # 再実行に備え、このスクリプトが付けた値を消してから振り直す（乱数の種が同じなので結果も同じ）
        if it["kind"] == "commoner" and not it.get("fixed"):
            for k in ("id", "name", "ties", "rank"):
                it.pop(k, None)
    ents = {e["id"]: e for e in json.loads((GEO / "entities" / "houses.json").read_text())["entities"]}
    feats = {f["properties"]["id"]: f for f in json.loads((GEO / "geometry" / "districts.geojson").read_text())["features"]
             if f["properties"]["id"].startswith("dist_hk_")}
    geom = {k: shape(f["geometry"]) for k, f in feats.items()}
    adj = {a: {b for b in geom if b != a and geom[a].buffer(0.002).intersects(geom[b])} for a in geom}

    # 1. 非華族
    log = []
    used = set()
    for it in items:
        if it["kind"] != "commoner" or it.get("fixed"):
            continue
        y = it["year"]
        if y < 1877:
            pool = COMMONER_POOLS["early"]
        elif y < 1890:
            # 選ばれなかった士族団の指導者は重み2で残る
            pool = COMMONER_POOLS["1880s"] + [(c[0], c[1], 2, c[3]) for c in COMMONER_POOLS["early"]]
        elif y < 1900:
            pool = COMMONER_POOLS["1890s"]
        else:
            pool = COMMONER_POOLS["ww1"]
        pool = [c for c in pool if c[0] not in used]
        c = rng.choices(pool, weights=[x[2] for x in pool])[0]
        used.add(c[0])
        it.update(id=f"house_new_{c[0]}", name=c[1], ties=c[3])
    ww1 = [it for it in items if it["kind"] == "commoner" and it["year"] >= 1900]
    counts = rng.sample(ww1, 2)
    for it in ww1:
        it["rank"] = "伯爵" if it in counts else None
    rest = [it for it in items if it["kind"] == "commoner" and not it.get("fixed") and not it.get("rank")]
    shi = set(id(x) for x in rng.sample(rest, 3))
    for it in rest:
        it["rank"] = "子爵" if id(it) in shi else "男爵"

    # 2. 本土の領主家
    grants = []  # (year, holder, n, ties, kind, note)
    for h, p, (a, b), n, ties, why in MAINLAND:
        r = rng.random()
        yes = r < p
        log.append(f"本土 {ents[h]['name']}: 確率{p:.0%} 出目{r * 100:.0f} → {'あり' if yes else 'なし'}")
        if yes:
            grants.append({"year": rng.randint(a, b), "holder": h, "n": n, "ties": ties, "kind": "mainland", "note": why})
    k = rng.randint(1, 3)
    war = rng.sample(WAR_POOL, k)
    log.append(f"1889年の加増: {k}家 → " + "・".join(ents[h]["name"] for h in war))
    for h in war:
        grants.append({"year": 1889, "holder": h, "n": 1, "ties": [], "kind": "war1889", "note": "日清戦争後の論功行賞による北海道での加増"})
    grants.append({"year": 1890, "holder": "house_shimazu", "n": 1, "ties": [], "kind": "ryukyu1890", "note": "琉球分離の補償（加増地の人口約3万）"})
    for it in items:
        if it.get("fixed"):
            continue
        n = 1 + (1 if it["kind"] == "branch" and rng.random() < 0.5 else 0)
        grants.append({"year": it["year"], "holder": it["id"], "n": n, "ties": it.get("ties", []), "kind": it["kind"],
                       "parent": it.get("parent")})

    # 3. 郡の割当て
    # 縁のある郡は、その家のために先に予約する（家ごとに郡数までの縁の郡。複数の家が同じ郡に縁を持つときは本土の家、次に先の授封を優先）
    reserved = {}
    for g in sorted(grants, key=lambda g: (g["kind"] != "mainland", g["year"])):  # 本土の家（wiki の確定を含む）を優先
        for d in g["ties"][: g["n"]]:
            reserved.setdefault(d, g["holder"])
    taken = set(DIRECT) | set(MATSUMAE)
    holdings = {"house_matsumae": set(MATSUMAE)}
    grants.sort(key=lambda g: (g["year"], g["kind"] != "mainland", g["holder"]))
    for g in grants:
        free = [d for d in opened(g["year"]) if d not in taken and reserved.get(d, g["holder"]) == g["holder"]]
        if g["kind"] == "ryukyu1890":  # 小さい郡（面積の小さい方から）
            free = sorted(free, key=lambda d: geom[d].area)[:10]
        chosen = []
        for _ in range(g["n"]):
            cand = [d for d in free if d not in chosen]
            if not cand:
                break
            tie = [d for d in g["ties"] if d in cand]
            if tie:
                d = tie[0]
            else:
                near = holdings.get(g["holder"], set()) | holdings.get(g.get("parent"), set()) | set(chosen)
                wts = [3.0 if adj[d] & near else 1.0 for d in cand]
                if chosen:  # 2郡目は隣接する郡に限る
                    nb = [d for d in cand if adj[d] & set(chosen)]
                    if not nb:
                        break
                    cand, wts = nb, [1.0] * len(nb)
                d = rng.choices(cand, weights=wts)[0]
            chosen.append(d)
            taken.add(d)
        g["districts"] = chosen
        holdings.setdefault(g["holder"], set()).update(chosen)

    # 4. 残った郡（直轄の札幌・千島を除く）は、隣接する新しい家（独立分家・非華族）か福井松平家への加増とする
    #    （wiki: 領主家の陞爵は北海道の授封家の領国の拡大による）。年は郡が開かれ家が成立した後の1910年まで。
    grantees = {g["holder"]: g for g in grants if g["kind"] in ("branch", "commoner") or g["holder"] == "house_matsudaira_fukui"}
    owner = {d: h for h, ds in holdings.items() for d in ds}
    def open_year(d):
        return 1869 if d in COAST else (1877 if d in LOWER else 1889)
    left = [d for d in sorted(geom) if d not in taken]
    rng.shuffle(left)
    expansions = []
    while left:
        progress = False
        for d in list(left):
            hs = sorted({owner[x] for x in adj[d] if owner.get(x) in grantees})
            if not hs:
                continue
            h = rng.choice(hs)
            y = rng.randint(max(open_year(d), grantees[h]["year"]), max(1910, open_year(d), grantees[h]["year"]))
            expansions.append({"year": y, "holder": h, "n": 1, "ties": [], "kind": "expansion", "districts": [d],
                               "note": "北海道の授封家の領国の拡大（加増）"})
            owner[d] = h
            holdings[h].add(d)
            taken.add(d)
            left.remove(d)
            progress = True
        if not progress:  # 島など隣接する家がない郡は最も近い家へ
            d = left.pop()
            h = min(grantees, key=lambda h: min(geom[d].distance(geom[x]) for x in holdings[h]))
            y = rng.randint(max(open_year(d), grantees[h]["year"]), max(1910, open_year(d), grantees[h]["year"]))
            expansions.append({"year": y, "holder": h, "n": 1, "ties": [], "kind": "expansion", "districts": [d],
                               "note": "北海道の授封家の領国の拡大（加増）"})
            owner[d] = h
            holdings[h].add(d)
            taken.add(d)
    grants += sorted(expansions, key=lambda g: (g["year"], g["holder"]))

    for line in log:
        print(line)
    names = {**{k: v["name"] for k, v in ents.items()}, **{it["id"]: it.get("name") or f"{ents[it['parent']]['name']}の分家" for it in items if "id" in it}}
    for g in grants:
        print(g["year"], g["kind"], names.get(g["holder"], g["holder"]), [feats[d]["properties"]["name"] + f"（{feats[d]['properties']['province_1868']}）" for d in g["districts"]])
    left = [d for d in geom if d not in taken]
    print("帝国直轄のまま:", [feats[d]["properties"]["name"] + f"（{feats[d]['properties']['province_1868']}）" for d in sorted(left)])

    if "--write" in sys.argv:
        new_ents = []
        for it in items:
            if it.get("fixed"):
                continue
            if it["kind"] == "branch":
                nm = f"{ents[it['parent']]['name']}の北海道分家（家名未定）"
                new_ents.append({"id": it["id"], "kind": "house", "name": nm, "rank": it["rank"], "parent": it["parent"],
                                 "note": f"{it['year']}年に北海道で独立分家として授封。"})
            else:
                new_ents.append({"id": it["id"], "kind": "house", "name": it["name"], "rank": it["rank"],
                                 "note": f"{it['year']}年に非華族の開拓功労者として叙爵・授封。"})
        (GEO / "entities" / "hokkaido_houses.json").write_text(json.dumps(
            {"description": "北海道の新規授封で成立した領主家（独立分家24・非華族10）。scripts/roll_branches.py・roll_hokkaido.py が書く。",
             "license": "CC BY-SA 4.0", "entities": new_ents}, ensure_ascii=False, indent=1))
        plan["items"] = items
        plan["mainland"] = [g for g in grants if g["kind"] in ("mainland", "war1889", "ryukyu1890")]
        plan["log"] = log
        (GEO / "events" / "enfeoffments.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1))
        p = GEO / "events" / "house_events.json"
        doc = json.loads(p.read_text())
        evs = [e for e in doc["events"] if e["type"] != "grant"]
        for g in grants:
            if not g["districts"]:
                continue
            kind = {"mainland": "本土領主家の北海道領", "war1889": "日清戦争後の加増", "ryukyu1890": "琉球分離の補償の加増", "expansion": "授封家の領国の拡大",
                    "branch": "独立分家への授封", "commoner": "非華族の開拓功労者への授封"}[g["kind"]]
            evs.append({"id": f"grant_{g['year']}_{g['holder'].removeprefix('house_')}_{g['districts'][0].removeprefix('dist_hk_')}", "type": "grant", "to": g["holder"],
                        "territories": g["districts"], "date": str(g["year"]), "status": "provisional", "method": "dice",
                        "sources": ["wiki:regions/hokkaido.md", "wiki:institutions/new-enfeoffment.md", "wiki:editorial/dice-rolls-hokkaido.md"],
                        "note": f"{kind}。" + (g.get("note") or "")})
        doc["events"] = evs
        p.write_text(json.dumps(doc, ensure_ascii=False, indent=1))
        print("書き込み")


if __name__ == "__main__":
    main()
