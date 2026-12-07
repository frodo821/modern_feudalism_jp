# Japan: military and economy, 1936-01-01 (research brief)

Scope: Japan's army, navy, air arms and economy at the mod start date (1936-01-01), the 1936–1940 buildup, and how this differs from vanilla HoI4 v1.20 `JAP`.

Conventions:
- Wiki paths are relative to the repo root.
- **[EST]** marks a number I derived or estimated. It is not a wiki value.
- **[PROPOSAL]** marks values from `wiki/editorial/*-review-1942-04-30/`. Both reviews are labelled `PROPOSAL_NOT_ACTIVE_SIMULATION_STATE`, so they are author working drafts and not canon.
- The wiki fixes most quantities at **1937** (often 1937-01-01, the day after the naval treaties lapsed). I back-estimate 1936 values from the annual series in `wiki/history/1930-1937-thirties.md` (section "1930〜1937年の年次経路") and from the 1936 budget columns in `wiki/military/naval-buildup-1937.md`.

Territorial scope matters for every comparison below. This Japan holds the home islands, Ryukyu (a lordship of the 尚 house), Hokkaido, the Kurils, Taiwan and Penghu (an imperial special territory), and the South Seas mandate north of the equator.
- It does **not** hold Korea (independent), South Sakhalin, the Kwantung lease, Manchukuo or East Hebei (`wiki/regions/karafuto.md`, `wiki/regions/taiwan.md`, `wiki/diplomacy/paris-peace-league.md`, `wiki/overview/worldline.md`).
- The wiki's 1937 national aggregates include Taiwan (`wiki/regions/taiwan.md`, section "1937年の台湾経済").

---

## 1. Army (帝国陸軍)

### Origins and organisation

- **Origin.** The army descends from the 1861 national standing army (全国常備軍). It was raised under the 公武協定 imperial coastal-defence mandate, funded mainly by domain cash levies plus some seconded domain troops. It passed intact to the court in 1866 (`wiki/military/standing-army-1861.md`, `wiki/military/imperial-army.md`).
- **No lord armies.** In the 1870s the lords commuted their military obligations to cash (軍費金納) and disbanded their own forces. Universal conscription came by imperial statute (例) in the late 1870s, and by the 1880s the national army had a near-monopoly on external defence. Lords keep only police and limited guard forces, and these sit **outside** the army (`wiki/military/imperial-army.md`, sections "統一国軍への移行" and "組織構成"). A three-tier model with lord reserve armies was explicitly rejected (same file, section "編集注：却下・修正された案").
- **How lords contribute.** They pay the statutory contribution (諸侯の法定拠出), a statutory formula tied to economic strength that feeds imperial military funds (`wiki/economy/imperial-finance.md`). They compete for **influence**: producing generals and admirals, winning procurement orders, placing cadets at the academies, and shaping the budget in the 元老院. In the wiki's words, "大領主は軍事力そのものを保有するのではなく、軍事力を生み出す産業・人材・政治的影響力を保持する" (`wiki/military/imperial-army.md`, section "大領主の影響力競争"). In HoI4 this belongs in **MIOs and political factions, not in units**.
- **Command authority.** The emperor has no inherent supreme-command prerogative. Military authority belongs to constitutional state organs, and declaring war needs 元老院 consent (`wiki/military/imperial-army.md`, section "対外行動と開戦の手続き").
- **Combat experience.** The army's only large war was the 1887–89 Sino-Japanese War. There was no Russo-Japanese War. In WWI the army sent observers, technicians and medical staff only (`wiki/military/imperial-army.md`, section "第一次世界大戦と欧州派兵問題"). Its strategic posture is "撃退できるが占領を目指さない" (able to repel, not aiming to occupy).

### Personnel and order of battle (wiki values are 1937)

Source: `wiki/military/imperial-army.md`, sections "人員規模" and "平時編制と兵役（1937年）". The wiki labels these values 検討案のまま確定 (accepted as drafted).

| Item | 1937 | Notes |
|---|---:|---|
| Army active personnel | 250,000 | Navy active 200,000; civilian staff etc. 80,000; total 530,000 |
| Guards plus 12 divisions (10 home, 1 Hokkaido, 1 Taiwan), about 12,000 each in peacetime | about 160,000 | |
| Independent mixed brigades (Ryukyu, Tsushima, etc.) | about 10,000 | |
| Army aviation | about 20,000 | No independent air force |
| Fortress and coastal artillery | about 15,000 | |
| Staff, schools, supply, recruits in training | about 45,000 | |
| Conscription | 2-year selective service | About 110,000 inducted a year, roughly 15% of the 750,000 men aged 20 |
| Reserves | 5 years reserve, 10 years second reserve | Mobilisable to **30–35 divisions** |
| Equipment standard | **undefined** (装備水準は未定) | |
| China | Small guard detachments at China Federation (中国諸省聯合) ports, rail junctions and warehouses, held jointly with the UK since the Northern Expedition (1926–28) | Drawn on rotation from home divisions and already counted in their strength. No occupation and no military government. |

**1936 back-estimate [EST].** Keep 250,000 and 13 divisions.
- Army spending was 4.4 recurrent + 1.1 capital = 5.5億円 in 1936, against 5.3 + 0.7 = 6.0 in 1937 (`wiki/military/imperial-army.md`, section "国防費"). Because no continental war takes place, the army is not expanding.
- The same file's projection has army recurrent spending rising only about 0.04億円 (4 million yen) a year through 1940.

**Doctrine flavour.**
- A small, well-funded, British-aligned peacetime army with long institutional continuity but no modern large-war experience.
- WWI lessons were observed but never tested.
- The army is defensive and deterrent, not built for continental offensives.
- The modern industrial base is strong. In 1937 the country produced 300,000 motor vehicles and had 1.33 million in use (`wiki/economy/manufacturing-1937.md`).

**HoI4 implications.**
- Land grand doctrine: `grand_battleplan`, the same as vanilla JAP and ENG, with little or no starting mastery.
- Replace the vanilla `JAP_imperial_army_dm` values. These are: morale +5%, initiative +10%, supply consumption +20%, artillery attack −10%.
- Remove the Kwantung, militarism and army-faction flavour.
- Conscription law: `limited_conscription` fits. Reasoning: 110,000 a year over 15 reserve classes gives roughly 1.6 million trained reserves, about 2% of the population [EST].

### Proposed 1936-01-01 land OOB versus vanilla

Vanilla `JAP_1936_nsb.txt` has 60 units:
- 15 square `Hohei Shidan`
- 9 cavalry
- 30 `Chuton-chi` garrisons
- 3 independent mixed brigades
- 2 motorised (including the Guards)
- 1 SNLF

These are spread across Japan, Korea, Manchuria, East Hebei, Dalian and the Mandate.

Proposal [EST], from the wiki totals above:

| Template (suggested) | Composition (NSB) | Count | Locations |
|---|---|---:|---|
| 師団 (peacetime, about 12k) | 9 infantry + 2 artillery; support: engineer, recon | 12 | 10 home divisions spread across Kanto, Tokai, Hokuriku, Kita- and Minami-Tohoku, San'yo/San'in, Shikoku, Kita- and Minami-Kyushu. **Hokkaido** (Asahikawa, as in vanilla) and **Taiwan** (Taipei). The wiki does not give stations: "本土10" only. |
| 近衛師団 | Same template, higher XP and equipment | 1 | **Kyoto** (state 531 Kansai). The capital is Kyoto, not Tokyo. |
| 独立混成旅団 | 4 infantry + 1 artillery | 2–3 | Okinawa (Naha) and Tsushima, plus possibly the Kurils. The wiki says "琉球・対馬など". |
| 要塞・沿岸砲兵 | Garrison or static template | 6–8 | Naval bases: Yokosuka, Kure, Sasebo, Maizuru, Ominato, Mako (Penghu). Ogasawara and the Kurils become relevant after 1938. |
| 中国警備隊 (optional) | Small garrison brigade | 1–2 | China Federation key points. The wiki gives no locations. Alternatively leave these out, since their strength is already inside the home divisions. |

Remove all Korea, Manchuria, Dalian, East Hebei and South Sakhalin units. Remove cavalry divisions: none are mentioned. Remove the large Mandate garrison chain. The wiki is silent on Mandate garrisons; at most keep one small unit at Truk or Palau [EST].

Wartime mobilisation to 30–35 divisions is a good candidate for a focus or decision chain using reserve divisions.

---

## 2. Navy (帝国海軍)

### Doctrine and strategy

- **Commerce protection first.** There was no Tsushima and no fleet-decisive-battle (艦隊決戦) creed. The navy grew up to keep sea lanes open for a resource-importing economy. It wants three capabilities: excluding enemy battleships, escorting the fleet, and anti-submarine warfare (`wiki/military/navy-strategy.md`).
- **Fleet shape.** After the 1930 London treaty the navy shifted toward "軽巡洋艦＋護衛駆逐艦＋空母航空隊＋基地航空隊＋対潜部隊". This is close to the Royal Navy model and unlike historical Japan's heavy cruisers, big destroyers and long-range torpedo tactics (same file, section "1930年の艦隊とロンドン条約後の方向性").
- **Aviation-first doctrine (航空主兵論).**
  - In 1935 an Anglo-Japanese joint air-attack trial on retired capital ships and radio-controlled targets was a large success.
  - **Both navies formally adopted aviation-first doctrine in 1936.**
  - Carriers became the core of the fleet. Battleships became fleet support: Japan builds "防空戦艦" (anti-aircraft battleships), while the UK cancels new battleships.
  - The two navies agreed common carrier-aircraft standards and the development of trade-protection escort carriers from 1937.
  - Both intelligence services jointly ran a disinformation operation that led the US to underrate the shift. The US caught on in 1936–37 but kept its battleship-plus-air doctrine for 1937.
  - Sources: `wiki/military/naval-aviation-1935.md`.
- **After the 1937 alliance: three missions (三任務論).** Attack the enemy fleet, attack the enemy's coastal naval base infrastructure, and keep own sea lanes open. Force structure (`wiki/military/containment-strategy.md`):
  - Two strike fleets: the 北方打撃艦隊 (Hokkaido and Kurils toward the Aleutians and Alaska) and the 中央太平洋打撃艦隊 (Ogasawara toward Midway and Hawaii).
  - Six regional escort commands: North Pacific, Central Pacific, South Pacific, Sea of Japan, East and South China Seas, Indian Ocean.
  - Island base air groups, the "不沈空母" (unsinkable carrier) policy.

### Fleet at 1937-01-01 (≈ end-1936)

Sources: `wiki/military/fleets-1937.md`, `wiki/military/naval-buildup-1937.md`, section "1937年初めの日本海軍の兵力".

| Type | Ships | Kilo long tons | Detail |
|---|---:|---:|---|
| Capital ships | 9 | about 270 | 4 "relatively new" battleships (35,000 t each, 23–25 kn), 4 battlecruisers (27,500 t, 27–30 kn), 1 old battleship (20,000 t, 18–20 kn). Readiness: 6 deployable, 2 in major refit or long repair, 1 in training or reserve. |
| Carriers | 6 | 120 | 2 large fleet carriers (25,000 t, 30–32 kn, 72 aircraft each). 3 medium fleet carriers (20,000 t, 30–32 kn, 60 each). 1 old training carrier (10,000 t, 18–23 kn, 24). **All built as carriers from the keel up. There are no battleship or cruiser conversions.** 348 aircraft in total. Readiness: 4 deployable, 1 in refit, 1 in training. |
| Heavy cruisers | 9 | about 80 | |
| Light cruisers | 30 | about 185 | Being reoriented toward fleet anti-aircraft work and trade protection |
| Destroyers | about 120 | about 155 | About 50 fleet type (about 230 crew each) and about 70 escort type (about 130 crew) |
| Escorts and small combatants | about 60 | about 50 | About 80 crew each |
| Submarines | about 42 | about 45 | |
| **Total** | | **about 905** | Treaty cap 910 |

- Ship crews total about 66,600 at full complement; actual strength is about 60,000.
- The navy's 200,000 active personnel include aviation, maintenance, bases and overseas staff (`wiki/military/naval-buildup-1937.md`, section "艦隊の維持・更新費の積算").
- **Named ships and classes:** the wiki gives **none**. Ship names and individual building histories are explicitly undecided (`wiki/military/fleets-1937.md`, section "編集注：未決の論点": "三国の保有艦の艦名、個艦の建造史、艦齢は定まっていない"). The ships retired for the 1935 trial are also unnamed (`wiki/military/naval-aviation-1935.md`). Historical IJN names such as Kaga, Akagi and Hosho should **not** be assumed, because this navy has different hull origins.
- **Count discrepancy.** The [PROPOSAL] naval review (`wiki/editorial/naval-review-1942-04-30/model.json`, key `opening_1937`) splits the same tonnage into CA 8, CL 25, DD 100, ESC 50, SS 30, plus CV 5 and 1 training carrier. The model states that these counts come from average-hull assumptions. Use the canon counts above unless the author decides otherwise.

**1936-01-01 back-estimate [EST].**
- Total tonnage was essentially the same as at the end of 1936. In 1931–36 Japan could add only 10,000 tons net. The 2.3億円 a year spent on construction and refits went to like-for-like replacement, about 50,000 tons a year of new ships (`wiki/military/naval-buildup-1937.md`).
- The capital ship used in the 1935 trial was already retired, so there were 9 capital ships on 1936-01-01.
- Medium carriers were completed "1920年代後半から1936年" (from the late 1920s to 1936). One medium carrier may therefore still be fitting out on 1936-01-01. Options: start with 6 carriers, or start with 5 plus one in the production queue at high progress.
- Put about 50,000 tons a year of replacement CL, DD and SS hulls in the starting production queue.

### Proposed HoI4 naval OOB (MTG hulls) [EST]

| Wiki type | HoI4 mapping | Count |
|---|---|---:|
| New battleship (35,000 t) | `battleship`, `ship_hull_heavy_1`, modernised variant with AA emphasis | 4 |
| Battlecruiser | `battle_cruiser`, `ship_hull_heavy_1`, fast | 4 |
| Old battleship | `battleship`, `ship_hull_heavy_1`, poor variant, reserve | 1 |
| Large and medium fleet carriers | `carrier`, `ship_hull_carrier_1` (purpose-built; larger deck for the large pair) | 5 |
| Old training carrier | `carrier`, small hull (`ship_hull_carrier_conversion_ca` is the closest vanilla size, but it is not a conversion here) | 1 |
| Heavy cruisers | `ship_hull_cruiser_2` | 9 |
| Light cruisers | `ship_hull_cruiser_1` and `_2`, with dual-purpose and AA fits | 30 |
| Fleet destroyers | `ship_hull_light_2` | about 50 |
| Escort destroyers | `ship_hull_light_1`, ASW fit (depth charges, sonar) | about 70 |
| Small escorts (≈ 830 t) | Light hull, ASW. Alternatively abstract roughly half into convoy escort to avoid 60 tiny hulls. | about 30–60 |
| Submarines | `ship_hull_submarine_1` and `_2` | about 42 |

For comparison, vanilla `JAP_1936_naval.txt` has 194 ships: 6 BB, 3 BC, 4 CV (three of them conversions), 14 CA, 21 CL, 94 DD, 52 SS. Its start queue includes Hiei, the Soryu-class pair, Zuiho, Shoho, Mogami-class ships, Chitose and Chiyoda.

The proposed navy has more cruisers, destroyers and escorts, fewer heavy cruisers and submarines, and better carriers. Vanilla's Taiwan fleet (3 Kantai) becomes the East and South China Sea escort command (Mako or Keelung).

Fleet stations (the wiki does not specify them [EST]):
- Yokosuka and Kure: battle and carrier groups. Japan runs 2 carrier pairs in peacetime and concentrates 4 when needed (`wiki/military/fleets-1937.md`).
- Sasebo: China and Taiwan sea lanes.
- Ominato and Hakodate: north. In Hokkaido only the naval base land is imperial; the port cities themselves belong to lordships (`wiki/regions/hokkaido.md`).
- Mako: Taiwan Strait.

### Naval doctrine and tech at start

**Grand doctrine.** Use `new_base_strike`, the same as vanilla JAP; it has port strike +0.4 and carrier organisation +20. Mastery should be **higher** than vanilla, reflecting the 1935 trial and 1936 adoption.

Subdoctrine candidates (checked to exist in `common/doctrines/subdoctrines/sea/`):

| Track | Subdoctrine | Reason |
|---|---|---|
| carriers | `carrier_battlegroups` or `floating_airfields` | Carrier-centred fleet able to strike both ships and bases |
| capital_ships | `battleship_antiair_screen` | Exact match for 防空戦艦 |
| screens | `convoy_escort` | Trade protection. `anti_aircraft_cruisers` is the alternative. |
| submarines | `submarine_fleet_operations` | Scouting and constraining enemy fleets |
| carriers (later) | `escort_carrier_support` | Requires `sp:sp_naval_escort_carrier`. Complete it through the 1937 joint escort-carrier focus. |

**Treaty status.** Keep `MTG_naval_treaty_adherent` until 1936-12-31, then fire an expiry event. After the treaty ends, every limit on total tonnage, ship-type totals, individual displacement and gun calibre is gone, and so is the 1922 capital-ship building holiday (`wiki/military/naval-buildup-1937.md`, section "条約失効と建艦の自由"). The second London conference opened in December 1935 and collapsed completely in spring 1936 (`wiki/history/1938-1940-european-war.md`).

### 1937 building programme ("建艦中核案") for focuses and events

Ships laid down 1937–40 and targeted for about 1942 (`wiki/military/containment-strategy.md`, section "新造計画"):

| Type | Size | Japan | Unit cost (1937 prices) | Role |
|---|---|---:|---:|---|
| Large fleet carrier | about 32,000 t, 84 aircraft | 4 | 0.9億円 | Fleet and coastal-base strike |
| Anti-aircraft battleship (防空戦艦) | about 40,000 t | 2 | 1.6億円 | Air and surface cover for fast carrier groups. Slips first if the shipyards jam. |
| Escort carrier | about 12,000 t, 24 aircraft | 6 | 0.18億円 | Convoys. Prototypes first; not all laid down in 1937. |
| Light cruiser | about 8,000 t | 8 | 0.32億円 | |
| Destroyer | about 2,000 t | 40 | 0.08億円 | |
| Small escort | about 900 t | 60 | — | |
| Submarine | about 1,500 t | 12 | — | |
| Oilers, repair and supply ships | — | 16 | — | |

- New combatant tonnage is about 496,000 t. New-ship cost is about 17.6億円, or about **23.5億円** including major refits and a 20% reserve. The yards need **140,000–160,000 t a year of completions in 1941–42**.
- Retirements: the old battleship and the 2 oldest first-line battleships.
- Target fleet for about 1942: 9 fleet carriers, 6 escort carriers, 1 training carrier, 8 battleships (2 of them new AA battleships). Roughly 1.2 million t in total.
- Navy personnel would grow from 200,000 to **280,000–320,000**.
- The naval air arm needs 2,800–3,400 aircraft, with 1,200–1,600 delivered a year. National aircraft production must rise above **3,500 a year**.

**Completion dates.**
- Canon gives only "1942年頃" (around 1942). Progress in canon is tracked as abstract work points:
  - Japan's large-ship programme: 51.2% at end-1939 and 66.2% at 1940-09-30.
  - Escort and supply ships: 58.1% and 73.0% at the same dates.
  - Kurils and Ogasawara key bases: complete on **1940-03-31**.
  - Naval aircrew: 55.2% and 65.5%.
  - Sources: `wiki/military/rearmament-progress-1937-1940.md`.
- The [PROPOSAL] hull schedule (`wiki/editorial/naval-review-1942-04-30/model.json`, key `new_hulls`), useful as event dates but not canon:

| Type | Ships | Laid down | Accepted |
|---|---|---|---|
| Large carrier | CV1–CV4 | 1937-01, 1937-07, 1938-01, 1938-07 | 1940-07, 1941-01, 1941-07, 1942-01 |
| AA battleship | BB1–BB2 | 1937-07, 1938-01 | 1942-01, 1942-07 |
| Escort carrier | CVE1–CVE6 | — | First 1939-09, then about every 6 months to 1942-03 |
| Light cruiser | 8, in pairs | — | 1939-09, 1940-07, 1941-05, 1942-03 |
| Submarine | 12, in threes | — | From 1939-03 |
| Destroyer | 40 | — | 8 in 1939, 16 in 1940, 8 in 1941, 8 in 1942 |
| Small escort | 60 | — | 24 in 1939, then 12 a year |

- Same file, [PROPOSAL] yard capacity: 6 large, 14 medium and 55 small slipways. Annual new naval work of 90,000 t in 1937 and 205,000–220,000 t from 1938. 20% of capacity is held back for repairs.

---

## 3. Air arms (no independent air force)

Aviation is split between the army and navy, which matches the spirit of vanilla's `JAP_separate_air_services` idea.

**Naval aviation, early 1937** (`wiki/military/naval-buildup-1937.md`):

| Category | Aircraft |
|---|---:|
| Carrier aircraft | about 350 (complement 348; 324 on the 5 first-line carriers) |
| Land-based air groups | 700–800 |
| Seaplanes | about 200 |
| **First-line total** | **1,200–1,400** |
| Trainers and others | about 500 |

- Unit cost is 50,000–200,000 yen. The 1936 capital budget for aircraft and air facilities was 0.6億円, enough for 300–500 aircraft a year.
- The [PROPOSAL] tech review picks 350 carrier, 750 land-based, 200 seaplanes and 500 trainers, for 1,800 in all (`wiki/editorial/technology-review-1942-04-30/model.json`, key `annual_accounts`).

**Army aviation.** About 20,000 personnel (`wiki/military/imperial-army.md`). **No aircraft count is given.**
- [EST] 600–900 aircraft, scaled from the navy's ratio of about 10 personnel per aircraft and the army's larger share of procurement.

**National aircraft production** (`wiki/economy/manufacturing-1937.md`):
- 1937: 2,500 built against 3,500 capacity; productivity about 55% of the US.
- Makers: 尾張徳川系, 中島系 and the joint company 東洋航空機.
- Engines and precision parts partly depend on foreign technology.
- The Anglo-Japanese engine cooperation "効果は1937年以降に現れるものとして先取りしない" (its effects appear only from 1937 and must not be pulled earlier).
- [PROPOSAL] customer split for 1937: navy 600, army 1,300, civil 450, export 150. Production 1938–40: 2,800, 3,100, 3,400 (`wiki/editorial/technology-review-1942-04-30/model.json`, key `annual_accounts`).

**HoI4 comparison.**
- Vanilla `JAP_1936_air_bba.txt` has about 830 aircraft in total, about 300 of them carrier-type.
- Proposal [EST]:
  - About 1,300 naval aircraft: about 350 carrier-type CV wings, about 750 land-based naval bombers and fighters, about 200 patrol/floatplanes.
  - Plus 600–900 army aircraft.
- Air grand doctrine: vanilla JAP has none in 1936. Suggested strike subdoctrines: `air_subdoctrine_carrier_strikes` and `air_subdoctrine_naval_torpedo_tactics`. Suggested heavy subdoctrine: `air_subdoctrine_open_ocean_air_patrol` for island-base patrol.

---

## 4. Economy

### Headline figures

| Indicator | 1936 | 1937 | Source |
|---|---:|---:|---|
| Nominal GDP | 366億円 (reference) | 400億円 | `wiki/history/1930-1937-thirties.md`; `wiki/economy/economy-1937-overview.md` |
| Real GDP (PPP) | ≈ 25% of US [EST] | **27% of US**, about 76% of the UK home economy, about 116% of France, about 128% of historical Japan, about 60% of the USSR, about 62% of Germany | `wiki/economy/yen-prices-1937.md`, section "列強との実質経済力比較" |
| Crude steel | 10.5 million t | 11.5 million t (capacity 13.5 Mt; historical Japan 5.8 Mt; UK 13.19 Mt; US 53.24 Mt) | `wiki/economy/manufacturing-1937.md` |
| Domestic coal | 54.5 million t | 54 Mt produced, plus 6 Mt imported; 58 Mt consumed | `wiki/economy/energy-1937.md` |
| Power generation | — | 65 billion kWh, 72% hydro (about 2.15 times historical) | `wiki/economy/energy-1937.md` |
| Merchant fleet | ≈ 8.65 million GRT [EST: interpolated between 6.5 Mt in 1930 and 9.0 Mt in 1937] | 9.0 million GRT (UK 17.5 M, US 12.4 M) | `wiki/military/naval-buildup-1937.md` |
| Merchant shipbuilding | — | 750,000 GRT a year, second only to the UK | `wiki/economy/manufacturing-1937.md` |
| Defence spending | 15.0億円 (4.1% of GDP; navy 9.5, army 5.5) | 18.8億円 (navy 12.8) | `wiki/military/naval-buildup-1937.md` |
| Imperial government debt (year end) | 149億円 | 160億円 | same file |
| Net foreign assets | 81.9億円 | 97.1億円 | `wiki/history/1930-1937-thirties.md` |
| Population | ≈ 77 million [EST] | 78 million (including Taiwan) | `wiki/military/naval-buildup-1937.md` |
| Unemployment | — | 2.42% | `wiki/overview/worldline.md` |

**Industrial structure** (`wiki/economy/manufacturing-1937.md`). The summary phrase is "大型設備を用いた素材生産と規格化された工業製品の量産には強いが、高精度な生産設備の自給…には弱い" (strong in bulk materials and standardised mass production on large plant, weak in making its own high-precision equipment).
- Manufacturing value added is 132億円, 33% of GDP. Heavy and chemical industry makes up 54.5% of it.
- Productivity relative to the US:
  - **Strong:** heavy electrical 95%, non-ferrous smelting 90%, basic steel 80%.
  - **Weak:** machine tools 45%, radio and precision equipment 40%.
- Things that succeeded: coastal integrated steelworks, the national industrial standard (帝国工業規格), heavy electrical equipment, electrochemistry, car and aircraft mass production.
- Things that failed: high-precision machine tools, **shipyard process standardisation** (most ships remain one-off builds), radio and vacuum tubes, light-industry automation.
- Non-ferrous metals: domestic output of refined metal is 850,000 t, including 160,000 t of aluminium. Ore is imported and the refined metals are net exports.

### Resource import dependence (1937)

Sources: `wiki/economy/resource-strategy.md`, `wiki/economy/energy-1937.md`.

| Resource | Import share | Main sources |
|---|---:|---|
| Crude oil | **93%** (0.6 Mt domestic: Akita 0.32, Niigata 0.20, Hokkaido 0.05, Taiwan and others 0.03) | 9.85 Mt of crude and products from the **US 4.2 Mt**, the Dutch East Indies 3.0, British fields and refineries 1.8, others 0.85. Japanese-owned overseas fields supply 2.5 Mt of the 8.4 Mt crude imports. |
| Iron ore | **86%** (2.2 Mt domestic, of which 0.6 Mt mined, mostly at Kamaishi) | 13.1 Mt from the China Federation 4.0, British Malaya 3.2, Korea 2.8, British India 1.8 |
| Coking coal | 37% | Coal imports overall: China 3.0, Australia 1.5, Korea 0.8 |
| Other metals: self-sufficiency | Copper 13%, zinc 11%, chromium ore 10%, manganese 8%, nickel 2.5%, tin 1.7%, bauxite 0.6% | |

- **Strategic risk:** the US supplies about 43% of oil imports even though the US is the designated rival. This is a good hook for embargo events.
- Commonwealth trade: since the 1931 agreement Japan has had a fixed import quota from the Commonwealth of at least 10億円 a year. It was raised to 13億円 by 1935, and actual 1937 imports were 16.3億円. The 1932 Ottawa conference secured non-discriminatory long-term supply contracts (`wiki/economy/strategic-stockpile.md`).

**Coal and energy** (`wiki/economy/energy-1937.md`).
- 1937 output by region: Kyushu 25.5 Mt (47%), **Hokkaido 19.5 Mt (36.1%)**, Joban 5 Mt, Yamaguchi and Chugoku 3 Mt.
- Hokkaido's coalfields are kept alive by long-term contracts with lord-house conglomerates.
- Mechanisation failed, so output is falling from about 60 Mt in 1930.
- Electricity: lord-house utilities produce 48% of power. The largest are 松江松平 8.5%, 鳥取池田 7.7%, 佐竹 7.4%, 尾張徳川 6.5% and 紀伊徳川 5.4%.
- Grid frequency is 50 Hz in the east and 60 Hz in the west.

**Strategic stockpile** (官民共同備蓄; `wiki/economy/strategic-stockpile.md`). Built mostly in the 1929–31 price trough. The end-1937 figures are labelled 検討案 (draft):

| Item | Stock | Coverage |
|---|---:|---|
| Oil | 5.5 Mt (navy 2.5, government 1.5, oil and shipping firms 1.5) | About 7 months of consumption. The navy's share covers about 18 months of peacetime defence use. |
| Coal | 6.5 Mt | About 40 days |
| Iron ore | 4 Mt | About 3 months |
| Rice | 2.5 Mt | About 3 months |
| Nickel | about 20,000 t | About 24 months |
| Copper, tin, chromium, manganese, bauxite | — | 6–12 months |
| **Total value** | **about 21億円** | |

The system is designed to cover short disruptions; it cannot replace imports for long.

### Proposed HoI4 economy (1936-01-01) [EST]

**Vanilla baselines** (owned states, parsed from `history/states/*.txt`):
- JAP total: 26 civilian, 16 military, 15 dockyards.
  - Home islands, Okinawa, Hokkaido and the Kurils: 22 / 13 / 14.
  - Taiwan: 0 / 1 / 0.
  - Korea: 2 / 1 / 1. East Hebei: 1 / 1. Dalian: 1 / 0.
- UK home (ENG-core states): 24 / 14 / 19.
- USA: 129 / 10 / 22.
- France: 35 / 8 / 11.
- Germany: 35 / 28 / 10.

**Scaling.** Vanilla home islands plus Taiwan give 50 buildings (22 civ + 14 mil + 14 dock). Multiplied by 1.28 (real GDP versus historical Japan) that is about 64 for 1937. Scaling by 1936 steel (10.5 Mt / 11.5 Mt ≈ 0.92) gives **about 58–60 on 1936-01-01**. Cross-checks: UK home 57 × 0.76 ≈ 43; France 54 × 1.16 ≈ 63. Vanilla does not scale buildings to GDP for the US, so the US is not used.

| | Vanilla JAP (all owned) | Proposed 1936 (home + Taiwan) | Reasoning |
|---|---:|---:|---|
| Civilian factories | 26 | **28–30** | Large non-military economy: trade, construction, public investment |
| Military factories | 16 | **12–14** | Peacetime spending of 4% of GDP, no China war, small army. Air production of about 1,900 military aircraft a year keeps the count from falling further. |
| Dockyards | 15 | **18–19** | Merchant building of 750,000 GRT a year, second only to the UK (vanilla UK has 19). The navy is 905 kt against the UK's 1,185 kt, and 2/3 of defence spending goes to the navy. |
| Convoys | 400 | **about 490** | 8.65 M GRT. Pro-rata: UK vanilla 1000 / 17.5 M and US 700 / 12.4 M both give about 57 per million GRT. |
| Research slots | 3 | **4** | GDP above France and close to the UK (both comparable with vanilla 4) |
| Economy law | partial_economic_mobilisation | `civilian_economy` | Peacetime footing |
| Trade law | — | `export_focus` (or `free_trade`) | 1920s policy shifted to "輸出市場確保と原料輸入自由化" (securing export markets and freeing raw-material imports) |

**Where to place additions** (wiki industrial geography):

| Area | HoI4 state | Industry |
|---|---|---|
| Hokkaido | 536 (vanilla 0/0/0) | Coal 36%; Muroran steel and machinery under 福井松平, who moved the house seat to Muroran. Add 1 civ and 1 dock. (`wiki/regions/hokkaido.md`) |
| Ibaraki (Kanto) | 282 | 那珂川 heavy electrical and non-ferrous on the former Mito lands; Joban coal |
| Tokai / Nagoya | 532 | 尾張徳川: aircraft, cars, power |
| San'in | 1020 | 松江松平 electric-furnace special steel, 鳥取池田 hydro |
| Kita-Kyushu | 528 | Steel, coal, 鍋島 shipbuilding |
| Hiroshima | 529 | 浅野 shipbuilding and ports |

**Resources** [EST]. These are abstractions; the import shares above are the anchor.

| Resource | Vanilla home (+Taiwan) | Proposed | Reasoning |
|---|---:|---:|---|
| Steel | 60 | 35–40 | Domestic metal mining collapsed in the 1930s (iron ore output fell from 1.8 Mt to 0.6 Mt) |
| Chromium | 52 | about 8 | Domestic output 20,000 t against 200,000 t demand |
| Oil | 6 (+3 Taiwan, +3 South Sakhalin, which is not Japanese here) | 7–8 home: Akita 4, Niigata 3, Hokkaido 1. Taiwan 0–1. | |
| Aluminium | 4 | 1–2 | Bauxite 0.6% self-sufficient. Represent the 160,000 t smelting industry through ideas or trade, not raw ore. |
| Tungsten | 8 | keep 8 | No wiki data |

**Representing the stockpile.** Use a high starting fuel ratio and fuel-silo tech, an idea such as "官民共同備蓄" that reduces the lack-of-resource penalty, and a one-off decision "備蓄放出" that grants temporary resources. Vanilla `JAP_early_industrialization_efforts_dm` raises consumer goods +30% and industry air damage +25%; replace it.

### Industrial concerns and design companies

Sources: `wiki/economy/manufacturing-1937.md`, `wiki/economy/business-groups-1937.md`, `wiki/economy/lord-houses-economy.md`, `wiki/editorial/technology-review-1942-04-30/model.json` [PROPOSAL items marked].

| Field | Lord-house capital (領主系) | Independent business families and joint companies (独立系・共同出資) | Fit with vanilla MIOs |
|---|---|---|---|
| Integrated steel | **南部製鉄系**, 2.3 Mt (20%), with an overseas coking-coal procurement network. Special steel: **松江松平系**, 0.46 Mt from electric furnaces. | 帝国製鉄事業 (imperial, 2.3 Mt); 東洋製鉄 (三井, 古河, 三菱, banks; 2.2 Mt); 日本臨海製鉄 (住友, 大倉; 1.8 Mt) | Material and armour suppliers. Good as industrial-concern advisors or ideas. |
| Heavy electrical | **那珂川系**, 細川系 | 日本産業電機 (那珂川, 住友, independents) | Replaces `JAP_hitachi_*` naturally: Hitachi lies on the former Mito lands now held by 那珂川 |
| Shipbuilding and marine engines | **鍋島** (shipbuilding, machinery, materials), **浅野** (shipbuilding, shipping, ports), **島津** | **岩崎・三菱**: 三菱造船, 三菱重工業, 三菱機関製作所 (lead in large engines and reduction gears) and the largest merchant fleet at 1.2 M GRT. **川崎系** (ships, rolling stock; second engine line). Lord-house engine works make up 30% of the 1937 intake mix [PROPOSAL]. | Keep `JAP_mitsubishi_*` and `JAP_kawasaki_dockyards`. Add 鍋島 and 浅野 yards. Naval arsenals are imperial; the wiki names only the former shogunate 横須賀 yard. |
| Aircraft and engines | **尾張徳川系** (aircraft and engines "成功") | **中島系**; **東洋航空機** (尾張徳川 plus independent machinery capital). [PROPOSAL]: 中島 runs its own improved engine line; 東洋 runs the British joint line from 1938–39. | Keep `JAP_nakajima`. Add 東洋航空機 and an 尾張徳川 aviation MIO. Aichi, Kawanishi and Tachikawa are not mentioned. |
| Machine tools and precision | **福井松平** (general to mid-precision machine tools, textile machinery, civil optics), 鍋島, 藤堂, 細川 | **日本精密工業** (福井松平, 藤堂, business capital). High-precision tools are imported. | New MIO |
| Motor vehicles | 尾張徳川 | 豊田系, independent machinery firms | Replaces `JAP_nissan` and `JAP_tokyo_automobile_industries` (Nissan and the Aikawa group are not attested) |
| Chemicals | 細川, 佐竹, 鳥取池田, 松江松平 (power partners) | **日本窒素** (野口), 日本電気化学 | — |
| Oil | **佐竹** (Akita production and refining) | **日本石油** group (overseas fields, 900,000 GRT of tankers), 小倉石油 | — |
| Radio | — | [PROPOSAL] 海事通信共同事業 (日本産業電機, 古河, 日本精密工業) | Reflects a weak sector |
| Army arsenals | Not described in the wiki | — | Keep the generic imperial arsenals (Kokura, Osaka, Nagoya, Sagami) as placeholders and flag them |

---

## 5. Technology versus vanilla JAP 1936

| Area | Relative to vanilla | Basis |
|---|---|---|
| Carriers | **Ahead.** 6 purpose-built carriers; standard hull for all 5 first-line ships; fleet doctrine in place; carrier aircraft at least as good as vanilla. Escort carrier development from 1937 (special project `sp_naval_escort_carrier`). | `wiki/military/fleets-1937.md`, `wiki/military/naval-aviation-1935.md` |
| Naval doctrine | **Ahead.** Formal aviation-first doctrine in 1936. Common standards with the UK for carrier aircraft, fuel, radios and maintenance gear. | `wiki/military/naval-aviation-1935.md` |
| Fleet anti-aircraft | Slightly ahead in emphasis (AA cruisers, AA battleship concept). The wiki warns that the 1937 AA guns and fire control were limited. | same file |
| ASW and convoy work | **Ahead.** WWI convoy experience in the Mediterranean and Indian Ocean; a dedicated class of escort destroyers. | `wiki/military/navy-strategy.md` |
| Torpedo, night action, heavy cruisers, big submarines | **Behind or absent.** Remove vanilla's +15% torpedo hit modifier and the 'kantai kessen' flavour. | `wiki/military/navy-strategy.md` |
| Aero-engines | Behind in 1936 ("技術的制約が残る可能性", technical constraints may remain). The **1937 Anglo-Japanese engine cooperation succeeds**, so it makes a good focus reward. | `wiki/military/naval-buildup-1937.md` |
| Radio, radar, precision instruments | **Behind.** Import-dependent; 40% of US productivity. Delay radar and decryption. | `wiki/economy/manufacturing-1937.md` |
| Machine tools | Behind on high-precision work (45%). Imports cover the gap in peacetime. Possible penalty to production efficiency growth. | same |
| Shipbuilding process | **Weak standardisation.** Repeat-hull builds get no speed-up. Possible dockyard output penalty or a slow line-change modifier. | same |
| Industry: steel, electrical, electrification, standards | **Ahead.** Concentrated industry, construction and electrification-type techs. 帝国工業規格 suggests a production-efficiency bonus. | same; `wiki/economy/energy-1937.md` |
| Motorisation | **Ahead** of historical Japan: 300,000 vehicles a year | `wiki/economy/manufacturing-1937.md` |
| Oil refining | Ahead (large modern refineries) | `wiki/economy/resource-strategy.md` |
| Land equipment | Undefined in the wiki. Keep at vanilla, and lower army experience. | `wiki/military/imperial-army.md` |

---

## 6. Buildup timeline, 1936–1940 (focus and event candidates)

| Date | Event | Source |
|---|---|---|
| 1935-12 to 1936 spring | Second London naval conference opens, then collapses completely | `wiki/history/1938-1940-european-war.md` |
| 1936 (no exact date) | Navy formally adopts aviation-first doctrine (航空主兵論) | `wiki/military/naval-aviation-1935.md` |
| 1936 (no exact date) | Simultaneous elections for both houses; minority coalition cabinet of 国民進歩党 and 立憲改進党. 帝国秩序維持例 enacted 1936–37. | `wiki/overview/worldline.md` |
| 1936 | Post-treaty building plans drawn up and funded in budgets. New hulls beyond treaty limits start in 1937. | `wiki/military/naval-buildup-1937.md` |
| 1936-06-01 | Formal Anglo-Japanese alliance negotiations open in London | `wiki/history/1938-1940-european-war.md` |
| 1936-11-20 | Treaty text agreed and initialled | same |
| 1936-12-31 | **All naval treaty limits expire** | `wiki/military/naval-buildup-1937.md` |
| 1937-01-22 | Alliance treaty signed and published. 1937-03-18 Japan ratifies; 1937-03-25 UK ratifies. | `wiki/history/1938-1940-european-war.md` |
| 1937 (FY budget) | **Conditional approval of warship construction bonds**: naval budget 12.8億円 (7.0 recurrent + 5.8 capital, including 3.5 for ships). Engine cooperation succeeds. Aircrew training expands. Escort carrier development starts. 防空戦艦 approved. | `wiki/military/naval-buildup-1937.md`, `wiki/military/naval-aviation-1935.md` |
| 1937-04-01 | **Anglo-Japanese alliance treaty in force.** Naval council becomes the alliance council. | `wiki/history/1938-1940-european-war.md` |
| 1937 (date undecided) | US Naval Expansion Act | same |
| 1937–38 | Survey Kuril and Ogasawara base sites; communications, weather stations and fuel depots | `wiki/military/containment-strategy.md` |
| 1938-03 | Anschluss leads to spring talks and **"欧州での戦争を見越した緊急整備"** (emergency programme in expectation of war in Europe). Completion target moved forward a year to end-1942. Extra budget and priorities set by summer. Civil shipbuilding and some public works delayed. | `wiki/military/containment-strategy.md` |
| 1938-06-14 / 1938-07-05 | Australia, then New Zealand, consent to Japanese use of their bases (Sydney, Brisbane, Darwin, Fremantle; Auckland, Wellington) | same |
| 1939 onward | Kuril and Ogasawara key bases phased into use | same |
| 1939-09 | Germany invades Poland. France declares war; **the UK and Japan stay out.** | `wiki/history/1938-1940-european-war.md` |
| 1939-10 to 1939-11 | Japan and the UK fail to agree on extra China Federation guard deployments | same |
| 1939-12 | Japan approves an aid package for Finland. The first shipment arrives in 1940-03. | same |
| 1940-03-31 | Kuril and Ogasawara key bases complete | `wiki/military/rearmament-progress-1937-1940.md` |
| 1940-09-10 / 1940-09-11 | Germany invades Belgium; the UK declares war the next day | `wiki/history/1938-1940-european-war.md` |
| 1940-09-25 / **1940-09-26** | Joint Anglo-Japanese approval of co-belligerency, then **Japan declares war on Germany**. Japan takes over Asia and Indian Ocean sea-lane defence; the handover is about 27% done by 1940-10-31. No troops are sent to Europe. | same; `wiki/military/rearmament-progress-1937-1940.md` |
| 1940-11-21 | UK agrees to plan a limited joint naval show of force answering the US loan to the Republic of China | `wiki/history/1938-1940-european-war.md` |
| 1940 | 17th general election is due; result undecided as of 1940-12-04 | same |

**Budget path** (`wiki/military/naval-buildup-1937.md`).
- Real naval budget index (1936 = 100): 130 in 1937, 155 in 1938, 180 in 1939, 200 in 1940.
- Nominal navy budget: 9.5, 12.8, 15.8, 19.0, 22.0億円 for 1936–40.
- Total defence: 15.0 → 29.5億円 over the same years. The navy reaches about 75% of defence spending by 1940.
- These are projections made before the Anschluss. The upward revision after it was never computed.

**Open items for the author.**
- Ship names and classes.
- Army division stations and equipment level.
- Army aircraft numbers.
- Laying-down year of each new ship.
- Which islands host the Kuril and Ogasawara bases.
- The 1938 supplementary budget.
- Mandate garrisons.
