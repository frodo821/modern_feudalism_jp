#!/usr/bin/env python3
"""新領土・海外の区域の主権（sovereignty）と法的地位（legal_status）を記録する（RFC 0001 5.5）。ダイスは使わない。

本土の郡・国・京は記録しない（RFC の既定で sovereignty は empire、legal_status は territory）。
値は wiki の設定（新領土の統治制度・台湾・琉球・樺太・南洋・中国の租界）による。
legal_status は RFC の値に、本世界線で要る occupied（占領地）・mandate（委任統治）・condominium（共同統治の雑居地）・
legation_quarter（公使館区域）・special_zone（特別行政区域）を加える。
出力：geography/assignments/sovereignty.json、legal_status.json。主体 empire・foreign_china は entities/states.json
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEO = ROOT / "geography"
LEGAL = {"territory", "leased", "railway_zone", "port_zone", "concession", "foreign",
         "occupied", "mandate", "condominium", "legation_quarter", "special_zone"}
W = {"terr_amami": ["wiki:regions/ryukyu.md"], "terr_ezochi": ["wiki:regions/hokkaido.md"], "terr_karafuto": ["wiki:regions/karafuto.md"],
     "terr_nanyo": ["wiki:diplomacy/paris-peace-league.md"], "terr_ogasawara": ["wiki:institutions/new-territory-governance.md"],
     "terr_ryukyu": ["wiki:regions/ryukyu.md"], "terr_taiwan": ["wiki:regions/taiwan.md"]}
# (区域, 期間の始め, 終わり, 主権, 法的地位, 確定度, 注記)
TERR = [
    ("terr_amami", "1868", None, "empire", "territory", "confirmed", "島津家の領主権のもとの帝国の領土。"),
    ("terr_ezochi", "1868", "1869", "empire", "territory", "confirmed", "1869年に北海道11国を置くまでの蝦夷地。"),
    ("terr_karafuto", "1868", "1875", "condominium_karafuto", "condominium", "confirmed", "日露雑居地（国境未画定）。1875年の樺太・千島交換で手放す。"),
    ("terr_nanyo", "1914", "1920", "foreign_de", "occupied", "provisional", "大戦中の帝国軍の占領地。講和までドイツの主権が法的には残る。"),
    ("terr_nanyo", "1920", None, "empire", "mandate", "confirmed", "国際連盟の委任統治地域として帝国が統治する。"),
    ("terr_ogasawara", "1868", "1876", "unknown", "territory", "unknown", "旧幕府が開拓した島々。帝国の領有の確定は1876年。"),
    ("terr_ogasawara", "1876", None, "empire", "territory", "confirmed", "帝国直轄。"),
    ("terr_ryukyu", "1868", "1889", "empire", "territory", "provisional", "島津家の領主権のもとにあるが、清への朝貢（宗属関係）が1889年の下関条約の付随協定まで続く。"),
    ("terr_ryukyu", "1889", None, "empire", "territory", "confirmed", "下関条約の付随協定で清が帰属を認める。1890年から尚家の領主権。"),
    ("terr_taiwan", "1889", None, "empire", "territory", "confirmed", "帝国特別領（台湾統治例）。"),
]
ZONE_LEGAL = {"zone_beijing_legation": "legation_quarter", "zone_weihaiwei": "port_zone", "zone_qingdao": "special_zone"}
ZONE_NOTE = {"zone_beijing_legation": "清の主権のもとで公使団が管理する公使館区域。",
             "zone_weihaiwei": "英国の港湾権益の区域（劉公島と港）。租借地ではない。",
             "zone_qingdao": "青島行政委員会が施政する特別行政区域（市街地）。"}
STATES = [{"id": "empire", "kind": "state", "name": "日本帝国", "color": "#7d8fa8"},
          {"id": "foreign_china", "kind": "state", "name": "中国（清・中華民国）", "color": "#c7a252"}]


def main():
    (GEO / "entities" / "states.json").write_text(json.dumps({
        "description": "主権を表す国家（RFC 0001 5.5 の sovereignty）。scripts/derive_sovereignty.py が書く。",
        "license": "CC BY-SA 4.0", "entities": STATES}, ensure_ascii=False, indent=1) + "\n")
    sov, leg = {}, {}
    for tid, f, t, s, l, st, note in TERR:
        assert l in LEGAL
        base = {"from": f, "to": t, "status": st, "method": "stated", "sources": W[tid], "note": note}
        sov.setdefault(tid, []).append({**base, "sovereignty": s})
        leg.setdefault(tid, []).append({**base, "legal_status": l})
    zones = {}
    for f in json.loads((GEO / "geometry" / "foreign.geojson").read_text())["features"]:
        p = f["properties"]
        z = zones.setdefault(p["id"], {"from": p["from"], "to": p.get("to")})
        z["from"] = min(z["from"], p["from"])
        if p.get("to") is None:
            z["to"] = None
    for zid, z in sorted(zones.items()):
        l = ZONE_LEGAL.get(zid, "concession")
        base = {"from": z["from"], "to": z["to"], "status": "confirmed", "method": "historical",
                "sources": ["wiki:diplomacy/china-concessions.md"], "note": ZONE_NOTE.get(zid, "清（1912年から中華民国）の主権のもとの租界。")}
        sov[zid] = [{**base, "sovereignty": "foreign_china"}]
        leg[zid] = [{**base, "legal_status": l}]
    for attr, data in (("sovereignty", sov), ("legal_status", leg)):
        (GEO / "assignments" / f"{attr}.json").write_text(json.dumps({
            "attribute": attr, "description": f"新領土・海外の区域の{'主権' if attr == 'sovereignty' else '法的地位'}（RFC 0001 5.5）。本土は記録しない。scripts/derive_sovereignty.py が書く。",
            "license": "CC BY-SA 4.0", "records": [{"territory_id": k, "history": v} for k, v in data.items()]}, ensure_ascii=False, indent=1) + "\n")
    print("区域", len(sov))


if __name__ == "__main__":
    main()
