#!/usr/bin/env python3
"""この世界線で有無が決まっていない租界の存否と終わりをダイスで決める（作者承認、2026年12月）。

wiki の条件（diplomacy/china-concessions.md）: 日本は大陸に直接・独占の利権を持たない／英国がドイツの要求を抑えた／
ロシアの南下を英国の権益で阻む／列強の利権の争奪は史実より約7年早い（下関条約1889年の後）／義和団事件は史実に準ずる。
設置年は、史実で1895〜98年のものを1890〜91年に、義和団事件後（1900〜02年）のものは史実どおりとした。

使い方: python scripts/roll_foreign.py [--write]  → geography/events/foreign_rolls.json
"""
import json
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SEED = 20261208

CASES = [  # id, 名前, 確率, 設置年, 史実の設置年
    ("zone_tianjin_jp", "天津日本租界", 0.2, "1891", "1898"),
    ("zone_hankou_jp", "漢口日本租界", 0.2, "1891", "1898"),
    ("zone_tianjin_de", "天津ドイツ租界", 0.5, "1890", "1895"),
    ("zone_hankou_de", "漢口ドイツ租界", 0.5, "1890", "1895"),
    ("zone_tianjin_ru", "天津ロシア租界", 0.3, "1900", "1900"),
    ("zone_hankou_ru", "漢口ロシア租界", 0.3, "1890", "1896"),
    ("zone_hankou_fr", "漢口仏租界", 0.7, "1890", "1896"),
    ("zone_tianjin_it", "天津イタリア租界", 0.7, "1901", "1901"),
    ("zone_tianjin_at", "天津オーストリア＝ハンガリー租界", 0.7, "1901", "1901"),
    ("zone_tianjin_be", "天津ベルギー租界", 0.7, "1902", "1902"),
]
ENDS = [  # 終わりの判定：対象, 確率, 年
    ("wwi_seizure", ("zone_tianjin_de", "zone_hankou_de", "zone_tianjin_at"), 0.5, "1917",
     "第一次世界大戦中に中国側がドイツ・オーストリアの租界を接収する"),
    ("soviet_renounce", ("zone_tianjin_ru", "zone_hankou_ru"), 0.7, "1920", "ソ連が旧ロシア租界を放棄する"),
]


def main():
    rng = random.Random(SEED)
    out = {"seed": SEED, "cases": [], "ends": []}
    for zid, name, p, y, hy in CASES:
        r = rng.randint(1, 100)
        out["cases"].append({"id": zid, "name": name, "p": p, "roll": r, "exists": r <= p * 100, "from": y, "historical_from": hy})
    for eid, ids, p, y, what in ENDS:
        r = rng.randint(1, 100)
        out["ends"].append({"id": eid, "targets": list(ids), "p": p, "roll": r, "happens": r <= p * 100, "year": y, "what": what})
    for c in out["cases"]:
        print(f"{c['name']}: {c['p']:.0%} 出目{c['roll']} → {'あり' if c['exists'] else 'なし'}（{c['from']}年）")
    for e in out["ends"]:
        print(f"{e['what']}: {e['p']:.0%} 出目{e['roll']} → {'起きる' if e['happens'] else '起きない'}")
    if "--write" in sys.argv:
        (ROOT / "geography" / "events" / "foreign_rolls.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
