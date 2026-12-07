# 日本語フォントの追加字形

バニラ 1.20 の日本語ビットマップフォント（`gfx/fonts/japanese/*.fnt`、全フォント共通で3,325字）に無い字を、MOD 側の補助ページで足す。対象は `l_japanese` だけ。サードパーティ MOD には依存しない。

## 方式

1. **補助ページ**：バニラの日本語フォント1本ごとに、追加の字だけを載せた BMFont（テキスト形式の `.fnt` と DXT5 の `.dds` を1枚ずつ）を作る。置き場所は `mod/gfx/fonts/jmf/<バニラ名>_jmf.{fnt,dds}`。マップ用の `tahoma_60` はバニラが `hoi_mapfont4_0` と `_1` の2本に分けているので、補助は `hoi_mapfont4_jmf` の1本にまとめる。全27本、計約8 MB。
2. **フォント定義**：`mod/interface/core.gfx` と `mod/interface/load_screen_font.gfx` は、バニラの同名ファイルを丸ごと写し、`l_japanese` 用の `bitmapfont_override`（core 37件、load_screen 2件）の `fontfiles` に補助ページを1行足しただけのもの。ほかの部分はバニラと同一。

### この方式を選んだ理由

- **`fontfiles` に複数のファイルを並べると、字形が合わさる**。バニラもこの仕組みを使っている。`AnimatedMapText` と `hoi_30` の `l_russian` 用は、ラテン文字の `hoi_18` とキリル文字だけの `hoi_18_cryllic`（214字）を並べる。日本語の `tahoma_60` は `hoi_mapfont4_0`（1,866字）と `_1`（1,460字）で、字は重ならない。中国語はフォントごとに `_1of4`〜`_4of4` の4本を並べる。
- **複数ページの `.fnt`（`page id=1`）は使わない**。バニラには `pages=2` の `japanese/hoi_mapfont4.fnt` があるのに、どの gfx からも参照されていない。代わりに1ページずつに分けた `_0`/`_1` を使っている。複数ページが効く保証はない。
- **新しい `.gfx` を足して、同じ名前の override を重ねる方式は採らない**。重なった定義のどちらが勝つのかがわからない（バニラにも先例がない）。同じパスのファイルで上書きすれば、確実にMOD側の定義が読まれる。代わりに次の2点に注意する。
  - 他の MOD が `interface/core.gfx` を上書きすると競合する。
  - ゲームのパッチで `core.gfx` が変わったら、生成し直す。
- **バニラの `.fnt`/`.dds` は再配布しない**。改変版も置かない。補助ページは全部自前で描いた字形。

## 収録した字（274字）

`hoi4mod/tools/fonts/extra_chars.txt` に列挙する。内訳は次のとおり。

- **MOD ファイルに出る字**：［］→★閏／屏湊戍Ō＋（大半はコメント内）
- **wiki（`wiki/**/*.md`）に出る字のうち、バニラに無いもの全部**：珂・湊・澎・淮・滇・黔・渤・釧・樽・嶽・粤・堺・榊・琵琶・騨・諏・舘・醤 など。記号では −＞○◎÷①〜⑧▲▼↓↔±²³ΣΠ、罫線、〈〉〃、全角スペース（U+3000）
- **かなの欠け**：ゅ ぃ ぅ ぇ ぉ ぴ ぢ ゎ ゐ ゑ ゔ ゕ ゖ ヅ ヮ ヰ ヱ ヷ〜ヺ ヽ ヾ。バニラにはゅ（U+3085）すら無い
- **中国の地名・人名で使う旧字体**：臺 灣 滿 廣 學 鄂 豫 晉 滬 粵 閻、舊 體 關 齋 邊 濱 櫻 鐵 藏 實 黨 號 證 與 寶 圖 團 處 壽 廳 驛 營 權 歸 豐 鹽 黑 莊 皖 閩 蜀 隴 靑 渝 蓉 穗 など。異体字の﨑 髙 邉 鷗 も入れた
- **大字**：壹 貳 參 肆 柒 捌 佰 仟 圓 錢

入れなかった字は ≒（U+2252）。Noto Sans CJK JP に字形が無い。必要なら ≈ を使うか、言い換える。

字を足すときは、`extra_chars.txt` に追記してから生成し直す。`scan` を使うと、wiki と MOD でまだ足りない字が `MISSING` として出る。

## 字形の出所とライセンス

- **出所**：[Noto Sans CJK JP](https://github.com/notofonts/noto-cjk)（Regular、Medium、Bold。日本の字形）を Pillow で描いた。
  - ライセンスは SIL Open Font License 1.1。全文は `mod/gfx/fonts/jmf/OFL-NotoSansCJK.txt` に同梱する。
  - OFL では、描いたビットマップはフォントソフトウェアの「出力」にあたるので、配布に制限は無い。それでも念のため、ライセンスを添える。
- **フォント本体は MOD にもリポジトリにも入れない**。
- macOS のヒラギノなどのシステムフォントは使っていない。

## 見た目の合わせ方（自動）

バニラのフォントは Meiryo 系のゴシックで、フォントごとに影・縁取り・縦グラデーションが付いている。生成スクリプトは、バニラにある基準字（国日東田口）とフォントごとに比べ、次のものを自動で決める。

- **文字の大きさ**：字面の高さを合わせる
- **太さ**：Regular、Medium、Bold のうち、字面の面積が近いもの
- **基準線と左右の位置**
- **効果の種類**（バニラの字形から判定する）
  - `plain`：白い字
  - `inverted`：黒い字（`typewriter*_inverted`）
  - `effect`：暗い縁取りや影。半径・ぼかし・ずれ・濃さを総当たりで近づけ、上下の明るさのグラデーションも測る
  - `map`：マップ用。白地に黒い字で、アルファは半透明の縁

各補助ページの `.fnt` では、`size`、`lineHeight`、`base`、チャンネル指定はバニラの値をそのまま写す。`char id=32` もバニラの値で入れる（中国語の分割ページと同じ作り方）。全角の字の送り幅はバニラの「国」の `xadvance` に合わせる。

## 生成し直す手順

```sh
S=<作業用ディレクトリ>
python3 -m venv $S/venv && $S/venv/bin/pip install pillow
mkdir -p $S/noto && cd $S/noto
for w in Regular Medium Bold; do
  curl -sSfLO https://github.com/notofonts/noto-cjk/raw/main/Sans/OTF/Japanese/NotoSansCJKjp-$w.otf
done
curl -sSfL -o LICENSE https://github.com/notofonts/noto-cjk/raw/main/Sans/LICENSE
cd -
$S/venv/bin/python -I hoi4mod/tools/fonts/gen_fonts.py scan     # 足りない字の一覧
$S/venv/bin/python -I hoi4mod/tools/fonts/gen_fonts.py build --noto $S/noto --preview $S
```

- `build` は次のものを全部作り直す。
  - `mod/gfx/fonts/jmf/*_jmf.*`
  - `OFL-NotoSansCJK.txt`
  - `mod/interface/core.gfx`
  - `mod/interface/load_screen_font.gfx`
- `--preview` を付けると、`jmf_font_preview.png` が出る。バニラの字と補助の字を同じ行に並べたもの。
- 環境変数 `HOI4_GAME` で、バニラのパスを変えられる。
- `--format rgba` を付けると、圧縮しない DDS になる（約4倍の大きさ）。DXT5 で描画が崩れたときに使う。

## ファイルの所有

`mod/interface/core.gfx`・`mod/interface/load_screen_font.gfx`・`mod/gfx/fonts/jmf/` はフォント担当が持つ。どれも生成物なので、手で編集しない。`core.gfx` のほかの部分（色・テキストアイコンなど）を変えたいときは、生成スクリプトに差分を足す。

## ゲーム内で確かめること（未検証）

ゲーム言語を日本語にして、次を確かめる。

1. **起動時のログ**：`error.log` に `bitmapfont`/`fnt`/`jmf` の行が出ていないこと。テクスチャの読み込みに失敗していないこと。
2. **字が合わさるか**：補助にしか無い字が、文字化けや□にならずに出ること。例：那珂川、大湊、臺灣、粵、「しゅ」の「ゅ」、［＋］。
   - これは本方式の前提。出ない場合は、`fontfiles` の2本目以降が読まれていない。その場合は、複数ページの `.fnt` に切り替えて試す。
3. **見た目**：大きさ・基準線・送り幅がバニラの字と揃っていること。次の場所で確かめる。
   - 本文：イベント本文、ツールチップ（`ToolTip_Font`＝garamond_16）
   - 見出し：`hoi_24header`、`hoi_36header`
   - 国家方針の名前
   - 縁取りのあるもの：`hoi_20bs`、`hoi_arrow_font`
   - タイプライター（白と反転）
   - マップの地名：`tahoma_60`。陰影と色が `map` 方式で合っているか
4. **英語のまま遊ぶ場合**：`l_english` で遊ぶと何も変わらない（バニラの英語フォント）。これは正しい動作。
