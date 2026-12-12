# 欧州・米国の分岐：変更ファイルの一覧（担当 C: europe-usa）

1936〜1940年の世界を wiki の欧米の流れに合わせるために作った・上書きしたファイルの一覧。決めた事項は `decisions.md`（欧米）、第2波への引き継ぎは `handoff.md`（C 欧米 完了報告）。

方針
- バニラの国家方針ツリー・イベント・AI計画は、必要な箇所だけを変えて丸ごと上書きする。変えた行には `# JMF:` を付けた（`grep -n "# JMF" <ファイル>` で差分が出る）
- バニラのAI戦略（`common/ai_strategy/*.txt`）は上書きせず、値の大きな負の戦略を新しいファイルで重ねて打ち消す（AI戦略は加算される）
- 日付の決まった出来事は on_startup から `days` を指定してイベントを予約する（HoI4 の暦は閏日なし）。予定外の経路（プレイヤーの選択など）にも反応するよう、宣戦の on_action でもイベントを出す
- AI だけを縛り、プレイヤーには仮定ルートの選択肢（AI は選ばない）を残す

## 1. 上書きしたバニラのファイル

| ファイル | 変更 | 理由（wiki） |
|---|---|---|
| `events/GOT_Generic_Events.txt` | `GOT_guarantee_events.1`（英国のポーランド保障）の英国の条件に `NOT = { has_global_flag = JMF_no_uk_guarantee_to_poland }` を追加 | 英国はポーランドを保障しない（events/europe-1937-1939.md） |
| `events/USA.txt` | `usa.7`（1940年選挙、ローズヴェルト対ウィルキー）をローズヴェルト対デューイに差し替え。文言キーを `jmf_usa_election_1940.*` に、ローズヴェルト勝利時は議席を上院63・下院214に固定、ニュース `jmf_news.15` を出す。デューイ勝利（仮定ルート）は1944年のデューイの選択肢を流用 | events/us-election-1940.md |
| `common/national_focus/germany.txt` | (1) `GER_befriend_japan` の available に `JMF_GER_JAP_estranged` の否定を追加 (2) `GER_anti_comintern_pact` の招請先から日本を外す (3) `GER_around_maginot`（低地諸国3国への戦争目標）を AI は1941年まで取らない (4) `GER_operation_weserubung` を AI は1941年まで取らない | 独日は接近しない（events/nazi-germany-1933.md）。西方攻勢は1940-09-10 のベルギー侵攻のみ、北欧侵攻なし（events/franco-german-war-1939.md） |
| `common/national_focus/usa.txt` | `USA_lend_lease_act` と `USA_destroyers_for_bases` の available に `JMF_USA_no_aid_to_bloc` の否定を追加。日英同盟の発効後、AI は `USA_intervention_in_europe`（×0.1）・`USA_focus_on_europe`（×0.2）を避け、`USA_intervention_in_asia`・`USA_focus_on_asia`（×5）を選ぶ | 米国は日英仏を援助しない。主敵は日英同盟で、欧州の戦争には関わらない（diplomacy/us-politics-1937-1940.md） |
| `common/national_focus/france.txt` | `FRA_go_with_britain` の効果をバニラの `britain.13`（英国の陣営への加盟と報道、英国との同盟を望む AI 戦略 +200）から、英仏の参謀協議（フラグ `JMF_FRA_anglo_french_staff_talks` と相互の評価 +20）に置き換え。説明文は `localisation/japanese/replace/jmf_europe_usa_replace_l_japanese.yml` | 英国は中立で大陸派遣の準備のみ、英仏の共同計画は停滞（events/franco-german-war-1939.md） |
| `events/Finland.txt` | `finland.7`（降伏進行度25%でフィンランドが講和を申し出るバニラの「モスクワ講和」）のトリガーに、冬戦争中（`JMF_winter_war_started` かつ 1940-12-19 より前）は発火しない条件を追加 | 冬戦争は1940年3月に講和しない（events/winter-war.md）。観戦試験1回目では1940-01-29 にこれで講和した |
| `common/ai_strategy_plans/SOV_historical_strategy_plan.txt` | `focus_factors` で `SOV_claim_on_bessarabia`・`SOV_prepare_a_war_with_japan`・`SOV_end_the_khalkhin_gol_conflict`・`SOV_recover_the_kuril_islands` を0にし、注力リストから外した | ベッサラビアは未確定（MOD では1940年に起こさない）。日ソ間に国境紛争はない（B の依頼） |

上書きしなかったが関係するバニラのもの（触らずに AI 戦略・on_action で対処）
- `uk.txt`（英国の国家方針）：ポーランド保障の国家方針はない。フランスを英国の陣営に誘う経路（`britain.13` など）は `on_weekly_ENG` で外す
- `france.txt`・`italy.txt`・`soviet.txt`・`finland.txt`：戦争目標を作るだけの国家方針は、AI戦略の `declare_war` 負値で宣戦を止める
- `events/Britain.txt` の `britain.9`（チェンバレン辞任→チャーチル）と `britain.10`（チェンバレン死去）はそのまま。英国の参戦後にベルギーの降伏進行度が上がると発火しうる（wiki は首相の交代を固定しない）
- `events/Germany.txt` の `germany.5`（防共協定への招請）は日本に届かないよう国家方針側で止めた

## 2. 新しいファイル

| ファイル | 内容 |
|---|---|
| `common/on_actions/jmf_on_actions_europe_usa.txt` | on_startup（世界の前提フラグ、仏のポーランド保障、自治領・米国の国民精神、関係修正、日付イベントの予約）、on_declare_war（独→波で仏の参戦、独→白・蘭で英国の参戦、独→白で仏のベルギー前進）、on_weekly_ENG（ポーランド保障と仏との陣営の取りこぼし防止） |
| `common/scripted_effects/jmf_europe_usa_effects.txt` | 日英同盟（署名・発効・加入）、英国・自治領・日本・フランスの参戦、ベルギー侵攻の効果 |
| `common/scripted_triggers/jmf_europe_usa_triggers.txt` | `JMF_AJ_alliance_can_form`、`JMF_AJ_alliance_active`、`JMF_is_british_dominion`、`JMF_before_western_offensive` |
| `common/factions/templates/jmf_factions.txt` | 陣営テンプレート `faction_template_jmf_anglo_japanese_alliance`（バニラ `faction_template_JAP_the_old_alliance` を下敷き） |
| `common/factions/rules/jmf_faction_rules.txt`、`rules/groups/jmf_rule_groups.txt` | 加盟規則 `joining_rule_jmf_treaty_parties_only`（`JMF_AJ_treaty_party` を持つ国のみ）とそのグループ |
| `common/ideas/jmf_europe_usa.txt` | 国民精神9件（仏・白の防衛、独の攻勢の負担・渡河失敗・冬季防御、芬・ソの冬戦争、自治領の参戦自主決定、米国の州権） |
| `common/opinion_modifiers/jmf_europe_usa_opinion_modifiers.txt` | 関係修正7件 |
| `common/ai_strategy/jmf_europe_usa.txt` | AI戦略（英・自治領・日・仏・独・伊・ソ・芬・米） |
| `events/jmf_europe.txt` | 名前空間 `jmf_europe`（1〜29。4は欠番） |
| `events/jmf_usa.txt` | 名前空間 `jmf_usa`（1〜6） |
| `events/jmf_news.txt` | 名前空間 `jmf_news`（1〜19。第2波は100以降を使う） |
| `localisation/japanese/jmf_europe_usa_l_japanese.yml` | 上記すべての文言 |

## 3. 年表とスクリプトの対応

| 日付 | 出来事 | 実装 |
|---|---|---|
| 1936-01-01 | 仏波同盟、自治領の参戦自主決定、米国の州権・日英との対立、独日の競争 | on_startup |
| 1936-03-25 | 第二次ロンドン会議の決裂（日付は MOD） | `jmf_europe.28`（隠し）→ `jmf_news.1`、`MTG_second_london_conference` を消す |
| 1936-03 | ラインラント再武装に米国が不容認 | `jmf_usa.1`（`rhineland_remilitarized` で発火） |
| 1936-05ごろ | エチオピア併合の不承認（英・日） | `jmf_europe.26`（エチオピアの降伏で発火）→ `jmf_news.3` |
| 1936-11-01 | ローマ＝ベルリン枢軸 | `jmf_news.4`（陣営の扱いはバニラのまま） |
| 1937-01-01 | 海軍軍縮条約の失効 | `jmf_europe.29`（隠し。全条約国から `remove_naval_treaty_effect`）→ `jmf_news.2` |
| 1937-01-22 | 日英同盟条約の署名 | `jmf_europe.1` → `JMF_sign_anglo_japanese_alliance` |
| 1937-03-15 | 1937年海軍拡張法（日付は MOD） | `jmf_usa.2`（`USA_two_ocean_navy_act` を完了扱い）→ `jmf_news.7` |
| 1937-04-01 | 日英同盟の発効 | `jmf_europe.2` → `JMF_form_anglo_japanese_alliance` |
| 1937-09-15 / 10-20 | 豪州・NZの条約加入 | `jmf_europe.3` → `JMF_anglo_japanese_alliance_accede` |
| 1938-06-01 | 独の中華民国への顧問団の継続・強化 | `jmf_europe.27` |
| 1939-03-31 | 英国がベルギー・オランダを保障、対独警告（ポーランドは保障しない） | `jmf_europe.5` → `jmf_news.8` |
| 1939-09 | 独のポーランド侵攻（バニラ）→ 2日後に仏が単独で参戦 | on_declare_war → `jmf_europe.6` → `JMF_FRA_enter_war_for_poland` → `jmf_news.9`。予備：1939-09-20 `jmf_europe.7` |
| 1939-11-30 | 冬戦争 | `jmf_europe.8` → `jmf_news.10` |
| 1939-12-12 | 米国は対芬援助をしない | `jmf_usa.6`（AI戦略でも禁止） |
| 1940-05-15 / 06-12 | 独仏予備交渉と決裂 | `jmf_europe.10` → `.11` → `jmf_news.11` |
| 1940-06-25 | 独の西方攻勢の最終準備承認 | `jmf_europe.12` |
| 1940-06-28 / 07-18 | 共和党・民主党大会 | `jmf_usa.3`・`.4` |
| 1940-08-15 | ペツァモがソ連の占領下 | `jmf_europe.9`（州722の支配者をソ連に） |
| 1940-09-10 | 独のベルギー侵攻 | `jmf_europe.13` → `JMF_GER_invade_belgium` → `jmf_news.12` |
| 1940-09-11 | 英国の対独宣戦 | on_declare_war → `jmf_europe.14` → `JMF_UK_declare_war_on_germany` → `jmf_news.13` |
| 1940-09-12 | 仏のベルギー前進、豪州の参戦 | `jmf_europe.19`、`.15` |
| 1940-09-13 | NZの非交戦 | `jmf_europe.18` |
| 1940-09-18 / 09-20 | カナダ・南アフリカの参戦 | `jmf_europe.16`・`.17` → `jmf_news.14` |
| 1940-09-25 / 26 | 日本の参戦（第2波） | フラグ `JMF_AJ_joint_war_agreed` と効果 `JMF_JAP_enter_war_with_germany` を用意 |
| 1940-11-05 | 米大統領選挙 | バニラの選挙（`usa.7` 上書き）→ `jmf_news.15` |
| 1940-11-06 | 中華民国への借款の打診 | `jmf_usa.5` → `jmf_news.19` |
| 1940-11-20 | 冬戦争の暫定停戦 | `jmf_europe.23` → `jmf_news.16` |
| 1940-11-23 / 11-30 | ミューズ渡河の失敗 | `jmf_europe.20`・`.21` |
| 1940-12-01 | 独の攻勢停止 | `jmf_europe.22` → `jmf_news.18` |
| 1940-12-04 | 停戦を12-18まで延長 | `jmf_europe.24` → `jmf_news.17` |
| 1940-12-19 | 冬戦争の講和（MOD） | `jmf_europe.25` |

## 4. 戦況を wiki に寄せる仕組み（AI と補正）

- フランスが1940-12-04 までに降伏しない：仏の国民精神 `JMF_FRA_war_alone`（降伏限界+30%、中核州防御+20%など）、独のAIは1940-09-10 まで対仏戦線で攻撃しない（`front_control` で `execute_order = no`）、攻勢発動後もフランス本土（マジノ線）は攻めずベルギーにだけ集中、11月の渡河失敗で独に攻撃−10%、12-01 からは全戦線で攻撃しない
- ベルギーが持ちこたえる：`JMF_BEL_defence_of_the_realm`（降伏限界+35%など）、仏AIはベルギーの戦線を守る（`force_defend_ally_borders`）、独に `JMF_GER_western_offensive_strain`（攻撃−10%）
- オランダ・ルクセンブルク・デンマーク・ノルウェー・スウェーデン・スイスに独AIは宣戦しない（1941-03まで）。Weserübung・Around the Maginot は AI が1941年まで取らない
- イタリアは1941年まで参戦しない（AI：ドイツの呼びかけを拒み、仏英希ユーゴなどに宣戦しない。ドイツもイタリアを呼ばない）
- 冬戦争：芬に `JMF_FIN_winter_war_resistance`（降伏限界+40%など）、ソに `JMF_SOV_winter_war_friction`（攻撃−15%）。停戦中は双方のAIが攻撃しない
- 自治領・日本：英国のAIは自治領と日本を戦争に呼ばず、自治領・日本のAIは英国の呼びかけを拒む。参戦はイベント（日本は第2波）。自治領には呼びかけを断れる規則（`can_decline_call_to_war`）を付けた
- 米国：日英仏・自治領・ベルギー・フィンランドへの武器貸与と義勇軍、日英との陣営、日英独への宣戦をAIはしない（1941年まで）。中華民国を支援

## 5. 観戦試験1回目（1936→1941-04）を受けた修正

| 失敗 | 原因 | 修正 |
|---|---|---|
| 英国の参戦の後続（自治領・日本の段取り）が動かない | 英国のベルギー保障のため、ドイツのベルギー宣戦で英国も自動的に交戦国になり、`jmf_europe.14`（「交戦していない」がトリガー）が発火しなかった | (1) ベルギー侵攻の直前に仏以外のベルギー保障を外す（英国は翌日に自ら宣戦）。(2) `on_war_relation_added` と `on_weekly_ENG` で英独の交戦を検知し、`JMF_UK_war_entry_followup`（フラグ `JMF_UK_at_war_with_GER`・自治領のイベント・ニュース）を一度だけ行う。(3) `.14` のトリガーをフラグで判定 |
| `JMF_FRA_at_war_with_GER` が立たない | ドイツがポーランドの保障国フランスに先に宣戦し、`.6` が発火しなかった | `on_war_relation_added` で仏独の交戦を検知し `JMF_FRA_war_entry_followup`（フラグ・`JMF_FRA_war_alone`・ニュース） |
| 日本が 1940-09-13 に参戦 | 陣営の指導国（英国）が攻撃された防衛戦争の呼びかけを日本が受けた | 上記(1)で英国が攻撃側になる。加えて日本に隠し国民精神 `JMF_JAP_alliance_prior_agreement`（呼びかけを断れる規則 `can_decline_call_to_war`、参戦意欲−10000）を同盟発効で付け、`JMF_JAP_enter_war_with_germany` で外す。1.20 に `can_be_called_to_war` という規則はない |
| 陣営テンプレート・加盟規則が効かない（BEL・HOL・YUG・GRE・LUX・NOR・ETH・CAN・SAF が加盟） | セーブでは全陣営（バニラの枢軸・コミンテルンも）が `original_generic_faction_template`・`original_joining_rule` で保存される。所持DLCの 1.20 では陣営テンプレートの規則が使われない（作り方の問題ではない） | `on_daily_ENG` で `JMF_AJ_treaty_party` を持たない加盟国を外す。英国のAIは非当事国を誘わず、中立国のAIは英仏の陣営に入らず呼びかけに応じない（1941-04-06 まで）。`JMF_AJ_alliance_active` をテンプレートでなく「英国が指導国で日本が加盟」で判定 |
| 豪州・NZの条約加入（`.3`）が発火しない | `JMF_AJ_alliance_active` が偽だった。また豪州・NZは外交で先に加盟していた | 上記の判定変更。加入の効果は既に加盟していてもフラグを付ける |
| オランダ（10-18）・ユーゴ（11-17）の参戦 | 英国の陣営に入り、英国の戦争に呼ばれた／ドイツが敵陣営の国に宣戦した | 陣営からの除外。ドイツのAIは1941-04-06 までユーゴ・ギリシャ・低地諸国・北欧に宣戦しない |
| イタリア（06-09）・ルーマニア（06-08）・ハンガリー（07-04）の対仏参戦 | 枢軸陣営の加盟国としてドイツの戦争に加わった（バニラの `ITA_dont_join_ww2_too_early` が 1940-06-09 で切れた日に参戦。C の AI 戦略だけでは止まらなかった） | `on_daily_GER` で枢軸陣営から独立国を外す（イタリアは1941-01-01、ほかは1941-04-06まで。従属国は残す）。隠し国民精神 `JMF_axis_non_belligerence`（参戦・呼びかけ意欲−10000、呼びかけを断れる）を伊・洪・羅・勃に、`JMF_GER_no_calls_to_allies` を独に。陣営に誘わない AI 戦略 |
| 冬戦争が 1940-01-29 に講和 | バニラ `finland.7`（降伏進行度25%で講和申し出） | `events/Finland.txt` を上書き。ソ連のAIは 1939-12-20〜1940-06-01 は大攻勢をしない（再編期）。ソ連の攻撃補正 −15%→−25%、芬の降伏限界 +40%→+50%。安全弁 `jmf_europe.41` |
| フランスは 1941-03-24 に降伏 | wiki の期間外だが、年明けの崩壊を避ける | 仏・白の国民精神を 1941-06-01 まで、独の冬季防御のAIを 1941-04-01 まで延長。安全弁 `jmf_europe.40`（1941-04-01 までに仏の降伏進行度30%超で独に45日の作戦休止） |

## 6. 観戦試験2回目を受けた修正

- フランスが 1941-06-09 に降伏（防衛補正の期限 1941-06-01 の直後）。作者決定により、仏・白の国民精神（`JMF_FRA_war_alone`・`JMF_BEL_defence_of_the_realm`）、ドイツAIの対仏本土の攻撃抑制（新しいAI戦略 `JMF_GER_restraint_toward_france`）、安全弁 `jmf_europe.40` の期限をスクリプトのトリガー `JMF_france_protection_active`（`common/scripted_triggers/jmf_europe_usa_triggers.txt`、現在 `date < 1942.12.31`）にまとめた。日付を変えるときはここだけを直す
- `jmf_europe.9`（ペツァモ）は冬戦争中なら必ず発火し、フラグ `JMF_petsamo_occupied` を立てる。州722の支配者の変更は、まだフィンランドが保持しているときだけ行う
