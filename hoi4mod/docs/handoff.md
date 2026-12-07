# 担当間の依頼

## B 東アジア 完了報告

担当 B（east-asia）、2026-12-07。決めた事項は `decisions.md`（東アジア）、人名は `names.md`（朝鮮・中国）。ゲームは起動していない。静的検査で、州・州県・人物・特性・国民精神・技術・装備・艦艇モジュール・GFX・ローカライズキーの参照先が存在することを確かめた。部隊の配置先が自国の州であることも確かめた。

### ファイル（すべて `mod/` 以下）
- 新タグ：`common/country_tags/jmf_countries.txt`、`common/countries/JMF *.txt`（6件）、`gfx/flags/{,medium/,small/}`（ROC・FNG・JLN・HLJ・GZH・FUJ・CHI_neutrality。仮置き）
- 州：`history/states/*.txt` 78件（朝鮮6、南樺太537、満洲・内蒙古・中国本土・新疆。香港・マカオ・広州湾・台湾・チベット・モンゴルは触っていない）
- 国：`history/countries/` の KOR・CHI・ROC・FNG・JLN・HLJ・GZH・FUJ・GXC・SIC・XIC・PRC・MAN・MEN（YUN・SHX・XSM・SIK はバニラのまま）
- 部隊：`history/units/jmf_{KOR,CHI,ROC,GXC,FNG,JLN,HLJ,GZH,FUJ,SIC,XIC}_1936.txt`、`jmf_KOR_1936_naval.txt`（聯合の海軍はバニラ `CHI_1936_naval_mtg` を流用）
- 人物・特性・国民精神：`common/characters/jmf_east_asia.txt`、`common/country_leader/jmf_east_asia_traits.txt`、`common/ideas/jmf_east_asia.txt`
- バニラの上書き（変更箇所は `# JMF:`）：`common/scripted_triggers/CHI_scripted_triggers.txt`、`common/national_focus/china_nationalist.txt`（CHI の選択を外す）、`common/national_focus/china_warlord.txt`（新タグを追加し `CHI_seek_japanese_support` を無効化）、`common/on_actions/14_sea_on_actions.txt`、`common/on_actions/04_mtg_on_actions.txt`、`common/bookmarks/the_gathering_storm.txt`
- ローカライズ：`localisation/japanese/jmf_east_asia_l_japanese.yml`、`localisation/japanese/replace/jmf_east_asia_replace_l_japanese.yml`

### 新タグ
| タグ | 意味 | 首都（州） |
|---|---|---|
| ROC | 中華民国（広州）。GXC（新桂系）を自治領（`autonomy_dominion`）に持つ | 592 広州 |
| FNG | 奉天（奉天省のみ。旅順・大連を含む） | 716 奉天 |
| JLN | 吉林 | 328 |
| HLJ | 黒竜江 | 714 |
| GZH | 貴州 | 603 |
| FUJ | 福建 | 595 |

CHI＝中国諸省聯合（首都 608 北京）、KOR＝大韓帝国（525 漢城）、XIC＝陝西、SIC＝四川。MAN・MEN・PRC は開始時に存在しない。

### 第2波に渡す ID
- 国民精神：`JMF_CHI_provincial_autonomy`、`JMF_CHI_anglo_japanese_support`、`JMF_ROC_kmt_warlord_coalition`、`JMF_ROC_foreign_advisers`、`JMF_KOR_constitutional_empire`
- 指導者の特性：`JMF_constitutional_emperor`（朝鮮の皇帝）、`JMF_collective_leadership`（聯合）
- 人物：`JMF_KOR_yi_geon`（皇帝、非同盟の指導者）、`JMF_KOR_seo_byeong_ryong`（首相）、`JMF_CHI_military_council`（聯合の指導者）、ROC の指導者はバニラ `CHI_chiang_kaishek`。ほかは names.md
- フラグ：グローバル `JMF_CHI_ROC_ceasefire`（1928年以来の停戦。1939年秋の限定攻勢のイベントで外す想定）、州フラグ `JMF_qingdao_administrative_commission`（743）と `JMF_weihaiwei_british_port_zone`（597）
- 聯合と民国は戦争状態ではなく、相互に `hostile_status` の評価修正が付いている
- イベント名前空間 `jmf_china`・`jmf_korea` は未使用（イベントは作っていない）
- ブックマークの説明文キー：`JMF_KOR_/JMF_CHI_/JMF_ROC_/JMF_MANCHURIA_/JMF_WARLORDS_GATHERING_STORM_DESC`（B が定義済み）

### 未解決・注意
- 威海衛（州県 4205）は州 597 の中にあり、地図を変えずに英国領にできないので CHI 領のまま（州フラグで表すだけ）。青島も CHI 領で、州フラグで行政委員会を表す
- 州の history の `set_state_flag` はバニラに用例がない（効果として受け付けられるはずだが、ゲーム内で未確認）
- `common/countries/colors.txt` は上書きしていない（バニラにも登録のないタグが約60ある）。新タグの地図の色は各国ファイルの `color`
- 1939年のブックマーク（`common/bookmarks/blitzkrieg.txt`）はバニラのまま。B が上書きした州から1936年より後の日付ブロック（日本の占領など）を削除したので、1939年開始は壊れた状態になる。開始日を1936年のみとするなら、誰かが blitzkrieg.txt を無効化すること（所有者未定）
- バニラの雲南（YUN）は劉文輝を顧問として登用しているが、B は四川にも別人物 `JMF_SIC_liu_wenhui` を置いた（同一人物の重複）
- 空軍はどの東アジアの国にも置いていない。中華民国と地方勢力の海軍もない
- 共産党の指導者は置いていない（PRC は存在しない）

### A（日本）への依頼
- `JMF_JAP_GATHERING_STORM_DESC`（ブックマークの日本の説明文）を A のローカライズで定義してほしい。ブックマークの JAP の項目（`the_gathering_storm.txt` 171行付近）は `ideology = democratic`、ideas は空、`override_leader_portrait` なし。表示する国民精神（3件程度）と肖像の扱いを決めて、B に伝えるか直接書き込んでほしい（このファイルの日本の項目は A が直接編集してよい）
- 朝鮮の独立保障は A の `JAP - Japan.txt` の `give_guarantee = KOR` を使い、B の KOR 側には書いていない。消さないでほしい
- `14_sea_on_actions.txt` の on_startup から、日本の皇道派の警告（`SEA_japan_popup_events.10`）と1936年総選挙（`.14`）のポップアップを外した。必要なら A のイベントで置き換える
- 州 537（南樺太）・745（大連）・609（冀東）と朝鮮の6州は B が上書きしたので、A の州ファイルでは触らないでほしい。台湾 524 には CHI・PRC の中核州が残っている（A の判断）
- バニラ JAP の history の関東軍の焦燥ミッション用の変数（バニラ 278行）は、日本の国家方針から使わなければ無害

### C（欧米）への依頼
- ソ連の国家方針 `SOV_end_the_khalkhin_gol_conflict`（`soviet.txt` 15461行付近）は日本への傀儡化の戦争目標を作り、本 MOD でも到達しうる。日ソ間に国境紛争はない（wiki）ので無効化を検討してほしい
- 同じく `SOV_recover_the_kuril_islands`（15580行付近）は日本の千島（555）への戦争目標を作る。南樺太 537 は既にソ連領
- `14_sea_on_actions.txt` の on_startup にある、ソ連が北樺太 655 の資源権を日本に与える処理（63〜70行）はバニラのまま残した。不要なら知らせてほしい
- `04_mtg_on_actions.txt` と `14_sea_on_actions.txt` は B が丸ごと上書きしている。欧米の処理を変えたいときは B に依頼するか、`# JMF:` を付けて同じファイルに追記してほしい

## A 日本の初期設定 完了報告

担当 A（japan-setup）、2026-12-07。決めた事項は `decisions.md`（日本）、人名・艦名は `names.md`（日本）。ゲームは起動していない。静的検査で、括弧の対応と、参照する人物・特性・国家精神・技術・ドクトリン・装備の型・艦艇と航空機のモジュール・MIO・名前リスト・州・州県（部隊の配置先が日本の州であること）・空母の艦名（航空隊の配属先）が存在することを確かめた。表示する文字列は、日本語フォントにある字だけであることも確かめた。

### ファイル（すべて `mod/` 以下）
- 国：`history/countries/JAP - Japan.txt`（バニラを全面上書き。1939年の日付ブロックなし）
- 部隊：`history/units/jmf_JAP_1936_army.txt`（NSB）、`jmf_JAP_1936_naval.txt`（MtG）、`jmf_JAP_1936_air.txt`（BBA）。DLC なしの版は作っていない。バニラの `JAP_1936*.txt`・`JAP_1939*.txt` は使われないまま残る
- 人物：`common/characters/JAP.txt`（バニラを全面上書き）、指導者の特性 `common/country_leader/jmf_japan_traits.txt`
- 国家精神：`common/ideas/jmf_japan.txt`
- 名前リスト：`common/units/names_ships/JAP_ship_names.txt`、`common/units/names_divisions/JAP_names_divisions.txt`（いずれもバニラを上書き、グループIDはバニラと同じ）
- 州（16件）：282・528・529・530・531・532・533・534・535・536・1018・1019・1020（本土・北海道）、524（台湾）、646（サイパン）、684（カロリン）。526 琉球・555 千島・645 小笠原・648 南鳥島・633 マーシャル・647 パラオはバニラのまま（名前だけ変更）
- ローカライズ：`localisation/japanese/jmf_japan_setup_l_japanese.yml`、`localisation/japanese/replace/jmf_japan_setup_replace_l_japanese.yml`
- B の `common/bookmarks/the_gathering_storm.txt` の日本の項目に、国家精神3件と `override_leader_portrait = JAP_emperor_hirohito` を書き込んだ（B の依頼どおり）

### 第2波が使う ID
- 国家精神（開始時にすべて付与）：`JMF_JAP_showa_emperor`、`JMF_JAP_modern_feudalism`、`JMF_JAP_genroin_nomination`、`JMF_JAP_war_requires_genroin_consent`、`JMF_JAP_civilian_control`、`JMF_JAP_kazoku_asset_dominance`、`JMF_JAP_fiscal_principles_1925`、`JMF_JAP_social_concertation`、`JMF_JAP_maritime_trade_defence_agreement`（1937-04-01 の同盟発効で外す想定）、`JMF_JAP_strategic_stockpile`。ほかにバニラの `JAP_separate_air_services`（隠し）と `MTG_naval_treaty_adherent`（1936-12-31 に `remove_naval_treaty_effect = yes` で外す）
- 国のフラグ：`JMF_JAP_setup_1936`（本MODの初期設定の印）、`JMF_JAP_cabinet_progressive_minken`（開始時の進歩・民権連立。政変で外し、進歩・改進連立のフラグを立てる想定）
- 指導者：民主 `JMF_JAP_usami_tsunemasa`（開始時の首相）、**`JMF_JAP_haga_naoyoshi`（1936年の政変後の首相。定義済み・未登用。`recruit_character` のあと `promote_character` で就任させる）**、中道 `JMF_JAP_mori_motoharu`、共産 `JMF_JAP_miura_kenkichi`、ファシズム `JMF_JAP_katsuragi_hayato`（仮定のルート）
- 政治顧問：`JMF_JAP_katagiri_yuzo`（社会民権党）、`JMF_JAP_horie_kiyoomi`（立憲改進党）、`JMF_JAP_murase_toshi`（国民協同党）、`JMF_JAP_takamizawa_junichi`、`JMF_JAP_nabeshima_naonobu`（興業会）、`JMF_JAP_aoyama_tadashige`（諸侯協同会）。軍の首脳ほかは `names.md`
- 指導者の特性：`JMF_JAP_coalition_premier`、`JMF_JAP_minority_premier`、`JMF_JAP_genroin_grandee`、`JMF_JAP_parliamentary_marxist`、`JMF_JAP_state_reformist_agitator`、`JMF_JAP_constitutional_sovereign`（未使用。天皇を指導者にする分岐があれば）
- 党名：開始時は `JAP_democratic_party(_long)` を「国民進歩党（進歩・民権連立）」に上書き済み。政変後は `set_party_name = { ideology = democratic name = JMF_JAP_democratic_party_progressive_kaishin long_name = JMF_JAP_democratic_party_progressive_kaishin_long }`
- 選挙：`last_election = "1936.1.1"`・48か月。1936年の両院同時改選はイベントで行い、そのとき `set_politics` で `last_election` を改選日に直すと、次の自動の選挙が1940年の同じ時期になる
- 艦型名（`version_name`）：白山型・大山型・比良型・天鶴型・蒼鷹型・若鷲型・乗鞍型・八甲田型・石狩型・遠賀型・吉井型・室戸型・甲型駆逐艦・乙型護衛駆逐艦・丙型海防艦・大型潜水艦・中型潜水艦。新造の空母・防空戦艦・護衛空母の設計は第2波で `create_equipment_variant` を追加する
- 機種名：八年式/十年式艦上戦闘機、九年式艦上爆撃機、七年式/十年式艦上攻撃機、九年式陸上攻撃機、八年式水上偵察機、七年式戦闘機、八年式軽爆撃機、九年式重爆撃機
- 名前リストのグループ：小型護衛艦用 `JMF_JAP_KAIBOKAN` を追加（ほかはバニラのグループID）

### 未解決・注意（ゲーム内で確かめてほしいこと）
- 艦名・艦型名・機種名・師団名を日本語で `.txt` に書いた（UTF-8 BOM）。表示と、OOB の `version_name`・空母の航空隊（`"天鶴" = { … }`）が日本語のキーで正しく結び付くかは未確認
- 首都の州県が京都になるか（州531の勝利点を京都40・大阪35にした。首都の州県は州内で勝利点が最大の州県になる前提）
- バニラの日本の国家方針ツリー `japan.txt` は第2波で置き換えるまで残る。ツリーと `common/decisions/JAP.txt`・`events/SEA_Japan.txt` などは、上書きで消えたバニラの人物を参照するため、ツリー由来の参照エラーが出る。ツリー以外（決定・イベント・MIO・on_actions など）から参照される45人は、空の定義（役割なし・未登用）で残した
- 人物の肖像は指定していない（アジアの汎用肖像になる）。昭和天皇はバニラの肖像
- 科学者2人は 1.20 の特別計画の仕組み用。作者は GtD を持たないので、特別計画が使えない場合は無害な定義として残るだけ
- `give_guarantee = KOR`（朝鮮の独立保障）は B の KOR が開始時に州を持つことが前提
- バニラの `common/ai_strategy/JAP.txt` と AI の戦略計画は中国・南進向けのまま（担当未定）
- 那珂川家の「珂」は日本語フォントに無い。第2波で那珂川家（重電機・常陸北部）を企業・人物で出すときは表記を工夫する必要がある（今回は名前を出していない）

### 第2波への提案（企業・MIO）
バニラの MIO（`JAP_*_organization`）は設計チームとしてそのまま使った。wiki に合わせた作り替えの候補（`docs/research/japan-military-economy.md` §4 の表）：尾張徳川系の航空機・自動車、東洋航空機（尾張徳川と独立系の機械資本）、中島系、鍋島家・浅野家の造船、岩崎・三菱の造船と大型機関、南部製鉄（一貫製鉄）、松江松平系の特殊鋼、日本精密工業（福井松平・藤堂）、那珂川系・細川系の重電機、海事通信共同事業（無線）。日産・東京自動車工業・日立は wiki に無いので置き換える

## C 欧米 完了報告

担当 C（europe-usa）、2026-12-07。決めた事項は `decisions.md`（欧米）、変更ファイルと年表の対応は `europe-usa-changes.md`、人名は `names.md`（欧米。架空の人物はなし）。ゲームは起動していない。静的検査で、括弧の対応、イベントIDの定義と発火元、ローカライズキーの有無、表示文字が日本語フォント（3,325字）にあること、参照するタグ・州・国家方針ID・GFX・陣営のゴール/規則・修正値の名前がバニラ（または B の新タグ ROC）に存在することを確かめた。

### ファイル（すべて `mod/` 以下）
- 新規：`common/on_actions/jmf_on_actions_europe_usa.txt`、`common/scripted_effects/jmf_europe_usa_effects.txt`、`common/scripted_triggers/jmf_europe_usa_triggers.txt`、`common/factions/templates/jmf_factions.txt`、`common/factions/rules/jmf_faction_rules.txt`、`common/factions/rules/groups/jmf_rule_groups.txt`、`common/ideas/jmf_europe_usa.txt`、`common/opinion_modifiers/jmf_europe_usa_opinion_modifiers.txt`、`common/ai_strategy/jmf_europe_usa.txt`、`events/jmf_europe.txt`、`events/jmf_usa.txt`、`events/jmf_news.txt`、`localisation/japanese/jmf_europe_usa_l_japanese.yml`
- バニラの上書き（変更行は `# JMF:`）：`events/GOT_Generic_Events.txt`、`events/USA.txt`、`common/national_focus/germany.txt`、`common/national_focus/usa.txt`、`common/ai_strategy_plans/SOV_historical_strategy_plan.txt`

### 第2波が使う効果（どのスコープから呼んでもよい。二重に呼んでも安全）
- `JMF_sign_anglo_japanese_alliance = yes`：条約の署名（1937-01-22）。フラグ `JMF_AJ_treaty_signed`、ニュース `jmf_news.5`
- `JMF_form_anglo_japanese_alliance = yes`：条約の発効（1937-04-01）。英国が陣営を「日英同盟」（`faction_template_jmf_anglo_japanese_alliance`）で作り直し、日本と英国の植民地を加える。日本は他の陣営から抜ける。日本の国民精神 `JMF_JAP_maritime_trade_defence_agreement` を外す。フラグ `JMF_AJ_alliance_in_force`、ニュース `jmf_news.6`
- `JMF_JAP_enter_war_with_germany = yes`：日本の対独参戦（1940-09-26）。英国が対独参戦していることが前提。`JAP` を英国側の戦争に `add_to_war` で加える。フラグ `JMF_JAP_at_war_with_GER`
- C の英国側イベント `jmf_europe.1`（1937-01-22）・`jmf_europe.2`（1937-04-01）が同じ効果を呼ぶ。第2波の日本側イベントが先に呼んでもよく、その場合 C のイベントは何もしない（トリガーで弾く）。日本側でニュースを重ねて出さないこと

### 第2波が使うフラグ（グローバル）
- 第2波がセットする：`JMF_AJ_joint_war_agreed`（1940-09-25 の日英共同承認。これが立つまで英国の AI は日本を戦争に呼ばず、日本の AI は英国の呼びかけを拒む。`JMF_JAP_enter_war_with_germany` も立てる）、`JMF_AJ_alliance_blocked`（日英同盟が成立しない仮定ルートで、発効前に立てると C の同盟処理が止まる）
- C がセットする：`JMF_UK_at_war_with_GER`（英国の対独参戦。既定 1940-09-11。日本の参戦イベントのトリガーに使う）、`JMF_AJ_treaty_signed`、`JMF_AJ_alliance_in_force`、`JMF_FRA_at_war_with_GER`、`JMF_GER_western_offensive_launched`（1940-09-10）、`JMF_GER_winter_defence`（12-01）、`JMF_meuse_crossing_1_failed`・`_2_failed`、`JMF_winter_war_started`・`JMF_winter_war_ceasefire`・`JMF_winter_war_peace`、`JMF_naval_treaties_expired`（1937-01-01）、`JMF_second_london_conference_failed`（1936-03-25）、`JMF_USA_naval_expansion_act_1937`、`JMF_USA_ROC_credit_offered`（1940-11-06）、`JMF_USA_1940_election_fdr`、開始時の前提 `JMF_no_uk_guarantee_to_poland`・`JMF_GER_JAP_estranged`・`JMF_USA_no_aid_to_bloc`・`JMF_GER_advisers_in_ROC`
- 国のフラグ：`JMF_AJ_treaty_party`（日英同盟の陣営に入れる国。陣営の加盟規則がこれを見る）、`JMF_dominion_at_war_with_GER`、`JMF_NZL_non_belligerent`
- スクリプトのトリガー：`JMF_AJ_alliance_can_form`、`JMF_AJ_alliance_active`、`JMF_is_british_dominion`、`JMF_before_western_offensive`
- イベント番号：`jmf_news` は C が1〜19を使った。第2波は100以降を使ってほしい（日本の参戦・対フィンランド援助・日英の示威などのニュース）

### 第2波（日本）への注意
- 日本の対フィンランド援助（1939-12 承認、1940-03 第一回到着）は第2波。フィンランドの冬戦争は 1939-11-30 開始（`jmf_europe.8`）、1940-11-20 停戦（`JMF_winter_war_ceasefire`）。米国は援助しない（AI戦略）
- 英国の対独参戦はイベント `jmf_europe.14` で、ドイツのベルギー・オランダ侵攻の翌日。日本の参戦は日付固定でなく `JMF_UK_at_war_with_GER` を見て「14日後に共同承認、15日後に宣戦」とすると、予定外の展開にも追従する
- C の AI 戦略 `JMF_JAP_no_automatic_war_entry`（日本の AI は `JMF_AJ_joint_war_agreed` まで英国の呼びかけを拒む）と、独日の陣営・宣戦を避ける戦略は C のファイルにある。日本の AI 戦略を第2波で作るときは重複してよい
- 三国同盟（日本の国家方針 `JAP_sea_tripartite_pact` など）・防共協定への日本の参加・南進と米英蘭の対日禁輸（`events/SEA_Japan.txt` の 12110行付近の禁輸イベント）は日本側の内容なので、第2波の日本の国家方針・イベントの置き換えで無効にしてほしい（C はドイツ側の `GER_befriend_japan` と防共協定の招請先を止めた）
- 日英の示威（1940-11）と米国の借款（`jmf_usa.5`、`JMF_USA_ROC_credit_offered`）は連動させてよい

### 未解決・注意（ゲーム内で確かめてほしいこと）
- 陣営テンプレートの独自の加盟規則（`joining_rule_jmf_treaty_parties_only`）と規則グループが 1.20 で受け付けられるか。だめなら規則を外し、AI戦略（`alliance` の負値）だけで足りる
- `add_to_faction` が加盟規則を確かめるか不明。フラグを先に立ててから加えているので、どちらでも動くはず
- 陣営の指導国（英国）の宣戦で加盟国が自動参戦しないこと（バニラの AI 戦略の用例から「呼びかけ」方式と判断した）。従属国の自治領も呼びかけ方式と見て、断れる規則を付けた。もし自治領が英国の参戦と同時に自動参戦するなら、自治領の参戦日の再現は従属関係を外さない限りできない
- on_declare_war がスクリプトの `declare_war_on` でも発火するか。発火しない場合に備え、ベルギー侵攻の効果とフランスの参戦（1939-09-25）にも同じイベントの予約を重ねた
- フランス・ベルギーが1940-12-04 まで降伏しないこと、ドイツがミューズの西に橋頭堡を作らないことは、AI 戦略と国民精神の補正で寄せただけで保証はない（降伏そのものを止める仕組みは HoI4 にない）。フランスが降伏するとバニラのヴィシーのイベントが動く（00_on_actions.txt は上書きしていない）
- ドイツの AI がポーランドに侵攻する時期・独ソ不可侵条約・ポーランド分割はバニラ任せ（予備で 1939-09-20 に侵攻させる）
- ペツァモの支配者の変更（`set_state_controller_to`）で、州内のフィンランド軍がどう扱われるか
- ソ連の平和的なバルト三国の併合（バニラのイベント・決定の経路）は止めていない。AI の宣戦だけを1941年まで止めた
- 1941年以後は wiki に記述がないので、多くの AI 戦略は 1941-01-01（西部戦線は 1941-03-01）で切れ、バニラの AI に戻る

### A への依頼
- 1937-01-01 の軍縮条約失効の処理（`jmf_europe.29`）は、日本を含む全条約国から `remove_naval_treaty_effect` で条約の国民精神を外す。A の「1936-12-31 に外す」想定と重なるので、日本側で別に外す処理は不要
- 日本の history で日本を陣営に入れないこと（1937-04-01 に C の効果が英国の陣営に加える）

### B への依頼
- ドイツの国家方針 `GER_befriend_china` は `event_target:WTT_current_china_leader` を相手にする。本世界線でドイツが支援するのは中華民国（ROC）なので、このイベントターゲットが ROC を指すようにしてほしい（バニラでは on_startup 等で中国の指導国が入る）
- ソ連の国家方針 `SOV_support_the_kuomintang` も同じく ROC を支援する想定で問題ないか確認してほしい（C は触っていない）
- B の依頼への回答：`SOV_end_the_khalkhin_gol_conflict`・`SOV_recover_the_kuril_islands` は、歴史 AI 計画で `SOV_prepare_a_war_with_japan` ごと取らないようにし、ソ連の AI は1941年まで日英に宣戦しない（AI 戦略）。プレイヤーのソ連は取れる。`14_sea_on_actions.txt` の北樺太 655 の資源権（ソ連→日本）は残してよい（wiki は日本がソ連から石油を買うとする）

## 統括の対応（2026-12-07）
- BOM：`common/country_tags` などBOMを使わないフォルダのBOMを除去（BOM付きだと国タグが読めず起動時に落ちた）。規約に追記
- 1939年ブックマーク：`common/bookmarks/blitzkrieg.txt` を空ファイルで上書きして無効化
- C→B の依頼「`GER_befriend_china` を ROC に」：`WTT_current_china_leader` は中国の正統な指導国（＝国際承認された聯合 CHI）を表し、中国の政争の仕組み全体が使うため CHI のまま残した。代わりにドイツの国家方針 `GER_befriend_china` の範囲だけで相手を ROC に置き換えた（`germany.txt` 15865〜15989行の `# JMF:` 行）。その後に届くイベント `wuw_GER_diplomacy.29` の中身は未確認
- 未対応：ソ連の `SOV_support_the_kuomintang` と装備供与ディシジョン `SOV_send_infantry_equipment_asia` は CHI 宛て。wiki ではソ連が支援するのは ROC。ソ連の国家方針とディシジョンの上書きが要るので後回し
- ゲームでの確認（1回目）：第1波の3担当分で起動し、メニューまでの `error.log` はバニラ由来と旧日本ツリー由来のみ（docs/test/）
- 新タグ6か国の人名生成リスト：`common/names/jmf_names.txt` を追加（CHI のリストを流用、BOMなし）。開始後の `error.log` に出た『名前を生成できない』エラーへの対応

## 2a 国内 完了報告

担当 2a（japan-domestic）、2026-12-07。決めた事項は `decisions.md`（日本の内政・仮定ルート）。新しい架空の人名は無い（奉還した4家は wiki の家名、人物は A の定義を使った）。ゲームは起動していない。静的検査で、括弧の対応、国家方針の座標の重複が無いこと、イベントの定義と発火元、ローカライズキーの有無、表示文字が日本語フォント（3,325字）にあること、修正値・効果・条件の名前がバニラの documentation にあること、GFX（国家方針・国家精神・ディシジョン・イベント・BOP）が vanilla の interface にあることを確かめた。

### ファイル（すべて `mod/` 以下）
- 国家方針ツリー：`common/national_focus/japan.txt`（バニラを全面上書き。`focus_tree` の id は `japan_jmf_focus`、JAP に +100、`default = no`、`continuous_focus_position = { x = 20 y = 1200 }`）。2a の70件は x = 0〜32。2b の枝は `shared_focus = JMF_JAP_second_london_conference`・`JMF_JAP_federation_joint_management`・`JMF_JAP_aviation_first_doctrine`・`JMF_JAP_selective_conscription_expansion` の4行で取り込む（2b のファイル側に4件とも定義済みであることを確認）
- 勢力均衡：`common/bop/jmf_japan_bop.txt`（`JMF_JAP_bop`、左 `JMF_JAP_bop_imperial`・右 `JMF_JAP_bop_fief`）、静的修正 `common/modifiers/jmf_japan_domestic_bop_modifiers.txt`（ownership にないファイル。jmf_ 接頭辞で新設）
- on_actions：`common/on_actions/jmf_on_actions_japan_domestic.txt`（on_startup で `set_power_balance` 初期値 +0.2、日付イベントの予約）
- イベント：`events/jmf_japan.txt`（jmf_japan.1〜5・10〜13・20〜21・30〜31・40〜41・50〜51・60）、`events/jmf_news_japan_domestic.txt`（jmf_news.150〜156）
- ディシジョン：`common/decisions/jmf_japan_domestic.txt`、`common/decisions/categories/jmf_japan_domestic_categories.txt`（`JMF_JAP_lordship_decisions`＝BOP の分類、`JMF_JAP_genroin_club_decisions`、`JMF_JAP_hokkaido_decisions`）
- 国家精神：`common/ideas/jmf_japan_domestic_focus.txt`（31件。国家方針と同名になる精神は `_idea` を付けた）
- スクリプト：`common/scripted_effects/jmf_japan_domestic_effects.txt`、`common/scripted_triggers/jmf_japan_domestic_triggers.txt`
- ローカライズ：`localisation/japanese/jmf_japan_domestic_l_japanese.yml`（BOM付き）

### 日付のイベント（on_startup で予約）
1936-03-16 領主権奉還（安藤・稲葉）`jmf_japan.4`／1936-06-30 両院同時改選 `jmf_japan.1` →07-05 連立の解消 `.2` →07-15 首班指名・進歩・改進内閣 `.3`（首相を芳賀直義に交代、党名変更）／1937-06-15 領主権奉還（大給松平・佐土原島津）`.5`／1940-06-30 第17回総選挙 `.20` →07-15 連立の継続 `.21`

### 他担当が使える ID
- 国のフラグ（2a が立てる）：`JMF_JAP_elections_1936_held`、`JMF_JAP_cabinet_progressive_kaishin`（07-15 に立て、`JMF_JAP_cabinet_progressive_minken` を外す。仮定ルートに入ると外す）、`JMF_JAP_rearmament_agreed`（国家方針「両院合意の再軍備」）、`JMF_JAP_imperial_order_ordinance_enacted`、`JMF_JAP_quorum_amendment_passed`、`JMF_JAP_family_policy_failed`／`_passed`、`JMF_JAP_emergency_rearmament_1938`（追加予算）、`JMF_JAP_rodo_tolerated`／`JMF_JAP_rodo_banned`、`JMF_JAP_election_1940_held`、`JMF_JAP_coalition_renewed_1940`、`JMF_JAP_hypothetical_route`（三つの仮定ルートのどれかで政体が変わった）、`JMF_JAP_route_genroin`・`JMF_JAP_route_reform`・`JMF_JAP_route_rodo`、`JMF_JAP_lordship_ended`（全面奉還・領主権の廃止。BOP は外れる）、`JMF_JAP_bop_reached_imperial_end`・`JMF_JAP_bop_reached_fief_end`
- グローバルフラグ：`JMF_AJ_alliance_blocked`（国家改造内閣の成立時、または労農政権の「日英同盟の見直し」で、同盟が未発効なら立てる）、`JMF_JAP_left_anglo_japanese_alliance`（発効後に労農政権が陣営を離れた）
- スクリプト条件：`JMF_JAP_on_parliamentary_line`（民主主義で仮定ルートに入っていない）、`JMF_JAP_bop_fief_leaning`・`JMF_JAP_bop_imperial_leaning`、州の `JMF_JAP_is_home_state`
- スクリプト効果：`JMF_JAP_bop_to_imperial_small/medium`・`JMF_JAP_bop_to_fief_small/medium`（BOP を ∓0.05／0.10）。2b の国家方針から BOP を動かしたいときに使ってよい
- 国家精神：主線 `JMF_JAP_three_party_agreement`→`JMF_JAP_coalition_1940`、`JMF_JAP_genroin_nomination_quorum`（A の `JMF_JAP_genroin_nomination` と差し替え）、`JMF_JAP_strategic_stockpile_expanded`（A の備蓄と差し替え）、`JMF_JAP_fiscal_principles_suspended`（A の財政原則と差し替え）ほか

### 未解決・注意（ゲーム内で確かめてほしいこと）
- BOP の初期化を history ではなく on_startup の `set_power_balance` で行った。開始画面から勢力均衡が表示されるか、画像（スイスの BOP を流用）が出るか
- 遅延で予約したイベント（`days =`）の `trigger` が発火時に評価される前提で、1940年の選挙を仮定ルートでは出さないようにした
- `events/jmf_news_japan_domestic.txt` でも `add_namespace = jmf_news` を宣言している（C のファイルと重複）。問題が出たら消してよい
- 2b の海軍の国家方針 `JMF_JAP_emergency_programme`（緊急整備）と、2a の経済の国家方針「緊急整備の追加予算」（`JMF_JAP_emergency_rearmament_budget`、イベント `jmf_japan.13`）は別物として両方ある。2b の `available` にある `JMF_JAP_emergency_programme_approved` は 2a からは立てていない。予算の承認と連動させるなら、2a のイベントで立てるよう依頼してほしい
- 艦艇建造公債（`JMF_JAP_warship_construction_bonds`）は 2a の経済の枝に置いた（2b の海軍の枝には無いことを確認）
- 企業・MIO（領主家の企業集団）は作っていない。A の提案（handoff の A 節）は未着手
- 「財政原則の停止」は wiki に記述が無い仮定。1940年9月の参戦後に取れる
- 全面奉還・領主権の廃止の後は BOP を `remove_power_balance` で外す。領主権の枝の国家方針は `JMF_JAP_lordship_ended` で取れなくなる

## 2b 対外・軍事 完了報告

担当 2b（external）、2026-12-07。決めた事項は `decisions.md`（日本の対外・軍事・仮定ルート）、新しい艦型名は `names.md`（日本の艦型の下）。ゲームは起動していない。静的検査（括弧の対応、国家方針の座標の重複・x >= 36、前提・排他の参照先、イベントの定義と発火元、ローカライズキーの有無と重複、表示文字が日本語フォント（3,325字）にあること・全角の＋／［］と全角スペースが無いこと、BOM、修正値・技術分類の名前、GFX（国家方針・国家精神・ディシジョン・イベント）、C の効果・条件・評価修正の参照先）で確かめた。

### ファイル（すべて `mod/` 以下）
- 国家方針：`common/national_focus/jmf_japan_external_shared.txt`（`shared_focus` 64件、BOM付き。座標は絶対値で x 36〜79、`relative_position_id` は使わない）
- イベント：`events/jmf_japan_foreign.txt`（jmf_japan_foreign.1〜18。うち .9・.17 は英国に出る）、`events/jmf_japan_navy.txt`（jmf_japan_navy.1〜4）、`events/jmf_news_japan_external.txt`（jmf_news.100〜105。`add_namespace = jmf_news` を重ねて宣言）
- 予約：`common/on_actions/jmf_on_actions_japan_external.txt`（on_startup の日付予約、on_daily_JAP で C のフラグに連動、on_annex でアンシュルス）
- ディシジョン：`common/decisions/jmf_japan_external.txt`、`common/decisions/categories/jmf_japan_external_categories.txt`（分類 `JMF_JAP_external_decisions`）
- 国家精神：`common/ideas/jmf_japan_external_focus.txt`（12件、うち `JMF_CHI_joint_defence_programme` は聯合に付ける）
- 評価修正：`common/opinion_modifiers/jmf_japan_external_opinion_modifiers.txt`（ownership に無いファイル。jmf_ 接頭辞で新設）
- AI：`common/ai_strategy/JAP.txt`（バニラを全面上書き）、`common/ai_strategy_plans/JAP_historical_strategy_plan.txt`（主線の計画 `JMF_JAP_main_line_plan` に置き換え）、`common/ai_strategy_plans/JAP_alternate_strategy_plan.txt`（空にして無効化）
- バニラの無効化：`common/decisions/JAP.txt`（写し。13件の allowed に `always = no # JMF:`）、`common/decisions/categories/JAP_decision_categories.txt`（写し。日本専用の19分類の allowed に `always = no # JMF:`。ビルマの分類はそのまま）
- ローカライズ：`localisation/japanese/jmf_japan_external_l_japanese.yml`（BOM付き）
- scripted effects/triggers は作らなかった（C の効果・条件をそのまま使う）。艦型の `create_equipment_variant` は BOM付きの国家方針ファイルに直接書いた（scripted_effects はバニラが BOM なしのため、日本語の文字列を置かない）

### 4つの根（2a の japan.txt が `shared_focus =` で取り込み済み）
- 外交・日英同盟 `JMF_JAP_second_london_conference`（x36〜45）：交渉 → 仮調印 → 署名 → 批准と発効 → 同盟協議会／豪州・NZの基地使用 → 海域計画／フィンランド援助 → 東洋任務の分担／米華借款への対応。仮定の小分岐 `JMF_JAP_independent_maritime_course`（交渉と排他）→ 武装中立／米国との和解 → 現状維持協定／日米通商
- 大陸・朝鮮 `JMF_JAP_federation_joint_management`（x46〜51）：鉄道・港湾の借款 → 共同防衛部隊 → 軍用輸送基盤／軍需調達・修理基盤 → 追加警備の協議 → 限定海軍示威の計画。朝鮮独立保障の再確認 → 経済協力（茂山の鉄の資源権）→ 海軍への協力
- 海軍 `JMF_JAP_aviation_first_doctrine`（x55〜67）：共通の艦上機規格 → 発動機の日英協力 → 無線・電波兵器／搭乗員養成。建艦中核案 → 大型空母（紅鶴型）・防空戦艦（大雪型）・護衛空母（春燕型）→ 三任務論・艦隊防空・護衛艦艇の量産 → 基地調査・緊急整備・六海域の護衛部隊 → 千島・小笠原の重点基地・二つの打撃艦隊・アジア・インド洋の海上交通路防衛。航空の枝：基地航空隊 → 陸上攻撃機・離島の航空隊 → 哨戒 → 不沈空母
- 陸軍 `JMF_JAP_selective_conscription_expansion`（x70〜79）：動員計画 → 予備役の訓練・自動車化 → 予備師団の編成計画・帝国工業規格の兵器 → 戦時の師団増設。沿岸防備 → 北海道・台湾の守備 → 海峡要塞。陸軍航空 → 戦闘機・本土防空 → 年産3,500機

### 日付のイベント（AI でも起きる）
1936-06-01 交渉開始 `.1`／11-20 仮調印 `.2`（ニュース 100）／1937-01-22 署名 `.3`／04-01 発効 `.4`（C の効果を呼ぶ。ニュースは C）／アンシュルス+20日（予備 1938-05-01）緊急整備 `jmf_japan_navy.1`／1938-06-14 豪州 `.5`・07-05 NZ `.6`／独仏開戦+3日 `.7`／1939-10-20 追加警備の協議 `.8`→英国 `.9`（AI は拒否）→不成立 `.10`／冬戦争+14日 援助枠 `.12`→+91日 到着 `.13`（ニュース 101）／1940-03-31 基地完成 `navy.2`／英国の参戦+14日 共同承認 `.14`（`JMF_AJ_joint_war_agreed`）→+1日 宣戦 `.15`（`JMF_JAP_enter_war_with_germany`、ニュース 102）→+35日 引継ぎ `navy.3`／借款+12日 `.16`→英国 `.17`→計画開始 `.18`

### フラグ
- 2b が立てるグローバル：`JMF_AJ_negotiations_opened`、`JMF_AJ_treaty_initialled`、`JMF_AJ_joint_war_agreed`、`JMF_AJ_joint_war_declined`（仮定）、`JMF_AJ_alliance_blocked`（独自の海洋路線）、`JMF_anschluss_occurred`、`JMF_JAP_extra_deployment_proposed`、`JMF_AJ_extra_deployment_failed`／`_agreed`、`JMF_AJ_naval_demonstration_planning`、`JMF_AJ_naval_demonstration_held`、予約用 `JMF_JAP_joint_war_scheduled`・`_finland_aid_scheduled`・`_us_loan_response_scheduled`・`_franco_german_war_noted`・`_us_naval_act_noted`
- 2b が立てる国（JAP）：`JMF_JAP_emergency_programme_approved`、`JMF_JAP_AST_base_consent`・`JMF_JAP_NZL_base_consent`、`JMF_JAP_finland_aid_approved`、`JMF_JAP_eastern_duties_started`、`JMF_JAP_independent_course`、`JMF_JAP_alliance_course`、`JMF_JAP_island_base_survey_done`、`JMF_JAP_kuril_bonin_bases_started`・`_complete`、`JMF_JAP_reserve_divisions_planned`、`JMF_JAP_demonstration_plan_ready`
- 使う他担当のフラグ：C の `JMF_second_london_conference_failed`・`JMF_naval_treaties_expired`・`JMF_AJ_treaty_signed`・`JMF_AJ_alliance_in_force`・`JMF_FRA_at_war_with_GER`・`JMF_UK_at_war_with_GER`・`JMF_winter_war_started`・`JMF_USA_naval_expansion_act_1937`・`JMF_USA_ROC_credit_offered`、2a の `JMF_JAP_emergency_rearmament_1938`（緊急整備の国家方針の条件に加えた）・`JMF_JAP_left_anglo_japanese_alliance`（共同承認・借款対応・追加派兵のイベントを止める）

### 2a への依頼
- 労農政権で陣営を離れる（`JMF_JAP_left_anglo_japanese_alliance`）ときは、2b の国家精神 `JMF_JAP_anglo_japanese_alliance_idea` も外してほしい（発効時に 2b のイベント・国家方針が付ける）
- AI の戦略計画 `JMF_JAP_main_line_plan` には 2b の主線の国家方針だけを並べた。2a の主線の国家方針を加えたいときは知らせてほしい（2b が書き足す）
- 2a の緊急整備の追加予算のイベントで `JMF_JAP_emergency_programme_approved` を立てる必要は無い（2b の国家方針は `JMF_JAP_emergency_rearmament_1938` でも開くようにした）

### C への連絡
- 英国に出る 2b のイベント：`jmf_japan_foreign.9`（日本の追加派兵の提案。AI は拒否）、`.17`（限定示威の計画。AI は同意）
- 日本の参戦は C の効果 `JMF_JAP_enter_war_with_germany` を `.15` で呼ぶ。共同承認のフラグ `JMF_AJ_joint_war_agreed` は `.14` で立てる
- 同盟の署名・発効は 2b の日本側イベントも同じ日に C の効果を呼ぶ（ニュースは C の効果の中だけ）

### 未解決・注意（ゲーム内で確かめてほしいこと）
- `jmf_news` の `add_namespace` を C・2a・2b の3ファイルで宣言している
- 新艦型の生産：紅鶴型（空母の第1船体に甲板4と巡洋艦の装甲3）・大雪型（戦艦の第2船体）・春燕型（空母の第1船体に甲板1）は国家方針の完了時に設計を作り、すぐ生産の列に入れる。部品（`ship_armor_cruiser_3`・`ship_armor_bb_2` は A の技術 `basic_heavy_armor_scheme` で解禁）が使えるか、`version_name` が日本語で結び付くか
- 護衛空母の船体（`ship_hull_escort_carrier`）は GtD の特別計画が要るので使っていない。空母の第1船体の小型版なので建造費は実物より高い
- 千島（州555、州県1399）・小笠原（州645、州県13025）の軍港の段階は、国家方針の建設とイベントの即時完成で重なることがある（上限の範囲内）
- 豪州・NZの基地使用は同じ陣営の国どうしでは港を共用できるので、`docking_rights`・`air_base_access` は主に表示上の意味しかないかもしれない
- `events/SEA_Japan.txt` は上書きしていない。自発的に起きるイベントはすべてバニラの国家方針・NCNS・バニラの人物・中国との戦争を条件にしていて、主線では起きないことを確かめた。対日禁輸（`SEA_japan_popup_events.40`）は日本が中国と攻勢の戦争をして武漢などを支配したときだけ起きるので、2a のファシズムのルートでは起こりうる（妥当と判断して残した）
- バニラ `00_on_actions.txt` の `JAP_AI_RANDOM_*` フラグは残るが、参照する AI 計画を消したので無害
- 1941年以後は wiki に記述が無いので、日本の AI の対米・対ソ不戦は 1941-01-01 で切れる
- 2a と 2b の連結：(1) 経済の「緊急整備の追加予算」（`JMF_JAP_emergency_rearmament_budget`）の前提を日付から、海軍の緊急整備の決定フラグ `JMF_JAP_emergency_programme_approved` に変えた。(2) 労農政権の同盟見直しイベント `jmf_japan.51` の離脱の選択肢で、`JMF_JAP_anglo_japanese_alliance_idea` も外すようにした
- ゲームでの確認（2回目、第2波まで）：メニューまでの `error.log` はバニラ由来の10行のみ。日本で開始して国家方針ツリー・勢力均衡・補ったフォントを作者が確認し、問題なし。2a の `recruit_character`（scripted effect では使えない）を外し、ツリーIDをバニラと同じ `japan_wtt_focus` にした
- 既知の軽微な問題：開始後に画面を開くと `Icon definition "_small" does neither look like a file path…` が12回出る。発生元は未特定（肖像のない人物か、アイコン名の空の定義が疑わしい）。見た目の不具合は報告なし
- 未確認：1936〜1940年の日付どおりのイベントの連鎖（観戦モードで長時間進める試験が必要）

### B 追補（観戦テストへの対処、2026-12-07）
- 原因：1937-10-17 の「中華民国→広西独立共和国」の宣戦は、広西（中華民国の自治領）の AI が軍閥ツリーの `CHI_opposition`（バニラで広西の AI 重み×10）を取ったため。宗主国が `is_literally_china` だと、宗主国は自治を解いて傀儡化の戦争目標を得る（B が ROC を `is_literally_china` に加えたことで発動）。「広西独立共和国」は GXC の民主主義政権の国名（バニラのローカライズ）
- 対処：`china_warlord.txt` で `CHI_opposition` を従属国には不可、`CHI_cooperation_with_the_nationalists` を ROC の従属国にも可とした。`common/ai_strategy/jmf_east_asia.txt` を新設し、1939-09-01 まで中国の諸勢力と朝鮮の AI が互いに宣戦しないようにした
- game.log の東アジアの宣戦はこの1件のみ（ほかは欧州・冬戦争）
- ソ連の中国支援：`SOV_support_the_kuomintang` と `SOV_send_infantry_equipment_asia` の対象を ROC にした。**B は `common/national_focus/soviet.txt` と `common/decisions/SOV.txt` を上書きした（C は未上書きだった）**。C がこれらを変えるときは、同じファイルに `# JMF:` を付けて追記し、B の変更（「CHI→ROC」）を残してほしい
- 第2波への依頼：1939年秋の中華民国の限定攻勢（CHI 対 ROC。湖南北部から湖北・江西の省境）をイベントで起こし、`JMF_CHI_ROC_ceasefire` を外す。AI 戦略の宣戦抑止は 1939-09-01 で切れる

## 2b 修正（観戦試験1回目）

担当 2b、2026-12-07。セーブ（melted_1）と game.log で原因を確かめた。ゲームは起動していない。修正後に静的検査をやり直し、エラーは無い。

### 原因
- **.5・.6・.8（→.9〜.11）・.16（→.17・.18）**：トリガーの `JMF_AJ_alliance_active = yes`（C の条件）が、同盟の成立後もずっと偽だった。C の条件は `ENG = { has_faction_template = faction_template_jmf_anglo_japanese_alliance }` で判定するが、セーブの陣営「日英同盟」は `template="original_generic_faction_template"` として保存されている（名前と加盟国は正しい）。そのため予約したイベントは日付どおり呼ばれたが、トリガーで捨てられた（`JMF_JAP_us_loan_response_scheduled` が立ったのに .16 が出なかったのもこのため）。予約・スコープ・`is_triggered_only` の書式には問題が無かった
- **.7・.14・.15・navy.3**：C のフラグ（`JMF_FRA_at_war_with_GER`・`JMF_UK_at_war_with_GER`）が、ドイツが先に宣戦したため立たなかった（C が対応中）。.14 は上と同じ条件でも止まっていた

### 修正
- 新設 `common/scripted_triggers/jmf_japan_external_triggers.txt`：`JMF_JAP_in_anglo_japanese_alliance`（`JMF_AJ_alliance_in_force` ＋不成立・離脱のフラグが無い＋ `JAP = { is_in_faction_with = ENG }`）。陣営のテンプレートに頼らない。2b のイベント・国家方針・ディシジョン・on_actions の `JMF_AJ_alliance_active` をすべてこれに置き換えた
- `on_daily_JAP`：共同承認（.14）の予約を `JMF_UK_at_war_with_GER` **または** `ENG = { has_war_with = GER }` で行う。日本が既に交戦中でも予約する。フランスの参戦（.7）も `FRA = { has_war_with = GER }` で予約する
- .14：日本が既に対独交戦中でも発火し、`JMF_AJ_joint_war_agreed` を立てる（見送りの選択肢は未交戦のときだけ）。.15：未交戦なら C の `JMF_JAP_enter_war_with_germany` とニュース 102、既に交戦中なら宣戦もニュースも出さず `JMF_JAP_at_war_with_GER` を立てるだけ。どちらも東洋任務のフラグ・評価修正・navy.3 の予約は行う。.15 の題名・本文を両方の場合に合う文に改めた

### C への連絡
- `JMF_AJ_alliance_active` は陣営のテンプレートが保存時に失われるため偽になる。C 自身の `jmf_europe.3`（豪州・NZの加入）などもこの条件を使っているので見直してほしい。また試験のセーブでは日英同盟の陣営にベルギー・オランダ・ノルウェー・ユーゴスラヴィア・ギリシャ・ルクセンブルク・エチオピア・カナダ・南アフリカなども入っていた（加盟規則が働いていない可能性）

## C 修正（観戦試験1回目）

担当 C、2026-12-07。詳細は `europe-usa-changes.md` §5、決定は `decisions.md`（欧米、「観戦試験1回目」）。ゲームは起動していない（静的検査のみ）。

- **英国の参戦**：ベルギー侵攻の直前に仏以外のベルギー保障を外し、英国は翌日に自ら宣戦する。誰が宣戦しても `on_war_relation_added`（と `on_weekly_ENG`）で英独の交戦を検知し、新しい効果 `JMF_UK_war_entry_followup` が一度だけ `JMF_UK_at_war_with_GER` を立て、自治領のイベント（`.15`〜`.18`）とニュースを予約する。2b の日本の段取りはこのフラグでそのまま動くはず
- **フランス**：仏独の交戦を検知して `JMF_FRA_war_entry_followup` が `JMF_FRA_at_war_with_GER` と `JMF_FRA_war_alone` を付ける（2b の `jmf_japan_foreign.7` が動く）
- **日本の早期参戦**：1.20 には `can_be_called_to_war` という規則はない（vanilla・documentation に用例なし）。代わりに隠し国民精神 `JMF_JAP_alliance_prior_agreement`（`can_decline_call_to_war = yes`、`ai_join_ally_desire_factor = -10000`）を `JMF_form_anglo_japanese_alliance` で付け、`JMF_JAP_enter_war_with_germany` で外す。2b は参戦に必ず `JMF_JAP_enter_war_with_germany` を使うこと
- **陣営**：セーブでは枢軸・コミンテルンを含む全陣営が `original_generic_faction_template` で保存されている。テンプレート（ゴール・規則）は所持DLCの 1.20 では使われないとみられ、作り方を変えても残らない。名前だけは残る。そこで `on_daily_ENG` で `JMF_AJ_treaty_party` を持たない加盟国を外す（当事国：英・日・英国の植民地（発効時に加盟していた従属国）・豪・NZ）。`JMF_AJ_alliance_active` は「英国が陣営指導国で日本と同じ陣営」の判定に変えた（2b の `JMF_JAP_in_anglo_japanese_alliance` と同等。どちらを使ってもよい）
- **豪州・NZの加入（`.3`）**：上の判定変更で発火する。既に外交で加盟していてもフラグを付ける
- **伊・洪・羅の参戦、蘭・ユーゴの参戦**：`on_daily_GER` で枢軸陣営から独立国を外す（伊は1941-01-01、ほかは1941-04-06まで）。隠し国民精神 `JMF_axis_non_belligerence`（伊・洪・羅・勃）と `JMF_GER_no_calls_to_allies`（独）。中立国は英仏の陣営に入らず呼びかけに応じない。ドイツの AI は1941-04-06までユーゴ・ギリシャ・低地諸国・北欧に宣戦しない
- **冬戦争**：1940-01-29 にバニラ `finland.7`（降伏進行度25%で講和）で終わっていたため、`.9`・`.23`〜`.25` が発火しなかった。`events/Finland.txt` を上書きして 1940-12-19 まで止め、ソ連の AI に再編期（1939-12-20〜1940-06-01）を置き、補正を強め、安全弁 `jmf_europe.41` を追加
- **フランスの年明けの崩壊**：仏・白の補正を1941-06-01、独の冬季防御を1941-04-01まで延長。安全弁 `jmf_europe.40`
- 未確認：`on_daily_TAG` での陣営の除外が AI の再勧誘と競合しないか、除外された国が既に参戦していた場合の扱い、`can_decline_call_to_war` が非従属国（日本）の防衛戦争の呼びかけにも効くか

## C 修正（観戦試験2回目）

- 作者決定（1941年以後もフランスを強めに保つ）により、仏・白の防衛補正・ドイツAIの対仏本土の攻撃抑制・降伏進行度30%の安全弁を 1942-12-31 まで延長。期限はトリガー `JMF_france_protection_active` の1か所で変えられる。ほかの期限（伊・低地諸国・北欧・ユーゴ）はそのまま
- `jmf_europe.9`（ペツァモ）は冬戦争中なら必ず発火し、グローバルフラグ `JMF_petsamo_occupied` を立てる
