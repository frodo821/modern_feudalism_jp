# 作業規約

## 置き場所

- MOD本体：`hoi4mod/mod/`（ゲームは `~/Documents/Paradox Interactive/Hearts of Iron IV/mod/jmf.mod` の `path=` でここを読む）
- 設計資料：`hoi4mod/docs/`（MOD本体には含めない）
- バニラ：`/Volumes/Transcend/SteamLibrary/steamapps/common/Hearts of Iron IV`（以下 `G`）。必ず実ファイルを見て書式を確かめる。スクリプト仕様は `G/documentation/*.md`

## 対象環境

- HoI4 1.20.0。作者の所持DLC：TfV, WtT, DoD, MtG, LaR, BBA, NSB, AAT, ToA（**NCNS・GtD・GoE は無し**）
- 所持DLC前提で作る（陸軍は NSB、海軍は MtG、空軍は BBA の書式）。DLC分岐は最小限にし、バニラがDLCで分岐している箇所は「所持DLC側」を採る。ただし NCNS 用のバニラ分岐が残ると表示が崩れる箇所（州の保有者など）は無条件に上書きする

## 名前の接頭辞

- スクリプトのID（国民精神・国家方針・ディシジョン・フラグ・変数・scripted effect/trigger・イベント名前空間）は `JMF_`（大文字）または `jmf_`（名前空間・ファイル名）で始める。例：`JMF_modern_feudalism`、`JMF_JAP_anglo_japanese_alliance`、名前空間 `jmf_japan`
- バニラのIDを上書きする場合は、同じIDのまま中身を書き換える（バニラのファイルを同名で上書き）
- 新ファイル名：`jmf_<領域>.txt`（例：`common/ideas/jmf_japan.txt`）

## 国タグ

| タグ | 意味 | 備考 |
|---|---|---|
| JAP | 大日本帝国 | バニラを上書き |
| KOR | 大韓帝国 | バニラを上書き（独立国として開始） |
| CHI | 中国諸省聯合 | バニラを上書き |
| ROC | 中華民国（広州） | 新設 |
| FNG | 奉天 | 新設（B）。奉天省のみの地方軍事政権 |
| JLN | 吉林 | 新設（B） |
| HLJ | 黒竜江 | 新設（B） |
| GZH | 貴州 | 新設（B） |
| FUJ | 福建 | 新設（B） |
| XIC | 陝西 | バニラ（西安）を国名変更して流用（B） |
| SIC | 四川 | バニラ（NCNS 用）を流用（B） |
| MAN・MEN・PRC | 満洲国・蒙疆・中国共産党 | 開始時に存在しない（B） |

## イベント名前空間

| 名前空間 | 担当 |
|---|---|
| `jmf_japan` | 日本の内政 |
| `jmf_japan_foreign` | 日本の外交（日英同盟・大陸） |
| `jmf_japan_navy` | 海軍・建艦 |
| `jmf_china` | 中国（聯合・中華民国・軍閥） |
| `jmf_korea` | 朝鮮 |
| `jmf_europe` | 欧州（英・仏・独・ソ・フィンランドなど） |
| `jmf_usa` | 米国 |
| `jmf_news` | 世界向けのニュースイベント |

イベントIDは `<名前空間>.<番号>`。番号は担当内で連番。

## 文字コード（BOM）

- `.yml` はBOM付き UTF-8
- `.txt` はバニラの同じフォルダに合わせる。`common/country_tags`・`common/countries`・`common/country_leader`・`common/ideas`・`history/states` は **BOMなし**（BOM付きだと国タグが全滅し、起動時に落ちる。2026-12-07 に確認）。人名・艦名など非ASCIIの値を持つファイル（`common/characters`・`common/units/names*`・`history/countries`・`history/units`・`events`・`common/national_focus`）はBOM付き
- 迷ったら `python3 hoi4mod/tools/check_bom.py`（バニラの同じフォルダにBOM付きのファイルが無いのにBOMがあるものを検出、`--fix` で除去）。`common/ai_strategy` もBOMなし（2026-12-07 に確認）

## ローカライズ

- `l_japanese` で書く。ファイルは `mod/localisation/japanese/jmf_<領域>_l_japanese.yml`、UTF-8（BOM付き）、1行目は `l_japanese:`
- バニラの既存キーの文言を変えるとき（国名など）は `mod/localisation/japanese/replace/` に置く
- 文字は新字体で書く。HoI4の日本語フォントに無い字（臺・灣・滿・廣・學・滇・黔・鄂・豫・晉・滬・粵・閻・澎・淮・渤・釧・樽・嶽など、計147字）と、全角の `＋／［］`、全角スペースは使わない。必要なら言い換える（例：澎湖 → ほうこ と開く、粵 → 広東）
  - 追記（フォント担当、2026-12-07）：MOD がバニラの日本語フォントに補助ページを足したので（`docs/fonts.md`）、`hoi4mod/tools/fonts/extra_chars.txt` の274字は表示できる。上に挙げた字のほか、珂・湊、ゅ・ぃ・ぅ・ぇ・ぉ・ぴ・ゔ などのかなの欠け、`＋／［］−＞○◎①〜⑧→↓▲▼★`、全角スペースも表示できる。ただしゲーム内ではまだ確かめていない。確かめるまでは、新字体で書けるものは新字体で書く。固有名詞（那珂川・大湊など）は、もとの字で書いてよい。一覧に無い字は `gen_fonts.py scan` で調べる。≒ は使えない
- 文体：wiki に合わせた常体。ゲーム内の説明文は簡潔に。wiki の典拠ファイルを各ファイル冒頭のコメントに書く

## 典拠と［MOD独自］

- wiki（`wiki/`）が正典。wiki に無い事項を MOD で決めたら、`docs/decisions.md` に［MOD独自］として1行で記録する
- 架空の人名・艦名は `docs/names.md` に登録してから使う
- wiki の世界線から外れる仮定の分岐（大分岐）は、国家方針の説明文の末尾などではなく、`docs/decisions.md` に「仮定ルート」として記録する

## ファイルの所有（並行作業での衝突防止）

各担当は自分の所有するファイルだけを作成・編集する。他担当のファイルに手を入れたいときは、`docs/handoff.md` に依頼を書く。共有ファイル（`on_actions`、`scripted_triggers` のバニラ上書きなど）の割り当ては `docs/ownership.md` を見る。
