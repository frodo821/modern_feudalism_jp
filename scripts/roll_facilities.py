#!/usr/bin/env python3
"""場所・持ち主の決まっていない産業・軍事施設をダイスで決め、点の層を作る（作者承認の確率、2026年12月）。

出力:
  - geography/events/facility_rolls.json（判定の記録）
  - geography/geometry/facilities.geojson（zone_fac_<id>。Point）
wiki に場所・持ち主が書かれた施設（横須賀・佐渡・生野・釜石・出雲の特殊鋼）は確定として同じ層に置く。
座標は候補地の代表点（港・町の中心）で、工場・施設の正確な位置ではない。

使い方: python scripts/roll_facilities.py [--write]
"""
import json
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
SEED = 20261209

PLACES = {
    "京浜南部": (139.72, 35.50), "長崎": (129.86, 32.74), "堺・大坂湾岸": (135.46, 34.58), "新潟": (139.05, 37.93),
    "北九州": (130.82, 33.87), "阪神": (135.40, 34.70), "室蘭": (140.97, 42.33), "京浜": (139.70, 35.52), "伊勢湾": (136.88, 35.08),
    "佐世保": (129.72, 33.16), "舞鶴": (135.38, 35.47), "大湊": (141.20, 41.27), "呉": (132.56, 34.23),
    "広島": (132.46, 34.36), "伊万里": (129.88, 33.27), "唐津方面": (129.97, 33.45), "鹿児島": (130.56, 31.59), "山川": (130.64, 31.20),
}
CHOICE = [  # id, 名前, 種類, [(候補, 重み)], 年の範囲, 持ち主, 典拠
    ("imperial_steel", "帝国製鉄所", "steel", [("京浜南部", 30), ("長崎", 30), ("堺・大坂湾岸", 25), ("新潟", 15)], (1890, 1899), "帝国",
     ["wiki:economy/heavy-industrialization.md"]),
    ("toyo_steel", "東洋製鉄", "steel", [("北九州", 40), ("阪神", 30), ("室蘭", 15), ("京浜", 15)], (1910, 1919), "東洋製鉄",
     ["wiki:economy/heavy-industrialization.md"]),
    ("rinkai_steel", "日本臨海製鉄", "steel", [("京浜", 30), ("阪神", 25), ("北九州", 25), ("伊勢湾", 20)], (1920, 1929), "日本臨海製鉄",
     ["wiki:economy/heavy-industrialization.md"]),
    ("asano_yard", "浅野家の造船所", "shipyard", [("呉", 70), ("広島", 30)], (1885, 1899), "浅野家", ["wiki:people/houses-chugoku-shikoku.md"]),
    ("nabeshima_yard", "鍋島家の造船所", "shipyard", [("伊万里", 60), ("唐津方面", 40)], (1885, 1899), "鍋島家", ["wiki:people/houses-kyushu.md"]),
    ("shimazu_yard", "島津家の造船所", "shipyard", [("鹿児島", 80), ("山川", 20)], (1880, 1895), "島津家", ["wiki:people/houses-kyushu.md"]),
]
# 港ごとに有無を振った当初の判定（無効：合計が史実より少なくなりうる誤った問いだった）。乱数の流れを保つため振るだけ振る
NAVAL_VOID = [("佐世保", 60), ("舞鶴", 50), ("長崎", 40), ("大湊", 40), ("呉", 30)]
# 作り直し（作者承認、2026年12月）：鎮守府級は横須賀＋地域の4枠、要港は馬公・北方の残り1港・千島と小笠原の重点基地
SEED_NAVAL = 20261210
NAVAL_PLACES = {"呉": (132.56, 34.23), "徳山": (131.80, 34.04), "宇品": (132.46, 34.35), "由良": (135.13, 34.28),
                "佐世保": (129.72, 33.16), "長崎": (129.86, 32.74), "鹿児島": (130.56, 31.59),
                "舞鶴": (135.38, 35.47), "敦賀": (136.07, 35.66), "七尾": (136.97, 37.05),
                "大湊": (141.20, 41.27), "函館": (140.72, 41.77), "室蘭": (140.97, 42.33)}
ROMAJI = {"呉": "kure", "徳山": "tokuyama", "宇品": "ujina", "由良": "yura", "佐世保": "sasebo", "長崎": "nagasaki", "鹿児島": "kagoshima",
          "舞鶴": "maizuru", "敦賀": "tsuruga", "七尾": "nanao", "大湊": "ominato", "函館": "hakodate", "室蘭": "muroran"}
NAVAL_SLOTS = [  # 枠, 候補（重み）, 年の範囲
    ("瀬戸内", [("呉", 50), ("徳山", 20), ("宇品", 15), ("由良", 15)], (1889, 1889)),
    ("九州西岸", [("佐世保", 50), ("長崎", 35), ("鹿児島", 15)], (1889, 1889)),
    ("日本海", [("舞鶴", 60), ("敦賀", 20), ("七尾", 20)], (1901, 1901)),
    ("北方", [("大湊", 40), ("函館", 30), ("室蘭", 30)], (1900, 1909)),
]
NAVAL_FIXED = [  # 要港・基地（wiki）
    ("mako", "馬公要港", (119.57, 23.57), (1890, 1899), "澎湖の要港。wiki の「軍港・海峡防衛の要地」による。年はダイス（1890年代）。",
     ["wiki:institutions/new-territory-governance.md"]),
    ("ogasawara_base", "小笠原の重点基地", (142.19, 27.09), (1939, 1939), "1937〜38年に調査、1939年から順次使用（wiki）。地点は父島を代表点とした。",
     ["wiki:military/containment-strategy.md"]),
    ("chishima_base", "千島の重点基地", (147.60, 44.95), (1939, 1939), "1939年から順次使用（wiki）。地点は択捉島の単冠湾を代表点とした推定。",
     ["wiki:military/containment-strategy.md"]),
]
OWNERS = [  # id, 名前, 種類, 座標, 年, [(持ち主, 重み)]
    ("miike", "三池炭鉱", "coal_mine", (130.43, 33.03), "1868", [("立花家", 40), ("民間（三井のような商家資本）", 40), ("帝国", 20)]),
    ("takashima", "高島炭鉱", "coal_mine", (129.76, 32.66), "1868", [("鍋島家", 60), ("民間（三菱のような海運資本）", 40)]),
    ("ashio", "足尾銅山", "metal_mine", (139.44, 36.63), "1868", [("帝国", 50), ("民間（古河のような鉱業資本）", 50)]),
    ("besshi", "別子銅山", "metal_mine", (133.33, 33.88), "1868", [("住友", 85), ("所在の領主（西条松平家）", 15)]),
    ("nagasaki_yard", "長崎造船所", "shipyard", (129.86, 32.75), "1868", [("民間（三菱のような海運資本）", 60), ("帝国（海軍）", 40)]),
    ("kushiro_coal", "釧路炭田の経営", "coal_mine", (144.38, 42.98), "1900", [("黒田系", 50), ("前田系", 50)]),
    ("rumoi_coal", "留萌炭田の経営", "coal_mine", (141.64, 43.94), "1910", [("黒田系", 50), ("榊原系", 50)]),
]
FIXED = [  # wiki に書かれたもの
    ("yokosuka", "横須賀造船所・海軍基地", "naval", (139.67, 35.29), "1868", "帝国（海軍）", "1865年に幕府が着工し帝国海軍が承継（wiki）。",
     ["wiki:institutions/kogi-tokugawa-separation.md"]),
    ("sado", "佐渡金山", "metal_mine", (138.25, 38.04), "1868", "帝国", "帝国直轄（wiki）。", ["wiki:institutions/kogi-tokugawa-separation.md"]),
    ("ikuno", "生野銀山", "metal_mine", (134.80, 35.17), "1868", "帝国", "帝国直轄（wiki）。", ["wiki:institutions/kogi-tokugawa-separation.md"]),
    ("kamaishi_steel", "釜石製鉄所", "steel", (141.88, 39.27), "1880", "南部家の金融圏", "1937年に230万t（wiki）。始まりの年は推定。",
     ["wiki:economy/heavy-industrialization.md", "wiki:people/houses-tohoku.md"]),
    ("izumo_special_steel", "出雲の特殊鋼", "steel", (133.25, 35.43), "1900", "松江松平家", "出雲の特殊鋼（wiki）。地点は安来付近とした推定、年も推定。",
     ["wiki:people/houses-chugoku-shikoku.md"]),
    ("yubari_coal", "夕張（石狩炭田）の経営", "coal_mine", (141.97, 43.06), "1890", "夕張郡を授封された炭鉱・鉄道の実業家の家と毛利系",
     "北海道の授封の判定と wiki の毛利家の北海道事業から確定扱い。", ["wiki:editorial/dice-rolls-hokkaido.md", "wiki:regions/hokkaido.md"]),
]
KIND_LABEL = {"steel": "製鉄所", "shipyard": "造船所", "naval": "軍港", "coal_mine": "炭鉱", "metal_mine": "金属鉱山"}


def main():
    rng = random.Random(SEED)
    log, feats = [], []

    def add(fid, name, kind, xy, frm, owner, note, srcs, status, method):
        feats.append({"type": "Feature", "id": f"zone_fac_{fid}", "properties": {
            "id": f"zone_fac_{fid}", "version": 1, "name": name, "kind": kind, "operator": owner, "from": frm, "to": None,
            "status": status, "method": method, "geometry_method": "estimated", "sources": srcs, "note": note},
            "geometry": {"type": "Point", "coordinates": list(xy)}})

    for fid, name, kind, cands, (a, b), owner, srcs in CHOICE:
        r = rng.randint(1, 100)
        acc, pick = 0, None
        for c, w in cands:
            acc += w
            if r <= acc:
                pick = c
                break
        y = rng.randint(a, b)
        log.append({"id": fid, "name": name, "roll": r, "candidates": cands, "result": pick, "year": y})
        add(fid, name, kind, PLACES[pick], str(y), owner,
            f"場所はダイス（出目{r}：{'・'.join(f'{c}{w}' for c, w in cands)}）で{pick}。年もダイス（{a}〜{b}年）。座標は候補地の代表点。",
            srcs + ["wiki:editorial/dice-rolls-facilities.md"], "provisional", "dice")
    for place, p in NAVAL_VOID:
        r = rng.randint(1, 100)
        log.append({"id": f"naval_void_{place}", "name": f"{place}の軍港（無効）", "roll": r, "p": p, "result": "無効"})
    for fid, name, kind, xy, frm, owners in OWNERS:
        r = rng.randint(1, 100)
        acc, pick = 0, None
        for o, w in owners:
            acc += w
            if r <= acc:
                pick = o
                break
        log.append({"id": fid, "name": name, "roll": r, "candidates": owners, "result": pick})
        add(fid, name, kind, xy, frm, pick, f"持ち主・経営はダイス（出目{r}：{'・'.join(f'{o}{w}' for o, w in owners)}）で{pick}。",
            ["wiki:editorial/dice-rolls-facilities.md"], "provisional", "dice")
    # 軍港の作り直し（別の乱数の流れ）
    rn = random.Random(SEED_NAVAL)
    north_left = []
    for slot, cands, (a, b) in NAVAL_SLOTS:
        r = rn.randint(1, 100)
        acc, pick = 0, None
        for c, w in cands:
            acc += w
            if r <= acc:
                pick = c
                break
        y = rn.randint(a, b)
        log.append({"id": f"naval_slot_{slot}", "name": f"鎮守府級の軍港（{slot}）", "roll": r, "candidates": cands, "result": pick, "year": y})
        add(f"naval_{ROMAJI[pick]}", f"{pick}軍港（鎮守府級）", "naval", NAVAL_PLACES[pick], str(y), "帝国（海軍）",
            f"{slot}の枠の鎮守府級の軍港（ダイス：出目{r}：{'・'.join(f'{c}{w}' for c, w in cands)}）。基地の敷地は帝国が管理する（領国に属していても）。",
            ["wiki:economy/imperial-finance.md", "wiki:editorial/dice-rolls-facilities.md"], "provisional", "dice")
        if slot == "北方":
            north_left = [(c, w) for c, w in cands if c != pick]
    r = rn.randint(1, 100)
    tot = sum(w for _, w in north_left)
    acc, pick = 0, None
    for c, w in north_left:
        acc += w * 100 / tot
        if r <= acc:
            pick = c
            break
    y = rn.randint(1900, 1909)
    log.append({"id": "naval_minor_north", "name": "北方の要港", "roll": r, "candidates": north_left, "result": pick, "year": y})
    add(f"naval_{ROMAJI[pick]}", f"{pick}要港", "naval", NAVAL_PLACES[pick], str(y), "帝国（海軍）",
        f"北方の枠で選ばれなかった港から要港（ダイス：出目{r}）。基地の敷地は帝国が管理する。", ["wiki:editorial/dice-rolls-facilities.md"], "provisional", "dice")
    for fid, name, xy, (a, b), note, srcs in NAVAL_FIXED:
        y = rn.randint(a, b)
        add(f"naval_{fid}", name, "naval", xy, str(y), "帝国（海軍）", note, srcs, "provisional", "stated" if a == b else "dice")
    for fid, name, kind, xy, frm, owner, note, srcs in FIXED:
        add(fid, name, kind, xy, frm, owner, note, srcs, "confirmed" if "（wiki）" in note else "provisional", "stated")

    for l in log:
        print(l["name"], l["roll"], "→", l["result"], l.get("year", ""))
    if "--write" in sys.argv:
        (GEO / "events" / "facility_rolls.json").write_text(json.dumps({"seed": SEED, "rolls": log}, ensure_ascii=False, indent=1))
        (GEO / "geometry" / "facilities.geojson").write_text(json.dumps(
            {"type": "FeatureCollection", "license": "CC BY-SA 4.0", "features": feats}, ensure_ascii=False, separators=(",", ":")))
        print("書き込み", len(feats))


if __name__ == "__main__":
    main()
