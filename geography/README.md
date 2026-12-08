# geography

[RFC 0001](../rfc/1-geographic_data.md) に基づく時系列地理データ。

## 外部データの取得

```sh
python3 scripts/fetch_sources.py            # status が import の典拠をすべて取得
python3 scripts/fetch_sources.py kyudaka_v2 # 指定した典拠だけ取得
```

取得先は `geography/raw/<id>/`（Git の管理対象外）。各典拠の出典・版・利用条件は `sources/<id>.json` に記録する。形状の加工には `scripts/requirements.txt` の環境を使う（`uv venv .venv && uv pip install -p .venv -r scripts/requirements.txt`）。

## 作成と検証

```sh
.venv/bin/python scripts/build_geometry.py        # 国・郡・周辺区域・京の形状（geometry/）を作る（約2分）
.venv/bin/python scripts/derive_baseline_1868.py  # 1868年の基準状態（entities/、assignments/lordship.json）。一度だけ
.venv/bin/python scripts/roll_surrenders.py --write   # 奉還60家の抽選（乱数の種固定）→ events/house_events.json
.venv/bin/python scripts/roll_extinctions.py --write  # 断絶5家（史実の事例）→ events/house_events.json
.venv/bin/python scripts/roll_branches.py --write    # 北海道の独立分家24家の本家・年・爵位 → events/enfeoffments.json
.venv/bin/python scripts/roll_hokkaido.py --write    # 非華族10家・本土の家の北海道領・郡の割当て → events/、entities/hokkaido_houses.json
.venv/bin/python scripts/apply_house_events.py    # 出来事を lordship.json に当てる（--rebuild で基準状態から当て直す）
.venv/bin/python scripts/roll_foreign.py --write   # 有無の決まっていない租界の判定 → events/foreign_rolls.json
.venv/bin/python scripts/build_foreign.py         # 中国の外国施政区域（租界など）
.venv/bin/python scripts/build_cities.py          # 都市の市域（1920年・1937年ごろ。史実の市制の市域で近似）
.venv/bin/python scripts/build_industry_zones.py  # 炭田・油田・工業地帯・水力の流域（1920年の郡・市の組み合わせ）
.venv/bin/python scripts/roll_facilities.py --write # 産業・軍事施設の点（場所・持ち主の決まっていないものはダイス）
.venv/bin/python scripts/fetch_dem.py             # 国土地理院の標高タイル（経路推定用。raw に置く）
.venv/bin/python scripts/build_trunk_lines.py     # 鉄道の幹線（経路は標高と Natural Earth の鉄道から推定、開業年はダイス）
.venv/bin/python scripts/build_branch_lines.py    # 鉄道の支線・地域線（拠点間の候補からダイス。候補は raw/cache_branch_candidates.pkl に保存）
.venv/bin/python scripts/fetch_taiwan_data.py      # 台湾の標高（AWS Terrain Tiles）と地名（GeoNames）の取得
.venv/bin/python scripts/build_taiwan_rail.py     # 台湾の鉄道（幹線と支線、ダイス）
.venv/bin/python scripts/rail_demand_network.py   # 幹線・支線の区間ごとの需要の推計（events/rail_demand_network.json。rail_demand.py は最初の幹線だけの推計で、記録として残す）
.venv/bin/python scripts/roll_double_track.py     # 複線化の年（ダイス。幹線の tracks と支線の地物に double_from）
.venv/bin/python scripts/roll_electrification.py  # 電化の有無と年（ダイス。幹線の tracks と支線の地物に electric_from）
.venv/bin/python scripts/name_rail_routes.py      # 支線・地域線の系統の名前と会社名（規則による。ダイスなし）
.venv/bin/python scripts/build_imperial_land.py   # 帝国用地（江戸の用地・軍港・帝国の事業。zones に追加）
.venv/bin/python scripts/derive_administration.py # 行政・第一審の担い手（領主権から規則で導く。郡の行政組合）
.venv/bin/python scripts/derive_sovereignty.py    # 新領土・海外の区域の主権と法的地位（RFC 5.5）
.venv/bin/python scripts/build_roads.py           # 道路（五街道は宿場から、ほかは拠点を結ぶ方式。1889年の国道・領道）
.venv/bin/python scripts/roll_kosoku.py           # 高速国道（15年計画、ダイス）
.venv/bin/python scripts/roll_road_improvement.py # 道路の改良（舗装・拡幅）の年（ダイス）
.venv/bin/python scripts/build_taiwan_roads.py    # 台湾の道路（拠点の方式。官道・地方道）
.venv/bin/python scripts/reroute_coast.py         # 江戸末期の海岸線より外・湖沼を通る鉄道・道路の経路を引き直す（ダイスなし。build_cities・build_industry_zones も江戸末期の海岸線で切る）
.venv/bin/python scripts/build_map.py             # ビューアのデータ（map/data/）を生成
.venv/bin/python scripts/validate_geography.py    # 検証（map/data が最新かも確かめる）
```

ビューアは `map/index.html`（ローカルでは `python -m http.server` で開く）。

## 整備状況

| 段階 | 状態 |
| ---- | ---- |
| 形状：郡632・国75（陸奥・出羽は分割前後）・周辺区域4・京 | 済（近世村の領域を融合。位相を保って約50mで簡略化） |
| 海岸線（埋立地・干拓地）と湖沼 | 済（`scripts/reclamation.py`）。江戸末期海岸線（CODH）より外の陸地約1,839km²を郡から除いた（運河で切り離された埋立の島は、岸から3km以内で最高点12m以下なら埋立地とみなす。300m以内の細い帯もまとめて除く。除いた後に離れて残る低い切れ端〔防波堤・桟橋など〕と、簡略化で除いた塊の縁に残る切れ端も除く）。史実の主な干拓・築港9塊（約243km²：宇品1889・大阪築港1903・郡築1904・児島湾1905・名古屋港1907・三池港1908・大阪湾北岸1916・鶴見1920）はその年から郡の新しい版として加える。1920年の行政区域にもないもの（約359km²、戦後の埋立・水域）と年の分からないもの（約1,237km²）は陸にしない。湖沼427（約3,166km²：江戸末期の湖沼〔CODH。八郎潟・巨椋池などの干拓前の湖面〕と、農業集落の非認定地域の湖面〔琵琶湖・霞ヶ浦など〕）も郡から除き、ビューアは水面として描く。1868〜1940年に干拓の記録がある湖沼（7つ・約17km²）も湖のまま。記録は geometry/reclamation.geojson・lakes.geojson。ビューアの日本の背景の陸地は郡の最初の版の和にした。それらを通っていた鉄道237本・道路172本の経路は `scripts/reroute_coast.py` で引き直した（ダイスの結果は変えない。大回りになる17本は水上の部分を渡し・連絡船にし、うち陸の部分がほとんどない鉄道6本は鉄道連絡船とした。2区間は陸の経路がなく元のまま）。都市の市域と工業地帯も江戸末期の海岸線で切った（炭田は海底の採掘があるため切らない） |
| 1868年の基準状態（郡単位の領主権） | 済（幕末の領分から面積比で導出し、本世界線の差分を当てた） |
| 1868年以後の時系列 | 陸奥・出羽の分割、琉球（1890年）、小笠原、領主権奉還60家・断絶5家（wiki: editorial/dice-rolls-surrenders.md）。北海道の授封・加増 |
| 北海道11国86郡（1869年〜） | 形状は済（1920年の市町村界の郡を1869年の郡に組み直し、農業集落境界に当てた。振別は択捉に含み、得撫・新知・占守はない）。授封・加増はダイスで割り当てた（wiki: editorial/dice-rolls-hokkaido.md）。札幌郡と千島国は帝国直轄 |
| 樺太（1868〜75年の日露雑居）・千島北部（1875年〜）・台湾と澎湖（1889年〜）・南洋諸島（1914年占領、1920年委任統治） | 済（Natural Earth 1:10m の島を選んだ近似。千島北部は緯度で3郡に分けた） |
| 中国の外国施政区域（史実どおりに描けるもの）：上海の共同租界・仏租界（拡張の段階ごと）、天津英租界（4版）・仏租界、漢口英租界、北京公使館区域（1901年〜）、沙面、鼓浪嶼（1902年〜） | 済（`scripts/build_foreign.py` → geometry/foreign.geojson、assignments/administration_foreign.json）。北京・沙面・鼓浪嶼は矩形・円の近似 |
| 都市の市域（148都市、1920年と1937年ごろの2段階）、炭田・油田・工業地帯・水力の流域（21） | 済（検討案。都市は史実の市制の市域、産業は郡・市の組み合わせの近似。法的な「市」かどうかは未定） |
| 産業・軍事施設の点（製鉄所・造船所・軍港・炭鉱・鉱山、21） | 済（wiki: editorial/dice-rolls-facilities.md。座標は候補地の代表点） |
| 鉄道の幹線（37区間と連絡船2本） | 済（wiki: editorial/dice-rolls-railways.md） |
| 鉄道の支線・地域線（2,929区間・1,964系統） | 済（同上） |
| 台湾の鉄道（幹線8区間・支線151区間、1937年約2,007km） | 済（同上）。複線化・電化はしない |
| 複線化（1937年約3,040km：幹線41区間2,458km・支線80区間579km。海岸線・湖沼に合わせた引き直しの後は約3,063km） | 済（同上） |
| 電化（1937年13,605km：幹線3,854km・支線9,751km。引き直しの後は約13,579km。鉄道連絡船にした線の電化を外したため減る） | 済（同上） |
| 系統の名前（2,088系統） | 済（同上）。台湾の拠点名は現代の漢字表記 |
| 道路（五街道と拠点を結ぶ道1,814本、1889年の国道・領道） | 済（wiki: editorial/dice-rolls-roads.md）。高速国道は8回廊・約1,894km、改良は1937年に約9,659km（海岸線・湖沼に合わせた引き直しの後は、ほかの道約23,937km・高速国道約1,910km・改良約9,652km）。台湾は814本・約5,914km（官道約1,304km）。領道の細かな網は未着手 |
| 行政・第一審の担い手（1937年：家356郡・国司215郡・郡の行政組合154郡） | 済（`scripts/derive_administration.py`、wiki: institutions/kokugun-system.md「郡の行政組合」）。租税・適用法・領国議会は領主権に従う（省略） |
| 主権・法的地位（新領土7区域・中国の外国施政区域15区域） | 済（`scripts/derive_sovereignty.py`）。本土は記録しない（RFC の既定） |
| 帝国用地（16か所：江戸の3、軍港9、帝国の事業4） | 済（`scripts/build_imperial_land.py`。円の近似。品川の台場は第一・第二・第三・第五・第六台場の5つの島、越中島は島の形の近似。どちらも江戸末期海岸線のデータの縮尺では陸にないため）。陸軍の鎮台・工廠と江戸の官庁の出先は wiki で未定のため置かない |
| 天津の伊・墺租界、漢口の独・仏租界、威海衛（劉公島と港、1889年〜）、青島の特別行政区域（市街地、1912年〜） | 済（有無はダイス：`scripts/roll_foreign.py`、wiki: editorial/dice-rolls-foreign.md）。漢口・青島は近似。鉄道附属地は置かない |

1868年の基準状態で当てた本世界線の差分（2026年12月に作者確定）：

- 旧水戸藩領（付家老中山家の領分と下野那須郡の分を含む）は那珂川家。
- 幕府領・旗本知行・交代寄合・高家・公家領・宮家領・皇室領は帝国直轄地。ただし徳川宗家領の範囲（武蔵はのちの東京府の範囲〔1920年の行政区域、島嶼を除く〕、下総の千葉郡、相模の鎌倉・三浦郡、伊豆の田方・君沢郡）では宗家領とした。
- 社寺領は統治権を所在の領主へ移した（村の他の領分に按分。社寺領だけの村は郡の最大の帰属主体へ）。
- 京は1918年編入後の京都市域（1920年の行政区域）にある農業集落とした。
- 水戸徳川家の甲斐の陣屋領8万石は八代・巨摩郡。郡の中の村は定まらないため、両郡の旧御料所の面積の半分とした（近似）。御三卿は田安・一橋の幕末の領分を当てた（清水家は領分なし）。
- 持分は石高ではなく面積比（`basis: "area"`）。

## 収集状況（2026-12-03）

| 典拠 | 状態 | 備考 |
| ---- | ---- | ---- |
| kyudaka_v2 | 取得済み | 近世村 66,581 件、形状単位（AID）59,808 件。73国（陸奥・出羽は分割後の7国）。蝦夷地・琉球を含まない |
| maff_shuraku_2015 | 取得済み | 農業集落 149,567 件（JGD2000）。KEY_AID の 139,792 行はすべて一致し、全 AID が形状を持つ |
| codh_edo_coast | 取得済み | 海岸線（ライン・ポリゴン、EPSG:4326）。郡の海岸線を江戸末期のものにするのに使う |
| codh_edo_lake | 取得済み | 江戸末期の湖沼（573形状、CC BY 4.0）。干拓前の湖面を郡から除くのに使う |
| codh_han_id | 取得済み | 408 藩。近世村の領分 286 種のうち 260 種が名前で対応づく |
| mlit_n03_1920 | 取得済み | 1920年の北海道の市町村界（郡名つき、CC BY 4.0）。北海道の郡と千島の形状の素材 |
| natural_earth_10m | 取得済み | 国の境界（パブリックドメイン）。樺太・千島北部・台湾・南洋諸島の形状の素材 |
| henriot_shanghai | 取得済み | 上海の共同租界・仏租界の拡張段階ごとの形状（CC BY 3.0） |
| ohm_concessions | 取得済み | 天津・漢口の英仏租界の形状（OpenHistoricalMap、CC0） |
| gsi_dem | 参照のみ（経路推定に使う） | 国土地理院の標高タイル（ズーム9） |
| aws_terrain_tiles | 参照のみ（経路推定に使う） | 台湾の標高（terrarium、ズーム9） |
| geonames_tw | 参照のみ（拠点に使う） | 台湾の地名と人口（CC BY 4.0） |
| posttowns | 取得済み | 五街道・主要脇往還の宿場の位置と順序（Wikidata CC0 ほか） |
| mlit_n05 | 参照のみ | 鉄道時系列。非商用のため公開データの作成には使わない |
| codh_kg | 参照のみ | CC BY-NC のため取り込まない |
| rekihaku_kyudaka_db | 参照のみ | 再配布の可否が未確認のため取り込まない |

陸奥・出羽は1868年の廃藩置国では分割されず、1870年代後半に7国（陸奥・陸中・陸前・岩代・磐城・羽前・羽後）に分割される。分割後の境は史実と異なる（wiki: [廃藩置国と国郡制](../wiki/institutions/kokugun-system.md)）。近世村データの国は史実の分割後の表記なので、国の所属はデータの国名を使わず、郡ごとの所属を `assignments/ou_province_split.json` から引く。郡は分けないため、郡単位のデータはそのまま使える。1868年時点の国は68（蝦夷地・琉球を除く）。

近世村に割り当てられていない農業集落 9,777 件は、北海道 7,542、沖縄 912、鹿児島（奄美等）383 など、取調帳の範囲外の地域が大半を占める。蝦夷地・琉球・奄美の形状を作るときの素材として使える。

## ライセンス

`geography/` の地理データ（形状・帰属の記録と、それを加工した `map/data/` の生成物）は **CC BY-SA 4.0** とする。近世村データ（CC BY-SA 4.0）から作る形状が継承するためである。

この条件は地理データの部分にだけ適用する。wiki・通史・RFC などリポジトリのほかの部分は、地理データとは別個の著作物であり、CC BY-SA の継承を受けない。

出典表示は各 `sources/<id>.json` の `attribution` による。
