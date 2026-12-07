# ファイルの所有（第1波）

各担当は下表の自分のファイルだけを作成・編集する。表にないファイルが必要になったら、自分の領域の接頭辞で新しく作る（例：`common/scripted_effects/jmf_china_effects.txt`）。他担当の所有ファイルやバニラ共有ファイルへの変更が必要なら `docs/handoff.md` に書く。

## A. 日本の初期設定（担当：japan-setup）

- `history/countries/JAP - Japan.txt`（バニラ上書き）
- `history/units/JAP_*`（バニラ上書き、および `jmf_JAP_*`）
- `common/characters/JAP.txt`（バニラ上書き）
- `common/ideas/jmf_japan.txt`（新規。バニラ `common/ideas/japan.txt` は上書きしない）
- 日本本土・琉球・台湾・千島・小笠原・南洋の `history/states/*.txt`
- `common/units/names_ships/JAP_ship_names.txt`（バニラ上書き）など日本の名前リスト
- `localisation/japanese/jmf_japan_setup_l_japanese.yml`
- `docs/names.md` の「日本」節

## B. 東アジアの再編（担当：east-asia）

- 朝鮮・満洲・内蒙古・中国全土・香港・マカオ・樺太の `history/states/*.txt`
- `history/countries/` の KOR, CHI, ROC（新規）, 中国の地方勢力, MAN, MEN, PRC など
- `history/units/` の上記各国分
- `common/country_tags/jmf_countries.txt`（新タグ）、`common/countries/` の新タグ定義、`gfx/flags/` の新タグ
- `common/characters/` の KOR, CHI, ROC, 中国の地方勢力分
- `common/scripted_triggers/CHI_scripted_triggers.txt`（`is_literally_china` の追加のためバニラ上書き）
- 日中戦争・満洲国・国共合作などバニラの東アジア要素の無効化に要るファイル（日本の国家方針ツリー `common/national_focus/japan.txt` は除く）
- `localisation/japanese/jmf_east_asia_l_japanese.yml` と `localisation/japanese/replace/jmf_east_asia_replace_l_japanese.yml`
- `docs/names.md` の「朝鮮」「中国」節

## C. 欧州と米国（担当：europe-usa）

- ENG, FRA, GER, ITA, SOV, POL, BEL, HOL, FIN, USA など欧米諸国の history / characters / 国家方針ツリー / イベント / ディシジョン / AI戦略のうち、分岐の実現に必要なもの
- `localisation/japanese/jmf_europe_usa_l_japanese.yml`
- `docs/names.md` の「欧米」節

## 共有ファイル

- `common/on_actions/jmf_on_actions.txt`：各担当が自分の節（`# === A ===` など）だけを書く。HoI4 は on_actions を複数ファイルから合算するので、担当ごとに `jmf_on_actions_<担当>.txt` に分けてもよい（推奨）
- `common/bookmarks/the_gathering_storm.txt`：B が作成し、A と C は handoff で依頼
- `common/factions/`：日英同盟の陣営は C（英国側）が作成し、日本の加盟の段取りは第2波
- `docs/decisions.md`：全員が追記（自分の節に）

## 第2波（後で割り当て）

- `common/national_focus/japan.txt`（バニラ上書き）、`common/bop/`、`events/jmf_japan*.txt`、`common/decisions/jmf_japan*.txt`
