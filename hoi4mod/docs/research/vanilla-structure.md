# HoI4 1.20 vanilla structure: technical reference for the mod

Every item below was checked against the installed files on 2026-12-07. The install is **"Operation Postern v1.20.0.0.8873 (0c4f)"** (`launcher-settings.json` → `rawVersion: 1.20.0.0`) at
`G = /Volumes/Transcend/SteamLibrary/steamapps/common/Hearts of Iron IV`.
The user directory is `U = ~/Documents/Paradox Interactive/Hearts of Iron IV`.
Points that are inferred rather than read from a file are marked **(unverified)**.

Key findings up front:

- In 1.20, **Japan's 1936 setup is shaped by the "No Compromise, No Surrender" content (NCNS, file prefix `SEA_`)**. That content includes Imperial Influence (Army/Navy/Zaibatsu/Government factions), the Kwantung Army mission and Kodoha events. Much of it runs **without** a DLC check: the history file, the `on_startup` events and the decisions.
- NCNS also adds new Chinese tags: `GDC SND SIC NXM GSM XIC KHM KUM RNG HBC`. **When NCNS is active, state files hand states to them through `1936.1.1 = { IF = { limit = { has_dlc = "No Compromise, No Surrender" } transfer_state_to = … } }`.** The local install's `dlc/` folder does **not** contain NCNS; it has LaR, NSB, BBA, AAT and ToA, plus the integrated TfV, DoD, WtT and MtG. So the local test game takes the non-NCNS branch.
- In 1.20, factions are **template-based** (`common/factions/templates`, `create_faction_from_template`). `create_faction` is marked deprecated.
- 1.20 ships an **official Japanese localisation** (`localisation/japanese`, `l_japanese`) with its own CJK bitmap fonts. Those fonts are wired **only** for `l_japanese`. Japanese text in `l_english` does not render without a font override (§5).

---

## 1. Mod descriptor format and linking a mod stored elsewhere

### 1.1 Two files

| File | Location | Role |
|---|---|---|
| `descriptor.mod` | inside the mod folder | The mod's own metadata. **No `path=`**; Steam/launcher uploads use it. |
| `<name>.mod` (the outer file) | `U/mod/<name>.mod` | The launcher and game discover mods here. It holds the same keys **plus `path="…"`**, an absolute path to the mod folder. |

Real examples on this machine:

- `U/mod/ugc_1886171068.mod` holds `name`, `version`, `tags`, `supported_version="1.11.*"`, `remote_file_id`, and `path="/Users/csakai/Library/Application Support/Steam/…/1886171068"`.
  - **That path does not exist.** The actual content lives at `/Volumes/Transcend/SteamLibrary/steamapps/workshop/content/394360/1886171068`.
  - The launcher still works because `launcher-v2.sqlite` stores the real directory in `mods.dirPath`. So the sqlite DB, not the `.mod` text, is authoritative for the launcher.
- `…/workshop/content/394360/699709023/descriptor.mod` (The Great War) is the reference example of `replace_path`. It lists both `common/decisions` **and** `common/decisions/categories`, which shows that `replace_path` is **per-directory, not recursive**.

### 1.2 Template for this mod

The mod folder is `/Users/csakai/repos/writing/jphist_modern_feudalism/hoi4mod/<modroot>/`. Its `descriptor.mod`:

```
version="0.1.0"
tags={
	"Alternative History"
	"National Focuses"
	"Events"
}
name="<Mod display name>"
supported_version="1.20.*"
# picture="thumbnail.png"
# Only when we fully replace vanilla content of a directory (non-recursive, one line per dir):
# replace_path="common/national_focus"
# replace_path="history/states"     # ⚠ only if we ship ALL 1081 state files
# dependencies={ "Japanese Language mod" }   # key exists in the exe strings; see §5 before using
```

The outer file `U/mod/jphist.mod` has the same content plus:

```
path="/Users/csakai/repos/writing/jphist_modern_feudalism/hoi4mod/<modroot>"
```

Notes:

- An absolute `path` outside `U/mod` is fine. The existing `.mod` files already point to `/Volumes/Transcend/...` and `/Users/.../Library/...`.
- Quote the path because it contains spaces in other cases. Use forward slashes.
- `supported_version="1.20.*"` matches the installed `1.20.0.0`. Workshop mods on this machine use the forms `"1.19.*"`, `"1.15*"` and `"1.14.7"`.
- Keys found in the 1.20 exe strings: `dependencies`, `replace_path`, `supported_version`, `remote_file_id`, `picture`, `archive`, `user_dir`.
  - `user_dir="<name>"` isolates saves from vanilla saves **(unverified behaviour; key exists)**.
- **Overriding without `replace_path`:** a mod file with the same relative path and filename replaces the vanilla file. A new filename is loaded *in addition* to vanilla. For the touched areas this mod will usually override specific files, for example:
  - `history/countries/JAP - Japan.txt`
  - `history/states/524-Taiwan.txt`
  - `common/national_focus/japan.txt`
- `replace_path` is for directories that we fully own, such as `common/bookmarks` if we drop the 1939 bookmark.
- **Never** `replace_path` `history/states` or `history/countries` unless we ship every file. The game expects all 1081 states.

---

## 2. Vanilla files defining Japan (JAP) and neighbours

### 2.1 JAP

| Path (relative to G) | Purpose |
|---|---|
| `common/country_tags/00_countries.txt` line 48 | `JAP = "countries/Japan.txt"`. Line 49 is `KOR = "countries/Korea.txt"`. |
| `common/countries/Japan.txt` | `graphical_culture = asian_gfx`, `graphical_culture_2d = asian_2d`, `color = { 255 191 191 }` |
| `history/countries/JAP - Japan.txt` (2427 lines) | 1936 and 1939 setup; see the breakdown below. |
| `history/units/JAP_1936.txt` | Army OOB when NSB is **not** owned (`set_oob`). |
| `history/units/JAP_1936_nsb.txt` | Army OOB with NSB: templates, divisions, `instant_effect` production with `industrial_manufacturer = mio:…`. |
| `history/units/JAP_1936_naval.txt` | Navy OOB with MtG (`set_naval_oob`): `fleet`/`task_force`/`ship` and dockyard production. |
| `history/units/JAP_1936_naval_legacy.txt` | Navy OOB without MtG. |
| `history/units/JAP_1936_air_bba.txt` | Air OOB with BBA (`set_air_oob`). |
| `history/units/JAP_1936_air_legacy.txt` | Air OOB without BBA. |
| `history/units/JAP_1939.txt`, `JAP_1939_nsb.txt`, `JAP_1939_naval.txt`, `JAP_1939_naval_legacy.txt`, `JAP_1939_air_bba.txt`, `JAP_1939_air_legacy.txt` | The same set for the 1939 start (inside `1939.1.1 = {}`). |
| `history/units/JAP_Indian_National_Army_reinforcement.txt` | OOB spawned by script (INA). |
| `common/characters/JAP.txt` (6040 lines) | All Japanese characters: leaders, advisors, generals, admirals, scientists. |
| `common/national_focus/japan.txt` (32,922 lines, 448 focuses) | `focus_tree id = japan_wtt_focus`. A single tree; NCNS focuses are gated by `has_dlc`/`allow_branch`. It has an `inlay_window = jap_imperial_influence_inlay_window`. |
| `common/focus_inlay_windows/jap_imperial_influence_inlay_window.txt` and `interface/JAP_imperial_influence_scripted_gui.gui`, `interface/imperial_influence.gfx` | GUI for the Imperial Influence (army/navy/zaibatsu/government factions) shown on the focus tree. |
| `common/ideas/japan.txt` (7235 lines) | National spirits (`country`), `hidden_ideas`, and MIO-style manufacturer slots. Includes `JAP_militarism`, the `JAP_*_faction_tier_*` ideas, `state_shintoism` and `JAP_separate_air_services`. |
| `common/decisions/JAP.txt` (~16k lines) | Decisions, including `JAP_kwantung_army_decisions` (the Kwantung Army mission = road to the China war), `JAP_intervene_in_china`, `JAP_imperial_influence_decision_cat` and the southern expansion categories. |
| `common/decisions/categories/JAP_decision_categories.txt` | 19 categories (`JAP_intervene_in_china`, `JAP_kwantung_army_decisions`, `JAP_imperial_influence_decision_cat`, …). |
| `common/scripted_effects/JAP_scripted_effects.txt` | 86 effects. Imperial Influence: `JAP_small_/big_{army,naval,zaibatsu,government}_faction_{gain,loss}`, `JAP_*_faction_goes_up_from…`, `JAP_interservice_rivalry_towards_{army,navy}`, `JAP_faction_demand_*`. Also `JAP_intervene_in_china_*`, `JAP_trigger_{democratic,communist}_civil_war`, `JAP_set_up_asian_resistance_states`. |
| `common/scripted_triggers/JAP_scripted_triggers.txt` | 44 triggers, for example `JAP_naval_faction_is_not_subdued`, `JAP_has_idea_JAP_intervene_in_china`. |
| `common/scripted_localisation/SEA_JAP_scripted_loc.txt` | Dynamic loc for Imperial Influence. |
| `common/dynamic_modifiers/SEA_dynamic_modifiers.txt` | `JAP_imperial_influence_dm`, the army/navy/airforce/industry DMs whose values come from the many `set_variable` lines in history, and `KOR_resistance_against_colonial_rule_dm`. |
| `common/factions/templates/japanese_factions.txt` | Faction templates: `sakoku_ron`, `new_order_in_east_asia`, `JAP_sino_japanese_pact`, `geacps` (Co-Prosperity Sphere), `JAP_pan_asian_revolutuonary_front`, `JAP_alternative_communist_international`, **`faction_template_JAP_the_old_alliance`** (Anglo-Japanese, manifest `faction_manifest_defense_of_democracy`, `joining_rule_non_fascist`), and `JAP_west_pacific_treaty_organization`. |
| `common/ai_strategy/JAP.txt`; `common/ai_strategy_plans/JAP_{historical,alternate}_strategy_plan.txt` | AI behaviour. |
| `common/military_industrial_organization/organizations/JAP_organization.txt` | MIOs referenced as `design_team = mio:JAP_sasebo_naval_arsenal_organization`, etc. |
| `common/units/names_ships/JAP_ship_names.txt`, `common/units/names_divisions/JAP_names_divisions.txt`, `common/units/names/00_JAP_names.txt` | Name lists (`division_names_group = JAP_INF_01`, `name_group = JAP_BB_HISTORICAL`). |
| `common/unit_leader/JAP_traits.txt` | Japanese leader traits (for example `JAP_samurai_lineage`). |
| `events/SEA_Japan.txt` (906 JAP refs) | NCNS Japan events. Namespaces: `SEA_japan`, `SEA_japan_foreign_policy`, `SEA_japan_popup_events` (.10 Kodoha warning, .14 1936 election, .19 Shanghai ultimatum), `SEA_japan_tokko_arrest_events`, `SEA_japan_news_events`, `SEA_japan_hidden_events`, `SEA_japan_air_accidents_events`, `SEA_border_incidents_events`, `SEA_imperial_influence_events`. |
| `events/WTT_Japan.txt` | `wtt_japan`, `goe_japan`, `japan_border_conflict` (civil wars, border conflict). |
| `events/Japan.txt` | `japan` namespace (older China-war events). |
| `events/NewsEvents.txt` | `news` — "Marco Polo Bridge I/II" news events at lines 7 and 37. Also `events/WTT_NewsEvents.txt`. |
| `common/on_actions/14_sea_on_actions.txt` | `on_startup`: Kodoha warning (`SEA_japan_popup_events.10`, +2 days) and 1936 election (`.14`, +42 days) if `date < 1936.2.2`. Korean resistance DMs on states 527/1028/1029/1030/1031 unless game rule `asia_colonization_status = ASIA_DECOLONIZED`. Mongolian Tauran incident, `the_great_wall` province modifier (NCNS), and the China-state arrays. |
| `common/on_actions/00_on_actions.txt` | Random AI path flags (`JAP_AI_RANDOM_FASCIST/NEUTRALITY/DEMOCRATIC/COMMUNIST`, game rule `JAP_ai_behavior`), plus MAN equivalents. |
| `common/on_actions/03_wtt_on_actions.txt` | Civil-war handling; gives the focus tree back after JAP civil war. |
| `common/game_rules/00_game_rules.txt` | `asia_colonization_status` (line 3261), `JAP_ai_behavior`. |
| `common/bookmarks/the_gathering_storm.txt` | Two `JAP = {}` entries: base (`available = { NOT = { has_dlc = NCNS } }`) and NCNS (`required_dlc`). |
| `localisation/english/countries_l_english.yml` | `JAP_neutrality: "Japanese Empire"`, `JAP_democratic: "State of Japan"`, `_DEF`, `_ADJ`, etc. |
| `gfx/flags/JAP*.tga` (+ `medium/`, `small/`) | Flags per ideology and cosmetic tag (`JAP_emperor_dominant_neutrality`, `JAP_army_dominant_fascism`, …). |

#### Breakdown of `history/countries/JAP - Japan.txt` (1936 part, lines 1–868)

- Lines 1–12: `capital = 282`, `set_stability = 0.2`, `set_war_support = 0.6`, `set_research_slots = 3`, `set_fuel_ratio`, flags.
- Lines 13–296: **Imperial Influence setup**: `add_dynamic_modifier = { modifier = JAP_imperial_influence_dm }` and about 150 `set_variable`s for faction tiers and modifier values (`JAP_army_faction_influence_level = 20`, navy 15, zaibatsu 15, government 10).
- Line 298: `add_ideas` (laws `limited_exports limited_conscription partial_economic_mobilisation`, `JAP_militarism`, `JAP_army_faction_tier_2_equal_navy`, `JAP_naval_faction_tier_2_equal_army`, `JAP_zaibatsu_faction_tier_2`, `JAP_government_faction_tier_2`, hidden `JAP_separate_air_services` and `JAP_japanese_armor_doctrine`). Under MtG it also adds `MTG_naval_treaty_adherent`.
- Lines 330–430: **resistance/compliance setup** on non-core holdings: 609 East Hebei, 745 Dalian, 524 Taiwan, 647/684/633 Pacific Mandate, and Korea 527/1028/525/1029/1030/1031 (`start_resistance = yes`, `set_compliance`, `set_garrison_strength`).
- Line 431: `store_core_states_on_game_start = yes`.
- Lines 437–625: `set_technology`, `set_grand_doctrine = grand_battleplan`/`new_base_strike`, `complete_special_project` (sp_naval_cruiser_submarine), `add_breakthrough_progress`, and the DLC-conditional `set_oob`/`set_naval_oob`/`set_air_oob`. LaR adds operatives (`JAP_create_yoshiko_kawashima_operative`).
- Lines 625–635: `set_convoys = 400`; **`set_autonomy = { target = MAN autonomous_state = autonomy_wtt_imperial_protectorate }`**. MEN becomes a puppet only in the 1939 block (line 915).
- Lines 637–647: `set_politics` (ruling `neutrality`, elections every 48 months) and `set_popularities` (fascism 35 / neutrality 40 / democratic 23 / communism 2).
- Lines 650–776: about 120 `recruit_character` lines, plus an NCNS-only block. The ruling leader is `JAP_keisuke_okada` (`japan_militarism_ideology`).
- Line 865: fake bookmark ideas.
- Line 871: `1939.1.1 = { … }`.
- From line 1168 to the end, **at file top level**: `create_equipment_variant` blocks for tanks (NSB), aircraft (BBA) and all ship classes ("Nagato Class", "Kongo Class", …). The OOB files reference these by `version_name` and `owner = JAP`.

#### Army/Navy split and the road to the China war

- **Imperial Influence** is the 1.20 army/navy split. It consists of the variables and DMs above, the `JAP_*_faction_tier_*` ideas, the scripted effects, the inlay GUI, `SEA_imperial_influence_events`, and the `JAP_imperial_influence_decision_cat` decisions.
- There is **no "Marco Polo Bridge" decision** in 1.20. The China war is driven by the mission **`JAP_kwantung_army_impatience`** (`common/decisions/JAP.txt` line 5694):
  - It is activated by focuses (`japan.txt` lines 3904 and 7217).
  - `days_mission_timeout = JAP.kwantung_army_timeout_time_var`, set to 725 in history line 278.
  - Its `timeout_effect` sends `SEA_japan_popup_events.19` (the Shanghai ultimatum) to whoever controls state 613 (Shanghai) and sets `JAP_post_marco_polo_event_triggered_flag`.
  - China's side reads it in `CHI_decision_categories.txt:500` and `china_nationalist_sea.txt`.
  - `JAP_intervene_in_china` decisions handle the war itself; China is identified with `is_literally_china` (`CHI_scripted_triggers.txt:74`).
- **Manchukuo:** MAN is a JAP subject from `set_autonomy` in JAP history. MAN's own history file only has the 1939 `add_to_war`.

### 2.2 Other tags (brief)

| Tag | Tags file → country file | History | OOB (`history/units`) | Characters | Focus | Ideas | Decisions | Events / other |
|---|---|---|---|---|---|---|---|---|
| **MAN** | `countries/Manchukou.txt` | `MAN - Manchukou.txt` (capital 328; its own state-shintoism variables) | `MAN_1936`, `MAN_1939` | `MAN.txt` | `manchukuo.txt` (`manchukuo_focus`), `manchukuo_TSR.txt` (`manchukuo_focus_tsr`, NCNS) | `manchukou.txt` | `MAN_decisions.txt`, cat `MAN_decision_categories.txt` | `WTT_Manchukou.txt`, `TSR_Manchukuo.txt`; `scripted_effects/MAN_scripted_effects.txt`; `ai_strategy/MAN_ai_strategies.txt`; MIO `MAN_organization.txt` |
| **KOR** | **Exists**: `countries/Korea.txt` (`00_countries.txt:49`) | `KOR - Korea.txt`: capital 525 Seoul, legacy `oob = "KOR_1936"`, democratic ruling party, recruits Rhee, Lyuh, Kim Il-sung, Yi Un, … | `KOR_1936` (template only, "Releaseable only"), `KOR_1939` | `KOR.txt` (8 characters) | none (generic) | none | `decisions/KOR.txt` (`foreign_politics`, `political_actions`) | **Releasable**: 6 JAP-owned states have only KOR cores (not JAP), so it can be released via the standard release mechanic or console `release KOR`. With game rule `asia_colonization_status = ASIA_DECOLONIZED`, `04_mtg_on_actions.txt` (~2234) runs `JAP = { release = KOR }`, frees MAN/MEN, gives 745 to MAN and 524 to CHI, and gives 609 to CHI (or to HBC with NCNS). `14_sea_on_actions.txt` ~4137 moves KOR-cored states to KOR when JAP and KOR are subjects of the same overlord. Division names in `KOR_names_divisions.txt`. |
| **CHI** | `countries/China.txt` | `CHI - China.txt` (capital 1035 Nanjing; NCNS → `set_oob = "CHI_1936_sea"`, else `CHI_1936`; 1939 creates `faction_template_chinese_united_front`) | `CHI_1936{,_sea}`, `_naval_mtg`, `_naval_legacy`, `_air_bba`, `_air_legacy`, 1939 equivalents, `CHI_united_front` | `CHI.txt`, `Warlords_China.txt` | `china_nationalist.txt`, `china_nationalist_sea.txt` (NCNS), shared `china_shared.txt` / `china_shared_TSR.txt` (`shared_focus`) | `china.txt`, `china_shared.txt` | `CHI_decisions.txt`, `CHI_warlord_decisions.txt`, `anti_japan_infiltration.txt` | `China.txt`, `WTT_China.txt`, `SEA_Nat_China.txt`, `WTT_china_political_power_struggle.txt`; scripted `CHI_*`, `WTT_china_political_struggle_*`; 9 `CHI_*strategy_plan` files |
| **PRC** | `countries/ComChina.txt` | `PRC - ComChina.txt` | `PRC_1936{,_TSR}`, `PRC_1939{,_TSR}`, `PRC_SOV_reinforcements{,_2}` | `PRC.txt` | `china_communist.txt` (WtT, no NCNS), `china_communist_sea.txt` (NCNS), `china_communist_warlord_TSR.txt` | `comchina.txt` | `PRC.txt` + category | `WTT_PRC.txt`, `SEA_Communist_China.txt`; `bop/PRC.txt` (balance of power); scripted `PRC_*` |
| **GXC** Guangxi | `countries/Guangxi.txt` | `GXC - Guangxi.txt` | `GXC_1936{,_sea}`, `GXC_1939` | `Warlords_China.txt` | `china_warlord.txt` / `china_warlord_sea.txt` (shared warlord trees), `TSR_lingguang_incident_joint_branch.txt` | `china_warlord.txt` | `CHI_warlord_decisions.txt` | `SEA_Warlords.txt`; `WTT_warlord_scripted_*` |
| **YUN** Yunnan | `countries/Yunnan.txt` | `YUN - Yunnan.txt` | `YUN_1936{,_sea}`, `YUN_1939` | `Warlords_China.txt` | warlord trees | `china_warlord.txt` | warlord decisions | same as above |
| **SHX** Shanxi | `countries/Shanxi.txt` | `SHX - Shanxi.txt` | `SHX_1936{,_sea}` | `Warlords_China.txt` | warlord trees | ″ | ″ | ″ |
| **XSM** Xibei San Ma | `countries/Xibei San Ma.txt` | `XSM - Xibei San Ma.txt` | `XSM_1936{,_sea}`, `XSM_1939` | `Warlords_China.txt` | warlord trees, `ncns_ma_clique_joint_branch.txt` | ″ | ″ | ″ |
| **SIK** Sinkiang | `countries/Sinkiang.txt` | `SIK - Sinkiang.txt` | `SIK_1936{,_sea}`, `SIK_1939` | `Warlords_China.txt` | warlord trees | `sinkiang.txt` | ″ + `formable_nation_decisions.txt` | ″ |
| **MEN** Mengkukuo | `countries/Mengkukuo.txt` | `MEN - Mengkukuo.txt` (independent in 1936; JAP puppet + at war with CHI in the 1939 block) | `MEN_1936`, `MEN_1939` | `MEN.txt` | none specific | `mengkukuo.txt` | `MEN.txt` | — |

The new NCNS Chinese tags all exist in `00_countries.txt` and have their own `history/countries/<TAG> - *.txt`: `GDC` Guangdong, `SND` Shandong, `SIC` Sichuan, `NXM` Ningxia Ma, `GSM` Gansu Ma, `XIC` Xi'an, `KHM` Khotan Ma, `KUM` Kumul, `RNG` Reorganized National Government, `HBC` Hebei-Chahar. Note that the HBC history file name has two spaces: `HBC  - Hebei-Chahar.txt`. The bookmark lists them as minors.

The `is_literally_china` trigger covers `CHI PRC GXC YUN SHX XSM SIK GDC SND SIC NXM GSM XIC KHM KUM RNG HBC`. **Our new "中国諸省聯合" tag must be added to it** (by overriding `CHI_scripted_triggers.txt`); otherwise the China-related scripts will not recognise it.

---

## 3. State IDs (1936.1.1, vanilla)

Method: all 1081 `history/states/*.txt` files were parsed. Each `history` block was applied, including dated blocks dated on or before `1936.1.1` and `IF has_dlc` branches, under two scenarios:

- **base**: integrated DLCs (WtT, TfV, DoD, MtG) true, NCNS false. This matches the local install.
- **NCNS**: the same plus NCNS.

Notes on the tables:

- In every listed state the controller equals the owner at 1936 (no `controller =` lines apply before 1938).
- The **"NCNS diff"** column shows the NCNS owner, or `=` when only the cores differ.
- Buildings are the state-level `buildings` values: Infra / Civ = `industrial_complex` / Mil = `arms_factory` / Dock = `dockyard` / Air = `air_base`. Naval bases are given as `province:level`.
- `1939:` lists building changes in the `1939.1.1` block.
- VPs show the top three (`province=value`, name from `victory_points_l_english.yml`).
- "capital of X" means `capital = <state>` in X's country history.
- State files are named like `282-Japan.txt`, `524-Taiwan.txt`, `1035 - Nanjing.txt` (naming is inconsistent, so search by `id`).
- Totals at 1936: JAP-owned 26 civ / 16 mil / 15 dock (incl. Korea, Dalian, East Hebei); MAN 2/3/0; CHI 16/11/2.
- **Weihaiwei** is not a separate state; it is VP province 4205 (with naval base 2) inside **597 Shandong**. **Qingdao** is its own state, 743.
- Kurils: 555 (one state for the whole chain, naval base at 1399 Shumshu). Karafuto: 537 South Sakhalin (`ANU`,`JAP` cores), with North Sakhalin 655 being SOV.


#### Korea (JAP-owned, KOR cores) — 6 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 525 | Gyeonggi | JAP | KOR |  | town | 6961368 | 2 | - | 1 | - | - | - | **capital of KOR** Seoul 7125=3 |
| 527 | Pyongan-Hwanghae | JAP | KOR |  | town | 4516134 | 2 | 1 | - | - | 1003:2 | - | Pyongyang 4052=3; Sinijiu 11835=1; Haeju 1003=1 |
| 1028 | Hamgyong | JAP | KOR |  | rural | 2258066 | 2 | - | - | - | 898:1 | - | Hamhung 6928=1; Chongjin 898=1 |
| 1029 | Gangwon | JAP | KOR |  | rural | 1328410 | 2 | - | - | - | - | - | Chuncheon 1148=1 |
| 1030 | Gyeongsang | JAP | KOR |  | town | 4761368 | 2 | - | - | 1 | 4056:4 | - | Busan 4056=5; Daegu 12089=1 |
| 1031 | Chungcheong-Jeolla | JAP | KOR |  | rural | 3761368 | 2 | 1 | - | - | 7175:3 | - | Cheongju 10115=1; Daejeon 11977=1; Jeonju 4126=1 … |

#### Karafuto / Kurils / Sakhalin — 3 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 537 | South Sakhalin | JAP | ANU,JAP |  | rural | 331943 | 2 | - | - | - | 12446:1 | - | Toyohara 12446=1 |
| 555 | Kuril Islands | JAP | ANU,JAP |  | tiny_island | 15000 | 2 | - | - | - | 1399:3 | - |  |
| 655 | North Sakhalin | SOV | ANU,FER,SOV |  | pastoral | 94759 | 2 | - | - | - | - | 1 |  |

#### Ryukyu — 1 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 526 | Okinawa | JAP | JAP,OKN |  | small_island | 578000 | 2 | - | - | - | 11932:3 | 3 | **capital of OKN** Naha 11932=10 |

#### Taiwan — 1 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 524 | Taiwan | JAP | CHI,FOR,PRC |  | large_town | 5291537 | 3 | - | 1 | - | 12068:10,7186:2 | 6 | **capital of FOR** Taipei 7186=5; Gaoxiong 12068=1 |

#### Kwantung Leased Territory — 1 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 745 | Dalian | JAP | CHI,MAN,PRC |  | large_town | 1034074 | 3 | 1 | - | - | 1150:5 | 1 | Dalian 1150=1 |

#### Japan home islands (Hondo + Hokkaido) — 13 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 282 | Kanto | JAP | JAP |  | megalopolis | 15773000 | 4 | 4 | 2 | 4 | 9998:6 | 6 | **capital of JAP** Tokyo 1182=50; Yokohama 9998=25 1939:arms_factory=3,dockyard=4,industrial_complex=5 |
| 528 | Kitakyūshū | JAP | JAP |  | city | 6046000 | 4 | 1 | 1 | 3 | 9950:6 | 3 | Nagasaki 9950=15; Kokura 1025=10; Fukuoka 7110=5 … 1939:dockyard=4,industrial_complex=2 |
| 529 | San'yo | JAP | JAP |  | large_city | 4431000 | 4 | 1 | 2 | 2 | 1092:10 | 3 | Hiroshima 1092=20; Okayama 7212=10; Shimonoseki 11985=2 1939:dockyard=3,arms_factory=3,industrial_complex=2 |
| 530 | Shikoku | JAP | JAP |  | town | 3310000 | 2 | 2 | 1 | - | 4179:1 | 3 | Matsuyama 4179=10; Kochi 7197=8 |
| 531 | Kansai | JAP | JAP |  | metropolis | 12015000 | 4 | 4 | 2 | 2 | 1136:6,7072:3 | - | Osaka 7072=40; Kyoto 11960=20; Maizuru 1136=1 1939:arms_factory=3,industrial_complex=5 |
| 532 | Tokai | JAP | JAP |  | large_city | 7174000 | 4 | 2 | 1 | 1 | - | - | Nagoya 10125=25; Shizuoka 7087=3 1939:arms_factory=2,industrial_complex=3 |
| 533 | Kita-Tohoku | JAP | JAP |  | town | 4266278 | 2 | 1 | - | - | 9859:6 | 6 | Aomori 6994=5; Akita 1063=2; Morioka 9807=1 |
| 534 | Koshinetsu | JAP | JAP |  | city | 2064402 | 2 | 2 | 2 | - | - | - | Niigata 1117=10; Nagano 10015=10; Toyama 10128=1 |
| 535 | Hokuriku | JAP | JAP |  | city | 3871000 | 2 | 2 | 1 | 1 | - | - | Kanazawa 10032=15 |
| 536 | Hokkaido | JAP | ANU,EZO,JAP |  | rural | 3012000 | 2 | - | - | - | - | - | **capital of ANU/EZO** Sapporo 10444=15; Asahikawa 12421=5; Hakodate 3962=2 |
| 1018 | Minami Kyūshū | JAP | JAP |  | rural | 3023000 | 2 | 1 | - | 1 | - | - | Kagoshima 4102=15; Miyazaki 1020=2 |
| 1019 | Minami Tohoku | JAP | JAP |  | town | 2796521 | 2 | 1 | 1 | - | - | - | Sendai 7169=15; Fukushima 4118=2 |
| 1020 | San'in | JAP | JAP |  | rural | 1111000 | 2 | 1 | - | - | - | - | Tottori 10055=1 |

#### Nanpo / Marianas islands (JAP-cored) — 3 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 645 | Iwo Jima | JAP | JAP |  | small_island | 1018 | 2 | - | - | - | 13025:1 | 1 | Iwo Jima 13025=5 |
| 646 | Saipan | JAP | GUM,JAP |  | small_island | 21657 | 2 | - | - | - | 3995:1,13023:1 | 3 | Saipan 3995=1 |
| 648 | Marcus Island | JAP | JAP |  | tiny_island | 42 | 2 | - | - | - | 13026:1 | 1 |  |

#### South Seas Mandate (JAP-owned, not JAP-cored) — 3 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 633 | Marshall Islands | JAP | FSM |  | small_island | 52517 | 2 | - | - | - | 13040:1,13041:3,13043:1,13046:1,1002:1,13039:1,13045:1 | 2 | Kwajalein 13041=3; Eniwetok 13046=1 |
| 647 | Palau | JAP | FSM,PLU |  | small_island | 12100 | 2 | - | - | - | 4357:1 | 1 | **capital of PLU** Koror 12103=2; Ngaraard 4357=1 |
| 684 | Caroline Islands | JAP | FSM |  | small_island | 42357 | 2 | - | - | - | 2489:6,13028:1,13030:1,13031:1,13032:1,13034:1,13035:1,13036:1 | 3 | **capital of FSM** Truk 2489=5; Yap 13028=1 |

#### Other JAP-owned/controlled — 1 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 609 | East Hebei | JAP | CHI,PRC | = cores:CHI,HBC,PRC | town | 6960000 | 3 | 1 | 1 | - | 3900:2 | - | Tongzhou 11822=2; Tangshan 1052=1 |

#### Manchukuo (MAN) — 7 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 328 | Kirin | MAN | CHI,MAN,PRC |  | rural | 7536266 | 2 | - | - | - | - | - | **capital of MAN** Hsinking 4572=1; Harbin 10433=1 |
| 610 | Jehol | MAN | CHI,MAN,PRC |  | pastoral | 1975377 | 2 | - | - | - | - | - | Jehol 11801=2; Chaoyang 934=1 |
| 714 | Heilungkiang | MAN | CHI,MAN,PRC |  | pastoral | 3694191 | 2 | - | - | - | - | - | Heihe 1693=2; Ulanhot 12485=1; Mohe 7848=1 |
| 715 | Liaobei | MAN | CHI,MAN,PRC |  | town | 3643373 | 2 | 1 | 1 | - | - | - | Tongliao 11836=1 |
| 716 | Liaoning | MAN | CHI,MAN,PRC |  | city | 10264620 | 2 | 1 | 2 | - | 11764:3 | 5 | Mukden 11771=3; Yingkou 11764=1 |
| 717 | Sungkiang | MAN | CHI,MAN,PRC |  | pastoral | 5224174 | 2 | - | - | - | - | - | Jiamusi 10463=1 |
| 761 | Hulunbuir | MAN | CHI,MAN,PRC |  | pastoral | 2000000 | 2 | - | - | - | - | - | Manzhouli 10612=1; Genhe 1776=1; Hailar 13150=1 … |

#### Mengkukuo (MEN) / Inner Mongolia — 6 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 611 | Chahar | MEN | CHI,MEN,PRC | = cores:CHI,HBC,MEN,PRC | pastoral | 1470000 | 2 | 1 | - | - | - | - | Zhangbei 10397=2 |
| 612 | Xilingol | MEN | CHI,MEN,PRC | = cores:CHI,HBC,MEN,PRC | rural | 566000 | 1 | - | 1 | - | - | - | Xilinhot 10372=1; Erenhot 12448=1 |
| 621 | Suiyuan | SHX | CHI,MEN,PRC,SHX |  | pastoral | 1582100 | 1 | 1 | - | - | - | - | Ulanqab 7158=1; Kweisui 7631=1 |
| 746 | Ordos | SHX | CHI,MEN,PRC,SHX |  | pastoral | 500000 | 1 | - | - | - | - | - | Ordos 3427=1; Wuhai 10854=1 |
| 1039 | Hebei-Chahar | CHI | CHI,MEN,PRC | HBC cores:CHI,HBC,MEN,PRC | pastoral | 367500 | 1 | - | - | - | - | - | Kalgan 6904=3 |
| 1043 | Pailingmiao | MEN | CHI,MEN,PRC,SHX |  | pastoral | 3500 | 1 | 1 | - | - | - | - | **capital of MEN** Pailingmiao 12331=1 |

#### Treaty ports / colonies in China — 3 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 326 | Hong Kong | ENG | CHI,PRC |  | large_town | 1143516 | 3 | - | - | - | 10062:6 | 1 | Hong Kong 10062=3 |
| 728 | Guangzhouwan | FRA | CHI,PRC |  | enclave | 200000 | 2 | - | - | - | 11981:1 | - | Zhanjiang 11981=1 |
| 729 | Macau | POR | CHI,PRC |  | enclave | 157805 | 2 | - | - | - | 4189:1 | - | Macau 4189=1 |

#### Mongolia / Tannu Tuva / Tibet — 10 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 322 | Nagqu | TIB | TIB |  | pastoral | 1722000 | 1 | 1 | - | - | - | - |  |
| 329 | Tannu Tuva | TAN | SOV,TAN |  | rural | 85000 | 1 | 1 | 1 | - | - | - | **capital of TAN** Kyzyl 10627=3 |
| 330 | Ulaanbaatar | MON | MON |  | large_town | 435550 | 1 | 3 | 1 | - | - | 1 | **capital of MON** Ulaanbaatar 4801=10; Uliastay 7799=1 |
| 601 | Chamdo | TIB | TIB | = | wasteland | 368200 | 1 | - | - | - | - | - | Chamdo 10856=1 1939:infrastructure=1 |
| 757 | Shigatse | TIB | TIB |  | rural | 1000000 | 1 | 1 | 1 | - | - | - | **capital of TIB** Lhasa 5033=5 |
| 758 | Ngari | TIB | TIB |  | pastoral | 1000000 | 1 | - | - | - | - | - |  |
| 817 | Gobi | MON | MON |  | wasteland | 11000 | 1 | - | - | - | - | - | Sainshand 12612=1 |
| 818 | Khovd | MON | MON |  | pastoral | 149000 | 1 | - | - | - | - | - | Ulaangom 7843=1 |
| 819 | Dornod | MON | MON |  | pastoral | 88250 | 1 | - | - | - | - | - | Bayan Tümen 12557=1 |
| 820 | Khövsgöl | MON | MON |  | pastoral | 88200 | 1 | - | - | - | - | - | Darkhan 7717=2; Erdenet 7676=1 |

#### China — owner CHI — 27 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 595 | Fujian | CHI | CHI,PRC |  | town | 11755600 | 2 | 1 | - | - | 7071:1,4196:3 | - | Fuzhou 4196=3; Xiamen 7071=1 |
| 596 | Zhejiang | CHI | CHI,PRC |  | town | 21230700 | 2 | - | - | - | 7191:1,9974:3,1055:3 | 1 | Ningbo 9974=1; Hangzhou 7191=1; Wenzhou 1055=1 … |
| 597 | Shandong | CHI | CHI,PRC | SND cores:CHI,PRC,SND | rural | 12791066 | 2 | - | - | - | 4205:2,1104:1 | - | Yantai 1104=2; Weihaiwei 4205=1 |
| 598 | Jiangsu | CHI | CHI,PRC |  | town | 23669300 | 2 | - | - | 1 | 1029:1 | - | Donghai 1029=2; Xuzhou 7025=1; Yangzhou 4001=1 |
| 600 | Jiangxi | CHI | CHI,PRC |  | town | 15820400 | 1 | 1 | - | - | - | - | Nanchang 3992=3; Ganzhou 7199=1 |
| 602 | Hunan | CHI | CHI,PRC |  | town | 20293700 | 2 | 1 | 1 | - | - | - | Changsha 7097=5; Hengyang 12350=1 1939:industrial_complex=2,infrastructure=3,air_base=1,arms_factory=1 |
| 603 | Guizhou | CHI | CHI,PRC |  | town | 7543200 | 1 | 1 | 2 | - | - | - | Guiyang 4504=3 1939:industrial_complex=4,infrastructure=2,air_base=1,arms_factory=2 |
| 605 | Sichuan | CHI | CHI,PRC | SIC cores:CHI,PRC,SIC | rural | 2724437 | 2 | - | 1 | - | - | - | Wanxian 11865=1 1939:industrial_complex=1,infrastructure=3,arms_factory=1 |
| 606 | Anhui | CHI | CHI,PRC |  | town | 18265400 | 2 | 1 | - | - | - | - | Hefei 7222=1; Anqing 1083=1 |
| 607 | Henan | CHI | CHI,PRC |  | town | 34289800 | 2 | 1 | - | - | - | - | Zhengzhou 9958=2; Kaifeng 7656=1; Luoyang 11931=1 |
| 608 | Beiping | CHI | CHI,PRC | HBC cores:CHI,HBC,PRC | large_city | 9648400 | 3 | 2 | - | - | 10068:2 | 3 | **capital of HBC** Beiping 9843=20; Tianjin 10068=2; Baoding 12026=1 |
| 613 | Shanghai | CHI | CHI,PRC |  | large_city | 6180392 | 3 | - | 2 | 1 | 7014:6 | 6 | **capital of RNG** Shanghai 7014=5 |
| 614 | Hebei | CHI | CHI,PRC | HBC cores:CHI,HBC,PRC | town | 18434900 | 2 | - | - | - | - | - | Shimen 4190=3 |
| 620 | Hubei | CHI | CHI,PRC |  | town | 20433280 | 1 | - | 1 | - | - | - | Mienyang 4130=1; Yichang 1612=1 |
| 743 | Qingdao | CHI | CHI,PRC | = cores:CHI,PRC,SND | large_town | 385000 | 3 | 1 | - | - | 10000:5 | 1 | **capital of ROA** Qingdao 10000=5 |
| 744 | Xian | CHI | CHI,PRC | XIC cores:CHI,PRC,XIC | town | 9000000 | 2 | - | - | - | - | - | **capital of XIC** Xi'an 7301=1 |
| 748 | Zunyi | CHI | CHI,PRC |  | pastoral | 1500000 | 1 | - | - | - | - | - | Zunyi 1010=3 1939:infrastructure=2,air_base=1 |
| 749 | Huangshan | CHI | CHI,PRC |  | town | 5000000 | 2 | - | - | - | - | - | Huizhou 12019=1 |
| 750 | Changde | CHI | CHI,PRC |  | town | 8000000 | 2 | 1 | 1 | - | - | 2 | Changde 7101=10 1939:industrial_complex=2,infrastructure=3,air_base=3,arms_factory=1 |
| 751 | Liangshan | CHI | CHI,PRC | SIC cores:CHI,PRC,SIC | pastoral | 300000 | 1 | - | - | - | - | - | Ya'an 10841=3; Liangshan 7294=1 1939:industrial_complex=1,infrastructure=1 |
| 752 | Ganzi | CHI | CHI,PRC | SIC cores:CHI,PRC,SIC | pastoral | 300000 | 1 | - | - | - | - | - | Kangding 4999=1; Ba'an 12724=1 1939:industrial_complex=1,infrastructure=1 |
| 1034 | Suzhou | CHI | CHI,PRC |  | town | 2472157 | 2 | - | - | - | - | - | Suzhou 10076=3; Nantong 4091=1 |
| 1035 | Nanjing | CHI | CHI,PRC |  | large_town | 8652549 | 2 | 2 | - | - | - | - | **capital of CHI** Nanjing 11913=20 |
| 1036 | Wuhan | CHI | CHI,PRC |  | city | 5108320 | 2 | 1 | 1 | - | - | 1 | Wuhan 4619=10; Hankow 12467=1 |
| 1037 | Chongqing | CHI | CHI,PRC | SIC cores:CHI,PRC,SIC | city | 31777980 | 2 | 1 | 1 | - | - | 2 | **capital of SIC** Chongqing 6999=20; Yibin 11972=1 1939:industrial_complex=3,infrastructure=3,air_base=3,arms_factory=1 |
| 1038 | Jinan | CHI | CHI,PRC | SND cores:CHI,PRC,SND | rural | 25582133 | 2 | 1 | - | - | - | 3 | **capital of SND** Jinan 1069=5; Linyi 4181=1 |
| 1041 | Chengdu | CHI | CHI,PRC | SIC cores:CHI,PRC,SIC | town | 5448874 | 2 | 1 | 1 | - | - | - | Chengdu 4925=10; Guanghan 1367=1 1939:industrial_complex=2,infrastructure=3,arms_factory=1 |

#### China — owner PRC — 3 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 622 | Shaanbei | PRC | CHI,PRC |  | town | 1278000 | 1 | 1 | 1 | - | - | - | Wayaobu 12356=1 |
| 1032 | Yan'an | PRC | CHI,PRC | XIC cores:CHI,PRC,XIC | town | 4670800 | 1 | 2 | 2 | - | - | - | Yan'an 8049=3 |
| 1046 | Yulin | PRC | CHI,PRC |  | town | 1057400 | 1 | - | - | - | - | - | Yulin 7314=1 |

#### China — owner GXC — 6 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 591 | Hainan | GXC | CHI,GXC,PRC | GDC cores:CHI,GDC,PRC | town | 3480000 | 1 | - | - | - | 1070:2 | 1 | Haikou 1070=2; Yaxian 994=1 |
| 592 | Guangzhou | GXC | CHI,GXC,PRC | GDC cores:CHI,GDC,PRC | city | 17835200 | 2 | 2 | 2 | - | 1047:5 | 3 | **capital of GDC** Guangzhou 1047=10; Maoming 12077=1 |
| 593 | Guangdong | GXC | CHI,GXC,PRC | GDC cores:CHI,GDC,PRC | town | 12700000 | 2 | 1 | - | - | 9938:1 | 1 | Kukong 9970=2; Shantou 9938=1; Bao'an 7108=1 |
| 594 | Nanning | GXC | CHI,GXC,PRC |  | town | 3275000 | 2 | 1 | - | - | - | - | **capital of GXC** Nanning 7137=10; Bose 10459=1 |
| 599 | Guangxi | GXC | CHI,GXC,PRC |  | town | 8685200 | 2 | 2 | 1 | - | - | 2 | Guilin 10404=5; Liuzhou 1597=1 |
| 1033 | Nanlu | GXC | CHI,GXC,PRC | GDC cores:CHI,GDC,PRC | town | 4145000 | 2 | 1 | - | - | 10004:1 | - | Fangcheng 10004=1 |

#### China — owner YUN — 2 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 325 | Yunnan | YUN | CHI,PRC,YUN |  | town | 10994500 | 2 | 3 | 1 | - | - | - | **capital of YUN** Kunming 1319=10; Mengzi 4501=1; Pu'er 12262=1 … |
| 747 | Dali | YUN | CHI,PRC,YUN |  | pastoral | 1000000 | 2 | - | - | - | - | - | Dali 7965=3; Heshun 10863=1 |

#### China — owner SHX — 1 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 615 | Shanxi | SHX | CHI,PRC,SHX |  | town | 11601000 | 2 | 2 | 2 | - | - | - | **capital of SHX** Taiyuan 4174=5; Datong 12432=1; Jincheng 1180=1 |

#### China — owner XSM — 10 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 283 | Gansu | XSM | CHI,PRC,XSM | XIC cores:CHI,GSM,PRC,XIC | rural | 2705400 | 2 | 1 | - | - | - | - | Lanzhou 2022=3; Tianshui 7911=1 |
| 604 | Qinghai | XSM | CHI,PRC,TIB,XSM |  | rural | 1196100 | 1 | 2 | - | - | - | - | Yushu 8018=1 |
| 616 | Ningxia | XSM | CHI,PRC,XSM | NXM cores:CHI,NXM,PRC | pastoral | 1077600 | 1 | - | - | - | - | - | **capital of NXM** Yinchuan 8127=3; Alxa Right Banner 5031=1 |
| 753 | Gannan | XSM | CHI,PRC,XSM | SIC cores:CHI,PRC,SIC | rural | 3000000 | 2 | - | - | - | - | - | Minsien 5193=1 |
| 754 | Golog | XSM | CHI,PRC,XSM |  | rural | 400000 | 1 | 1 | 1 | - | - | - | **capital of XSM** Xining 12732=10; Labrang 11448=1 |
| 755 | Haixi | XSM | CHI,PRC,XSM |  | pastoral | 1000000 | 1 | 1 | - | - | - | - | Dulan 10750=1 |
| 756 | Jiuquan | XSM | CHI,PRC,XSM | GSM cores:CHI,GSM,PRC | wasteland | 550000 | 1 | - | - | - | - | - | Jiuquan 7971=1 |
| 1040 | Alxa | XSM | CHI,PRC,XSM | NXM cores:CHI,NXM,PRC | wasteland | 450000 | 1 | - | - | - | - | - | Ejin Banner 4783=1 |
| 1044 | Wuwei | XSM | CHI,PRC,XSM | GSM cores:CHI,GSM,PRC | pastoral | 1010300 | 1 | - | - | - | - | - | **capital of GSM** Wuwei 5100=1 |
| 1045 | Guyuan | XSM | CHI,PRC,XSM | NXM cores:CHI,NXM,PRC | rural | 1105400 | 1 | - | 1 | - | - | - | Guyuan 5025=1 |

#### China — owner SIK — 7 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 287 | Taklamakan | SIK | CHI,PRC,SIK | KHM cores:CHI,KHM,PRC,SIK | wasteland | 28000 | 0 | - | - | - | - | - |  |
| 617 | Urumqi | SIK | CHI,PRC,SIK |  | rural | 1080500 | 2 | 2 | - | - | - | - | **capital of SIK** Ürümqi 4709=5; Hejing 10545=1; Aksu 4682=1 … |
| 618 | Dzungaria | SIK | CHI,PRC,SIK |  | pastoral | 670800 | 2 | 1 | - | - | - | - | Altay 4823=2 |
| 619 | Yarkand | SIK | CHI,PRC,SIK |  | pastoral | 1430700 | 2 | 1 | - | - | - | - | Kashgar 2015=2 |
| 759 | Kunlun Shan | SIK | CHI,PRC,SIK | KHM cores:CHI,KHM,PRC,SIK | wasteland | 70000 | 1 | - | - | - | - | - | Ruoqiang 2074=1 |
| 760 | Dabancheng | SIK | CHI,KUM,PRC,SIK |  | rural | 700000 | 2 | - | 1 | - | - | - | **capital of KUM** Hami 4704=2 |
| 1042 | Khotan | SIK | CHI,PRC,SIK | KHM cores:CHI,KHM,PRC,SIK | wasteland | 380000 | 1 | - | - | - | - | - | **capital of KHM** Hotan 4973=3; Yecheng 1970=1 |

#### Other states with Chinese/Asian cores — 1 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 434 | Arunachal Pradesh | RAJ | RAJ,TIB |  | wasteland | 200000 | 1 | - | - | - | - | - | Itanagar 1116=2; Nyingchi 10810=1 |

#### Soviet Far East & East Siberia (SOV, Irkutsk eastward) — 19 states

| ID | Name | Owner 1936 | Cores | NCNS diff | Category | Manpower | Infra | Civ | Mil | Dock | Naval base (prov:lvl) | Air | VPs (prov=value) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 408 | Vladivostok | SOV | FER,SOV,VLA |  | town | 841465 | 2 | - | - | 1 | 957:8 | 5 | **capital of VLA** Vladivostok 957=15 |
| 409 | Khabarovsk | SOV | FER,SOV,VLA |  | rural | 295605 | 2 | 1 | - | - | 9604:1 | 4 | Khabarovsk 12189=1 |
| 560 | Nikolayevsk | SOV | FER,SOV |  | rural | 97663 | 2 | - | - | - | - | - |  |
| 561 | Amur | SOV | FER,SOV |  | rural | 454281 | 2 | - | 1 | - | - | - | Albazino 7851=1 |
| 562 | Okhotsk | SOV | FER,SOV |  | pastoral | 63480 | 1 | - | - | - | - | - |  |
| 563 | Chita | SOV | FER,SOV |  | rural | 1044310 | 2 | - | - | - | - | 2 | **capital of FER** Chita 4705=1 |
| 564 | Buryatia | SOV | BYA,FER,SOV |  | rural | 370893 | 2 | - | - | - | - | - | **capital of BYA** Ulan Ude 7835=2; Barguzin 12644=1 |
| 565 | Bodaybo | SOV | EVE,FER,SOV |  | rural | 195325 | 1 | - | - | - | - | - |  |
| 566 | Irkutsk | SOV | SOV |  | rural | 755237 | 2 | - | 1 | - | - | 1 | Irkutsk 4797=3 |
| 574 | Yakutsk | SOV | SOV,YAK |  | pastoral | 407866 | 1 | - | - | - | - | 1 | **capital of YAK** Yakutsk 10641=1 |
| 575 | Kirensk | SOV | EVE,SOV |  | wasteland | 146494 | 1 | - | - | - | - | - |  |
| 637 | Kamchatka | SOV | FER,SOV |  | pastoral | 48831 | 1 | - | - | - | 12207:1 | - |  |
| 644 | Kolyma | SOV | SOV,YAK |  | wasteland | 13090 | 1 | - | - | - | - | - | Srednekolymsk 1819=1 |
| 657 | Birobidzhan | SOV | FER,SOV |  | pastoral | 308380 | 2 | - | - | - | - | 2 |  |
| 822 | Chukotka | SOV | CKK,FER,SOV |  | pastoral | 31182 | 1 | - | - | - | - | - | **capital of CKK** Anadyr 13063=1 |
| 874 | Magadan | SOV | FER,SOV |  | pastoral | 63481 | 1 | - | - | - | - | - | Magadan 12683=1 |
| 876 | Udachny | SOV | SOV,YAK |  | wasteland | 12182 | 1 | - | - | - | - | - |  |
| 877 | Verkhoyansk | SOV | SOV,YAK |  | wasteland | 13055 | 1 | - | - | - | - | - | Verkhoyansk 12549=1 |
| 878 | Khatangsky | SOV | SOV,TAY |  | pastoral | 15974 | 1 | - | - | - | - | - |  |

---

## 4. Syntax templates (copied or trimmed from vanilla 1.20)

All files are UTF-8. Vanilla script files often carry a BOM; localisation `.yml` files **must** be UTF-8 **with BOM**. Every localisation file name must end in `_l_english.yml` (or `_l_japanese.yml`), with the first line `l_english:`.

### 4.1 Country history: `history/countries/JAP - Japan.txt`

The pattern below follows JAP lines 1–12, 298–330, 437–647, 727 and 871; train buffer from `GER - Germany.txt:80`; faction from `ENG - Britain.txt:605-624`.

```
capital = 282

set_stability = 0.6
set_war_support = 0.3
set_research_slots = 4
set_fuel_ratio = 1.0
starting_train_buffer = 2          # GER:80; also ENG/FRA/ITA/SOV/USA (values 1.5–5)
set_convoys = 400

add_ideas = {
	limited_exports
	limited_conscription
	partial_economic_mobilisation
	# our spirits…
}

set_technology = {
	infantry_weapons = 1
	basic_train = 1
}
set_grand_doctrine = grand_battleplan        # 1.20 doctrine system
set_grand_doctrine = new_base_strike

IF = { limit = { has_dlc = "No Step Back" }  set_oob = "JAP_1936_nsb"  ELSE = { set_oob = "JAP_1936" } }
IF = { limit = { has_dlc = "Man the Guns" }  set_naval_oob = "JAP_1936_naval" ELSE = { set_naval_oob = "JAP_1936_naval_legacy" } }
IF = { limit = { has_dlc = "By Blood Alone" } set_air_oob = "JAP_1936_air_bba" ELSE = { set_air_oob = "JAP_1936_air_legacy" } }

set_autonomy = { target = MAN autonomous_state = autonomy_wtt_imperial_protectorate }   # remove for our mod (no MAN)

set_politics = {
	ruling_party = democratic
	last_election = "1936.1.1"
	election_frequency = 48
	elections_allowed = yes
}
set_popularities = { democratic = 55 neutrality = 30 fascism = 10 communism = 5 }   # must sum to 100

recruit_character = JAP_keisuke_okada

# ship/tank/plane variants used by OOB "version_name" are defined at top level (JAP lines 1168+):
create_equipment_variant = {
	name = "Nagato Class"
	name_group = JAP_BB_HISTORICAL
	design_team = mio:JAP_sasebo_naval_arsenal_organization
	type = ship_hull_heavy_1
	parent_version = 0
	modules = {
		fixed_ship_battery_slot = ship_heavy_battery_2
		fixed_ship_anti_air_slot = ship_anti_air_1
		fixed_ship_fire_control_system_slot = ship_fire_control_system_0
		fixed_ship_radar_slot = empty
		fixed_ship_engine_slot = heavy_ship_engine_2
		fixed_ship_secondaries_slot = ship_secondaries_1
		fixed_ship_armor_slot = ship_armor_bb_1
		front_1_custom_slot = ship_anti_air_1
		mid_1_custom_slot = ship_secondaries_1
		mid_2_custom_slot = ship_airplane_launcher_1
		rear_1_custom_slot = ship_heavy_battery_2
	}
}

1939.1.1 = { … }   # dated block for the 1939 bookmark
```

Faction at game start. The UK owns the faction in ENG history:

```
# history/countries/ENG - Britain.txt (vanilla lines 605-624)
create_faction_from_template = faction_template_allies
add_to_faction = ENG
add_to_faction = CAN
…
add_to_faction = JAP          # ← our addition (Anglo-Japanese alliance)
```

The vanilla `faction_template_allies` uses `joining_rule_non_fascist` and `dismissal_rule_ideology_not_democratic`. Our Japan must stay democratic, or we define our own template.

Other commands seen in vanilla histories:

- `set_country_flag`, `set_variable`, `add_dynamic_modifier`
- `complete_special_project = { project = sp:… scientist = … state = … }`
- `add_breakthrough_progress = { specialization = specialization_naval value = 0.8 }`
- `set_cosmetic_tag`
- `<state_id> = { start_resistance = yes set_compliance = 15 … }`
- `store_core_states_on_game_start = yes`
- `KOR - Korea.txt` uses the legacy one-liner `oob = "KOR_1936"`.

### 4.2 Characters: `common/characters/JAP.txt`

```
characters = {
	JAP_keisuke_okada = {
		name = JAP_keisuke_okada                     # loc key
		portraits = {
			civilian = { large = GFX_portrait_JAP_keisuke_okada small = GFX_portrait_JAP_keisuke_okada_small }
		}
		country_leader = {
			ideology = japan_militarism_ideology      # sub-ideology token (e.g. liberalism, conservatism, marxism)
			traits = { JAP_moderate_politician_neu }
			expire = "1952.1.1.1"
			id = -1
		}
	}
	JAP_tomoyuki_yamashita = {
		name = JAP_tomoyuki_yamashita
		portraits = { army = { small = GFX_idea_tomoyuki_yamashita large = GFX_portrait_JAP_tomoyuki_yamashita } }
		advisor = {
			cost = 150
			slot = theorist                            # political_advisor / theorist / army_chief / navy_chief / air_chief / high_command …
			idea_token = tomoyuki_yamashita
			ledger = army
			allowed = { original_tag = JAP }
			ai_will_do = { base = 2.5 }
			traits = { grand_battle_plan_expert }
			on_add = { JAP_small_army_faction_gain = yes }     # Imperial Influence hook — drop in our mod
		}
		corps_commander = {                            # JAP.txt:412 pattern
			traits = { politically_connected infantry_leader }
			skill = 3 attack_skill = 3 defense_skill = 2 planning_skill = 3 logistics_skill = 2
			legacy_id = -1
		}
		# field_marshal = { … same keys … }           # JAP.txt:76
	}
	JAP_isoroku_yamamoto = {
		name = JAP_isoroku_yamamoto
		portraits = { navy = { large = GFX_portrait_JAP_isoroku_yamamoto small = GFX_idea_isoroku_yamamoto } }
		navy_leader = {
			traits = { bold aviation_enthusiast superior_tactician }
			skill = 5 attack_skill = 5 defense_skill = 2 maneuvering_skill = 3 coordination_skill = 6
			legacy_id = 0
		}
	}
}
```

Notes:

- Characters only appear in the game when `recruit_character = <id>` runs in country history or an effect.
- Emperor Hirohito is defined with a commented-out `country_leader`; the bookmark shows him through `override_leader_portrait = JAP_emperor_hirohito`.

### 4.3 National spirits: `common/ideas/japan.txt`

```
ideas = {
	country = {
		JAP_militarism = {
			allowed = { always = no }            # cannot be picked manually
			allowed_civil_war = { always = yes }
			removal_cost = -1
			picture = warrior_traditions_idea    # GFX_idea_ prefix is implied
			modifier = {
				mobilization_laws_cost_factor = -0.25
				justify_war_goal_time = -0.2
				research_speed_factor = -0.05
			}
		}
	}
	hidden_ideas = {
		JAP_separate_air_services = { … }
	}
}
```

Other categories present in `japan.txt`: `naval_manufacturer`, `aircraft_manufacturer`, `industrial_concern`, `materiel_manufacturer`, `tank_manufacturer`. Loc keys are `<idea>` and `<idea>_desc`.

### 4.4 Focus tree: `common/national_focus/japan.txt`

```
### search_filters list is documented at top of japan.txt: FOCUS_FILTER_POLITICAL, _RESEARCH, _INDUSTRY,
### _STABILITY, _WAR_SUPPORT, _MANPOWER, _ANNEXATION, _INTERNAL_AFFAIRS, _ARMY_XP, _NAVY_XP, _AIR_XP,
### _BALANCE_OF_POWER, _POLITICAL_CHARACTER, _MILITARY_CHARACTER, _INTERNATIONAL_TRADE, _HISTORICAL
focus_tree = {
	id = japan_wtt_focus
	country = {
		factor = 0
		modifier = { add = 20 tag = JAP }       # our tree: use a higher add or replace japan.txt
	}
	default = no
	continuous_focus_position = { x = 20 y = 1200 }
	shortcut = { name = JAP_military_doctrine_shortcut target = JAP_the_imperial_defense_plan scroll_wheel_factor = 0.65 }

	focus = {
		id = JAP_the_unthinkable_option
		icon = GFX_goal_support_communism
		mutually_exclusive = { focus = JAP_support_the_kodoha_faction focus = JAP_strengthen_civilian_government }
		x = 12
		y = 0
		cost = 10
		ai_will_do = { factor = 2 }
		allow_branch = { NOT = { has_dlc = "No Compromise, No Surrender" } }   # optional
		available = { has_country_flag = JAP_aizawas_trial_over_flag }
		bypass = { has_government = communism }
		cancel_if_invalid = yes
		continue_if_invalid = no
		available_if_capitulated = no
		search_filters = { FOCUS_FILTER_POLITICAL }
		completion_reward = {
			add_ideas = JAP_the_unthinkable_option
			add_political_power = 200
		}
	}
	focus = {
		id = JAP_approach_the_young_officers
		icon = GFX_focus_generic_military_mission
		prerequisite = { focus = JAP_the_unthinkable_option }     # multiple focus= inside one prerequisite = OR
		relative_position_id = JAP_the_unthinkable_option
		x = -1
		y = 1
		cost = 10
		ai_will_do = { factor = 1 }
		search_filters = { FOCUS_FILTER_POLITICAL FOCUS_FILTER_WAR_SUPPORT }
		completion_reward = { add_war_support = 0.1 }
	}
}
```

Notes:

- `shared_focus = { … }` (top level, used in `china_shared.txt`) plus `shared_focus = <id>` inside a tree lets several trees share focuses.
- `inlay_window = { id = … position = { … } }` is used at `japan.txt:104`.
- Joint focuses exist in `*_joint_branch.txt`.
- `override_position = { x y trigger }` exists in 1.20 (`japan.txt` ~243).

### 4.5 Events: `events/SEA_Japan.txt`

```
add_namespace = jmf_japan

country_event = {
	id = jmf_japan.1
	title = jmf_japan.1.t
	desc = jmf_japan.1.desc
	picture = GFX_report_event_japanese_army_parade
	is_triggered_only = yes          # fired by effect/on_action; otherwise give trigger + mean_time_to_happen
	fire_only_once = yes
	option = {
		name = jmf_japan.1.a
		add_political_power = 50
	}
}

country_event = {                     # self-triggering pattern (SEA_imperial_influence_events.500)
	id = jmf_japan.2
	title = jmf_japan.2.t
	desc = jmf_japan.2.desc
	picture = GFX_report_event_JAP_imperial_influence
	trigger = { original_tag = JAP date > 1941.06.01 NOT = { has_war_with = SOV } has_civil_war = no }
	mean_time_to_happen = { days = 35 }
	fire_only_once = yes
	option = { name = jmf_japan.2.a  activate_mission = SOME_MISSION }
}
```

Fire an event from script with `country_event = { id = SEA_japan_popup_events.14 days = 42 }`. That is how `14_sea_on_actions.txt:127-140` schedules the 1936 election.

### 4.6 Decisions: `common/decisions/categories/*.txt` and `common/decisions/*.txt`

```
# categories/JAP_decision_categories.txt
JAP_intervene_in_china = {
	icon = GFX_decision_category_jap_intervene_in_china
	priority = 40
	picture = GFX_decision_cat_picture_JAP_imperial_soldiers
	allowed = { original_tag = JAP }
	# visible = { … }
}

# decisions/JAP.txt  (top-level key = category id)
JAP_intervene_in_china = {
	JAP_china_step_up_war_effort = {
		icon = jap_conquer_china
		visible = { … }
		available = { … }
		fire_only_once = no
		days_remove = 0
		days_re_enable = 30
		cost = 25
		ai_will_do = { base = 201 modifier = { factor = 0 has_country_flag = JAP_slow_down_in_china } }
		complete_effect = { … }
	}
}

# mission pattern (JAP.txt:5694 JAP_kwantung_army_impatience)
JAP_kwantung_army_decisions = {
	JAP_kwantung_army_impatience = {
		priority = 100
		icon = GFX_decision_jap_conquer_china
		available = { hidden_trigger = { always = no } }
		activation = { always = no }                  # activated via activate_mission = <id>
		days_mission_timeout = JAP.kwantung_army_timeout_time_var
		fire_only_once = yes
		visible = { … }
		cancel_if_not_visible = yes
		is_good = no
		timeout_effect = { … }
	}
}
```

Targeted decisions use `target_root_trigger` / `target_trigger` (`JAP.txt` ~5990).

### 4.7 Factions (1.20 template system)

Sources: `common/factions/_documentation.md`, `templates/*.txt` and `documentation/effects_documentation.md`. `create_faction` is documented as **deprecated**; use `create_faction_from_template`.

```
# common/factions/templates/jmf_factions.txt
faction_template_jmf_anglo_japanese_alliance = {
	name = JMF_anglo_japanese_alliance            # loc key
	manifest = faction_manifest_defense_of_democracy   # from goals/faction_manifests.txt
	goals = {
		faction_goal_the_arteries_of_trade        # medium term
		faction_goal_rule_the_waves               # long term
	}
	default_rules = {                             # from rules/*.txt
		joining_rule_non_fascist
		faction_peace_rule_liberation_focus
		government_in_exile_allowed
		change_leader_rule_industry
	}
	icon = GFX_faction_logo_generic_democratic
	# visible = {} / available = {}  (empty visible = script-only template)
	# can_leader_join_other_factions = yes
}

# effect usage
ENG = { create_faction_from_template = faction_template_jmf_anglo_japanese_alliance }
ENG = { create_faction_from_template = { template = faction_template_allies name = JMF_FACTION_NAME icon = GFX_faction_icon color = { 0.5 0.5 0.5 } } }
ENG = { add_to_faction = JAP }
```

Other effects: `set_faction_leader`, `set_faction_name`, `remove_from_faction`, `leave_faction`, `dismantle_faction`, `set_faction_rule`, `add_faction_goal`, `set_faction_manifest`. In NCNS, ENG history also calls `add_faction_goal_slot = { category = long_term value = 1 }`.

Vanilla already has `faction_template_JAP_the_old_alliance` (Anglo-Japanese, democratic) in `japanese_factions.txt`.

### 4.8 Division templates and army OOB: `history/units/JAP_1936_nsb.txt`

```
division_template = {
	name = "Hohei Shidan"
	division_names_group = JAP_INF_01            # common/units/names_divisions
	regiments = {
		infantry = { x = 0 y = 0 }  infantry = { x = 0 y = 1 }  infantry = { x = 0 y = 2 }
		infantry = { x = 1 y = 0 }  infantry = { x = 1 y = 1 }  infantry = { x = 1 y = 2 }
	}
	support = { engineer = { x = 0 y = 0 } recon = { x = 0 y = 1 } artillery = { x = 0 y = 2 } }
	# role = armor   (optional, used for AI)
}
units = {
	division = {
		division_name = { is_name_ordered = yes name_order = 7 }   # or: name = "Ominato Kichi Kaiheidan"
		location = 12421                          # PROVINCE id (Asahigawa)
		division_template = "Hohei Shidan"
		start_experience_factor = 0.3
		start_equipment_factor = 0.8              # optional
		force_equipment_variants = { light_tank_chassis_1 = { owner = JAP version_name = "Type 94 Tankette" } }
	}
}
instant_effect = {
	add_equipment_production = {
		equipment = { type = infantry_equipment_1 creator = JAP }
		requested_factories = 3
		progress = 0.1
		efficiency = 50
		industrial_manufacturer = mio:JAP_kokura_arsenal_organization
	}
}
```

### 4.9 Naval OOB: `history/units/JAP_1936_naval.txt` (MtG)

```
units = {
	fleet = {
		name = "Dai 1 Kantai"
		naval_base = 9998                         # province with naval_base
		task_force = {
			name = "1 Kantai"
			location = 9998
			ship = { name = "Nagato" pride_of_the_fleet = yes definition = battleship start_experience_factor = 0.5
				equipment = { ship_hull_heavy_1 = { amount = 1 owner = JAP version_name = "Nagato Class" } } }
			ship = { name = "Sendai" definition = light_cruiser
				officer = { name = JAP_kosaku_aruga portraits = { navy = { large = GFX_portrait_JAP_kosaku_aruga small = GFX_portrait_JAP_kosaku_aruga_small } } }
				equipment = { ship_hull_cruiser_1 = { amount = 1 owner = JAP version_name = "Sendai Class" } } }
		}
	}
}
instant_effect = {
	add_equipment_production = {
		equipment = { type = ship_hull_submarine_2 creator = "JAP" version_name = "Kaidai III Class" }
		requested_factories = 10
		progress = 0.7
		amount = 1
		industrial_manufacturer = mio:JAP_sasebo_naval_arsenal_organization
	}
}
```

Notes:

- `definition` values seen: `battleship`, `battle_cruiser`, `heavy_cruiser`, `light_cruiser`, `destroyer`, `submarine`, `carrier`.
- `version_name` must match a `create_equipment_variant` `name` created for `owner` (the JAP history file, top level).
- The `_legacy` files use non-MtG equipment.

Air OOB (`JAP_1936_air_bba.txt`) is keyed by **state id**:

```
air_wings = {
	282 = {
		small_plane_airframe_0 = { owner = JAP amount = 72 version_name = "Ki-10" }
	}
}
```

### 4.10 Bookmark: `common/bookmarks/the_gathering_storm.txt`

```
bookmarks = {
	bookmark = {
		name = "GATHERING_STORM_NAME"
		desc = "GATHERING_STORM_DESC"
		date = 1936.1.1.12
		picture = "GFX_select_date_1936"
		default_country = "GER"
		default = yes
		filters = { new_content continent }
		JAP = {
			history = "JAP_GATHERING_STORM_DESC"
			ideology = neutrality
			version = base_game
			available = { NOT = { has_dlc = "No Compromise, No Surrender" } }   # second JAP entry uses required_dlc = { "No Compromise, No Surrender" }
			override_leader_portrait = JAP_emperor_hirohito
			ideas = { JAP_1936_fake_state_shintoism_idea JAP_1936_fake_industrial_idea JAP_militarism }
			focuses = { JAP_sea_purge_the_kodoha_faction JAP_the_unthinkable_option JAP_support_the_kodoha_faction }
		}
		CHI = { minor = yes  history = … ideology = … ideas = { } focuses = { } }
		"---" = { history = "OTHER_GATHERING_STORM_DESC" }
	}
}
```

The 1939 bookmark is `common/bookmarks/blitzkrieg.txt`.

To change the 1936 bookmark:

1. Ship `common/bookmarks/the_gathering_storm.txt` with the same filename; this overrides the whole file. Edit the `JAP` entries (drop the NCNS duplicate, set `ideology = democratic`, list our ideas and focuses). Remove the `MAN` entry. Add our Chinese tags as `minor = yes`.
   - To remove 1939 entirely, use `replace_path="common/bookmarks"` and ship only our file.
   - The ideas and focuses listed are display-only and must exist as ideas/focuses.
2. Text keys (`localisation/english/bookmarks_l_english.yml`): `GATHERING_STORM_NAME`, `GATHERING_STORM_DESC`, `JAP_GATHERING_STORM_DESC`, `CHI_GATHERING_STORM_DESC`, `OTHER_GATHERING_STORM_DESC`, ….
   - Override existing keys by putting them in a file under **`localisation/english/replace/`** (or `localisation/replace/`). The Japanese Language mod uses `localisation/replace/nazi_event_text_l_english.yml` this way.
   - Alternatively, rename the keys in our bookmark file (e.g. `JMF_GATHERING_STORM_DESC`) and define new keys. This is the safest way, with no override needed.

---

## 5. Japanese text and fonts

### 5.1 What 1.20 ships

- `localisation/languages.yml` lists `l_japanese: "日本語"`, `l_simp_chinese` and `l_korean`.
- `localisation/japanese/` has 216 `*_l_japanese.yml` files (official translation). For example, `JAP_GATHERING_STORM_DESC` reads "大日本帝国は岐路に立たされている…".
- Fonts in `gfx/fonts/japanese/` (113 files, 226 MB) are wired through `bitmapfont_override { … languages = { "l_japanese" } }`:
  - 37 overrides in `interface/core.gfx`
  - more in `load_screen_font.gfx` and `chatfonts.gfx`
  - Chinese uses `interface/core_chinese.gfx` (multi-page `…_1of4` to `…_4of4`); Korean uses `core_korean.gfx`.
- **Default (English) fonts** such as `gfx/fonts/hoi_18.fnt` have **333 glyphs** and no CJK.

**Conclusion: Japanese text in `l_english` does not render in vanilla 1.20.** It only renders if the game language is 日本語 or if a mod overrides the fonts.

### 5.2 Glyph coverage check

Every CJK character in this repo's `wiki/**/*.md` was tested against the font files: 2,199 distinct characters, about 1.8 M occurrences.

| Font set | Glyphs | Wiki chars missing | Missing occurrences |
|---|---|---|---|
| Vanilla `gfx/fonts/japanese/hoi_18.fnt` (all JP fonts have 3,325 glyphs) | 3,325 | **147** | 4,045 (0.2%) |
| Japanese Language mod `gfx/fonts/hoi_18.fnt` | 11,782 | 1 (粵) | 1 |

Characters missing from vanilla include many **old-form kanji used for Chinese place and person names**: 臺 灣 滿 廣 學 滇 黔 鄂 豫 晉 滬 粵 閻 (sample). Others include 澎 淮 渤 釧 樽 嶽 and the full-width ＋ ／ ［ ］ and the ideographic space U+3000.

Implication: if we use vanilla fonts, mod text must use shinjitai/common forms (台湾 満 広 学 …) or avoid the rare characters. Otherwise we have to ship extra glyphs.

### 5.3 The installed "Japanese Language mod" (Workshop 1886171068)

- Outer file `U/mod/ugc_1886171068.mod`: `supported_version="1.11.*"`, `version="1.11.13"`. Its `path=` points at a nonexistent `~/Library/Application Support/Steam/...` folder. The real files are under `/Volumes/Transcend/SteamLibrary/steamapps/workshop/content/394360/1886171068/`, which `launcher-v2.sqlite` `mods.dirPath` records.
- Contents:
  - `gfx/fonts/` (118 files, 361 MB) **replaces the vanilla default font files by identical path** (`hoi_18.fnt`, `vic_22.fnt`, …). So it works for **any** language, including `l_english`.
  - Every font path that 1.20 `interface/*.gfx` references by default exists in the mod **except `hoi_30_cyrillic`**, which is used only for `l_russian`/`l_polish`.
  - `localisation/english/` has 131 files that **overwrite vanilla English loc files by filename with a 1.11-era Japanese translation**, plus `localisation/replace/nazi_event_text_l_english.yml`.
- There is no `interface/` folder and no exe patch. It is purely file-replacement fonts plus loc.
- Risk: its 131 English loc files are from 1.11. Wherever 1.20 added keys to those same filenames, the keys disappear and show as raw keys. Strings in files it doesn't ship stay English.

### 5.4 Recommendation

Choose one of the following (in order of preference):

1. **Ship our own font override for `l_english` that reuses the vanilla Japanese fonts.** There is no external dependency and no 360 MB of fonts.
   - Copy the 37 `l_japanese` overrides from `interface/core.gfx` and `load_screen_font.gfx` into, for example, `interface/jmf_fonts_l_english.gfx`, changing only the language:
     ```
     bitmapfonts = {
         bitmapfont_override = {
             name = "hoi_18"
             fontfiles = { "gfx/fonts/japanese/hoi_18" }
             languages = { "l_english" }
         }
         # … same for ToolTip_Font, AnimatedMapText, Main_16, Main_14*, garamond_14, vic_18/22/36(_black),
         # hoi_16mbs, hoi_18b, hoi_18mbs, hoi_20b, hoi_20bs, hoi4_typewriter16/22(_inverted), hoi_24header,
         # nsb_hoi_24header, hoi_30header, hoi_36header, nsb_hoi_36header, hoi_22tech, hoi_22chat, hoi_33,
         # hoi_arrow_font, tahoma_60 (→ hoi_mapfont4_0 + hoi_mapfont4_1), hoi_30, Arial12, cg_16b,
         # loadscreen_header/loadscreen_tip (load_screen_font.gfx)
     }
     ```
   - The `bitmapfont_override` mechanism is language-generic; vanilla already uses it for `l_russian`/`l_polish`. Whether a mod `.gfx` override takes precedence for `l_english` **must be tested in-game (unverified)**.
   - Limit: the 147 missing kanji, so write in common forms. If we must have them, `fontfiles` accepts several files (`tahoma_60` lists two, Chinese lists four). We could generate a small supplementary `.fnt`/`.dds` page holding the missing glyphs **(unverified that glyphs fall back across files; the Chinese 1of4..4of4 split suggests they merge)**.
2. **Author localisation as `l_japanese`** (`localisation/japanese/*_l_japanese.yml`, header `l_japanese:`) and ask players to set the game language to 日本語.
   - This is the officially supported path: correct fonts and a 1.20-accurate vanilla Japanese UI.
   - Same 3,325-glyph limit.
   - We can additionally duplicate the files as `l_english` with option 1 for English-language clients.
3. **Depend on the Japanese Language mod** by putting `dependencies = { "Japanese Language mod" }` in the descriptor. The key exists in the exe, and the launcher DB has a `mods_dependencies` table.
   - It gives near-complete glyph coverage.
   - It is pinned to 1.11, it clobbers 131 vanilla English loc files with stale text, and users of a 1.20 build would see missing strings.
   - **Not recommended** unless the user plays with it anyway. If used, our mod must load **after** it, but nothing in our mod should depend on its loc.
   - Do **not** copy its font files into our mod (redistribution of someone else's assets).

---

## 6. Testing

### 6.1 Launching

- Executable: `G/hoi4.app/Contents/MacOS/hoi4`. The wrapper `G/run_hoi4` sets `LD_LIBRARY_PATH` and runs `hoi4 "$@"`.
- `launcher-settings.json` gives:
  - normal args `["-gdpr-compliant"]`
  - "Open game in Debug Mode": `["-gdpr-compliant","-debug_mode"]`
- Flags present in the 1.20 exe strings: `debug_mode`, `debug`, `historical_ai`, `nosound`, `crash_data_log`, `filelist`, `mod=`, `gdpr-compliant`, `hotjoin`. Exact semantics are not documented locally; `-debug_mode` is the one the launcher uses.
- **Skipping the launcher:** run the exe directly. The game then reads **`U/dlc_load.json`** for the enabled mods. For example:
  ```
  "/Volumes/Transcend/SteamLibrary/steamapps/common/Hearts of Iron IV/hoi4.app/Contents/MacOS/hoi4" -debug_mode -gdpr-compliant
  ```
  Current `dlc_load.json`:
  ```json
  {"enabled_mods":["mod/ugc_3382293355.mod","mod/ugc_699709023.mod"],"disabled_dlcs":[]}
  ```
  For our mod, write `{"enabled_mods":["mod/jphist.mod"],"disabled_dlcs":[]}`. Paths are relative to `U` and point at the **outer** `.mod` file.
  - `disabled_dlcs` can force-test the non-DLC branches.
  - Steam must be running for DLC/ownership checks **(unverified for direct exe launch on macOS)**.

### 6.2 Launcher 2 (1.20) and playsets

- DB: `U/launcher-v2.sqlite`. Tables:
  - `mods` (`gameRegistryId = "mod/<file>.mod"`, `dirPath`, `status`, `source` = steam/local, `requiredVersion`)
  - `playsets` (`isActive`, `loadOrder`)
  - `playsets_mods` (`playsetId`, `modId`, `enabled`, `position`)
  - `mods_dependencies`
- Existing playsets: "Yojo Senki" (JP language mod at position 0 + Youjo Senki), "vanilla", and "The Great War" (active).
- JSON backups of playsets are in `U/playsets_backup/*.json` (`{"game":"hoi4","name":…,"mods":[{displayName,enabled,position,steamId}]}`).
- Flow: put `jphist.mod` in `U/mod/`, open the launcher (it imports local `.mod` files into `mods` with `source=local`), and create a playset with our mod (plus the font option chosen in §5). When you press Play, the launcher writes `dlc_load.json` from the active playset.
- Don't edit the sqlite while the launcher is running. Editing `dlc_load.json` directly and launching the exe is the scriptable route.

### 6.3 Logs and debugging

- Logs: `U/logs/` → `error.log`, `game.log`, `system.log` (prints `Version:` and `Active Mod:` lines), `text.log`, `setup.log`, … The existing logs are from a 1.14.9 run (Oct 2024); the game has not been run since the 1.20 update on this machine.
- Crash dumps: `U/crashes/`, `U/exceptions/`.
- Script docs in `G/documentation/`:
  - `effects_documentation.md`
  - `triggers_documentation.md`
  - `modifiers_documentation.md`
  - `script_concept_documentation.md`
  - `console_commands_documentation.md`
  - `loc_objects_documentation.md`
  - `dynamic_variables_documentation.md`
- In-game console commands (verified in `console_commands_documentation.md`):
  - `tag <TAG>`, `event <id> [<TAG>]`, `observe`, `debug_tooltip`, `debug_show_event_ID`
  - `reloadinterface`, `reloadoob`, `reloadtechnologies`, `update_loc <tag>`, `reload_textures`
  - `release <TAG>`, `setowner`, `setcontroller`, `annex`, `whitepeace`, `research`, `pp`, `cp`
  - `Focus.AutoComplete`, `Focus.IgnorePrerequisites`, `Focus.NoChecks`, `GUI.Wireframe`
- Workflow: launch with `-debug_mode`, start the 1936 bookmark as JAP, check `error.log` for lines mentioning our files (search for `jphist`/our file names), then hot-reload with the console.
