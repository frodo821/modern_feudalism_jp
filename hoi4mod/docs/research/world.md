# Research brief: the world outside Japan, 1936-01-01 to 1940-12-04

Scope: how the HoI4 (v1.20) mod should set up non-Japanese countries on **1936-01-01**, and how the international situation develops up to **1940-12-04**, where the wiki stops.

Conventions:
- Paths are relative to `wiki/` unless they start with `geography/`.
- **wiki silent** means the wiki says nothing; the mod has to choose, preferably the historical default.
- **(proposal)** means the wiki marks the point as a draft (検討案) rather than settled canon.
- **(dice)** means the outcome was settled by a dice roll.
- The wiki's default rule (`overview/worldline.md`, 前提原則): the timeline branches only in Japan and the US. Anything not affected by those two branches follows history. Where the wiki is silent about a third country, the default is therefore historical, and the mod should mark it as an assumption.
- Sources for 1940: `chronology.md`, which has a per-event "史実どおり / 史実から変化" column, and `editorial/simulation-resume-1940-12-04.md`, which records the confirmed state on 1940-12-04. Note that the second file has uncommitted changes in the working tree.

---

## 1. East Asia on 1936-01-01

### 1.1 Japan's own territory (for reference)

| Area | Status on 1936-01-01 | Source |
|---|---|---|
| Home islands (incl. Hokkaido) | Japanese. The capital is **Kyoto**; Edo was never renamed Tokyo. | overview/worldline.md |
| Ryukyu | Japanese. Qing gave up its claim in a note attached to the 1889 Shimonoseki treaty. From **1890 it is the Shō house's lordship** (the Shō were made marquises), not a prefecture. Amami stays under Shimazu. | regions/ryukyu.md; geography/assignments/sovereignty.json (`terr_ryukyu`, `terr_amami`) |
| Taiwan + Penghu | Japanese since 1889. Governed as 帝国特別領, an imperial special territory under the Taiwan Governance Ordinance, with a civilian governor-general. Han armed resistance lasted until about 1891 (dice 47 vs 50, a narrow failure). No resistance is active in 1936. | regions/taiwan.md; sovereignty.json `terr_taiwan` |
| Kuril Islands (all) | Japanese since the **1875 Treaty of St Petersburg** (as historical). Ruled directly by the empire as 千島国. | regions/karafuto.md; geography/README.md |
| **Sakhalin, south and north** | **Not Japanese.** Japan gave up its claim in 1875 as historically, and there was no Russo-Japanese War, so no Karafuto. All of Sakhalin is Soviet. | regions/karafuto.md; sovereignty.json `terr_karafuto` (ends 1875); editorial/simulation-resume-1940-12-04.md ("朝鮮・南樺太を領有していない") |
| Bonin Islands | Japanese, ruled directly since 1876. Developed as a forward base from 1937. | sovereignty.json `terr_ogasawara` |
| South Seas Mandate (Marianas except Guam, Carolines, Marshalls, Palau) | Japanese League of Nations Class C mandate since 1920. | diplomacy/paris-peace-league.md; sovereignty.json `terr_nanyo` |
| **Not held:** Korea, Kwantung/Port Arthur/Dalian, the South Manchuria Railway, Qingdao, any Chinese concession | Japan has **no direct or exclusive territory or concession** on the mainland. It takes part through British-led ventures and as an investor. | diplomacy/china-concessions.md; military/imperial-army.md |
| Japanese troops on the mainland | **No garrison army and no Kwantung Army.** Small security detachments, jointly with the British, guard ports, rail junctions, warehouses and factories in Federation (聯合) territory. They have been there since the Northern Expedition of 1926–28. | military/imperial-army.md; diplomacy/interwar-china.md |

Hawaii, Midway, the Aleutians, the Philippines and Guam are American. There is no clause banning fortification of Pacific islands: the Washington conference broke up on that point (diplomacy/washington-conference.md).

### 1.2 Korea: **KOR**, the Korean Empire (大韓帝国)

- **Independent.** Qing recognised full independence at Shimonoseki in 1889. Japan is only the "guarantor" under a one-sided 1884 imperial rescript, 朝鮮国独立保障ノ詔. The rescript promises diplomatic measures and carries **no military obligation**. Japan has no treaty of alliance with Korea and Korea is **not a protectorate**. Japanese troops left Seoul during the 1890s. There are **no Japanese troops or bases** in Korea in 1936. (diplomacy/korea-1889-1926.md, korea-independence-guarantee-1884.md, military/imperial-army.md)
- **Name:** Gojong took the title of emperor in 1897 and renamed the country 大韓帝国 (Korean Empire).
- **Government:** constitutional monarchy, with a written constitution, a cabinet responsible for government, a parliament and a free press. The constitution's details are a proposal. HoI4 suggestion: **democratic** (constitutional monarchy) or non-aligned with a parliamentary national spirit.
- **Monarchs:**
  - Gojong reigned until he died in 1919.
  - Sunjong reigned 1919–1926.
  - Then **a son of Prince Ui (義親王)** took the throne in 1926. Japan openly pushed that choice, which caused a period of anti-Japanese feeling in the late 1920s; relations were repaired within a few years.
  - The 1936 emperor's personal name and age, any regency, and the prime minister are **wiki silent**.
- **Foreign relations:**
  - Close trade ties with Japan: rice, coal and iron ore exports. British and other capital built Korea's railways and mines.
  - In the late 1890s Japan and Russia agreed that neither would occupy Korea (the agreement's name and year are a proposal).
  - Relations with the USSR and China after 1926: **wiki silent**.
  - Korea's League membership: **wiki silent**.
- **Events 1936–1940:** none recorded (wiki silent).
- HoI4: KOR starts as an independent country owning the whole peninsula. Suggested opinion modifiers: good relations with JAP, neutral towards SOV.

### 1.3 Russian Far East, Mongolia, Xinjiang, Tibet

- **USSR (SOV)** controls the whole Russian Far East, including **Vladivostok and all of Sakhalin**. The revolution and Bolshevik victory happened as in history.
  - The Siberian Intervention of 1918–20 was a single division at Vladivostok, with no occupation of northern Sakhalin.
  - Russia **never obtained the Chinese Eastern Railway, Port Arthur or Dalian**; it built the Amur line instead. **No Soviet railway zone exists in Manchuria**, and Harbin was never a Russian sphere.
  - Japan recognised the USSR at a date that is a proposal; the 1925 date appears only in historical comparisons.
  - Sources: diplomacy/japan-russia-relations.md, soviet-recognition.md, events/siberian-intervention.md, diplomacy/china-concessions.md.
- **No Soviet–Japanese border war.** With no Manchukuo there is no shared border. Lake Khasan and Khalkhin Gol do not happen (events/winter-war.md, military/rearmament-progress-1937-1940.md). Neutrality pact: wiki silent.
- **Mongolia (MON):** the USSR backs "Xinjiang, Mongolia and the Chinese communists" (diplomacy/chinese-warlords.md, interwar-china.md). Mongolia's actual status is **wiki silent**. Suggested default: the historical Mongolian People's Republic as a Soviet satellite. Tannu Tuva: wiki silent; default historical.
- **Xinjiang (SIK):** an independent provincial regime under Yang Zengxin, as listed for 1912–1930 (1–30k troops), affected by the Russian Revolution after 1917. The 1936 leader and any Soviet control are **wiki silent**.
- **Tibet (TIB):** **wiki silent**. Keep the vanilla setup.
- **Inner Mongolia, Chahar, Suiyuan, Rehe:** **wiki silent**. There is no Japanese Kwantung Army, so there is **no Mengjiang (MEN)**. Suggested default: these areas belong to whichever neighbouring warlord is closest, or to the Federation.

### 1.4 China

The basic picture (diplomacy/china-federation.md, chinese-warlords.md, interwar-china.md, republic-of-china-canton.md):
- None of the following ever existed: Yuan Shikai's career, the Beiyang Army, the Zhili and Anhui cliques, the Nanjing Nationalist government, the Manchurian Incident, Manchukuo, the Marco Polo Bridge Incident, a Sino-Japanese War.
- Since **1928**, two rival "Chinas" have faced each other in a *de facto* ceasefire without any settlement.
- In 1930 the wiki counts four kinds of authority: the Federation, the Canton ROC, warlords belonging to neither, and quasi-sovereign foreign-run zones.
- The CCP holds **no territory and has no independent Red Army**.

| Entity | Suggested tag | Capital / core | Provinces held on 1936-01-01 | Government and ideology (HoI4 suggestion) | Leader | Backers | Source |
|---|---|---|---|---|---|---|---|
| **中国諸省聯合 (Federation of Chinese Provinces)**. Called "China" abroad. The country name is left open on purpose and there is no head of state. | **CHI**, because this is the China recognised internationally: Japan and the UK have recognised it since 1912. | Political centre **Beijing**. Real weight sits in **Jiangsu (Nanjing/Shanghai)**. Military core **Wuhan**. | Zhili/Hebei (Beijing, Tianjin), Jiangsu, Hubei, Zhejiang, Anhui ("華北・長江中下流域"). **Shandong:** a "山東政府" (Shandong government) signed the Qingdao agreement alongside the Federation; full membership is not stated (treat as member or subject). **Henan:** the Hubei clique holds "parts of southern Henan" in some readings; otherwise wiki silent. | **Provisional collective leadership** since 1928, run by the military council, the finance committee and the Beijing central bodies. Claims continuity of the Qing state, stresses provincial autonomy and honours foreign treaties and debts. Suppresses labour unrest and the CCP. Suggest non-aligned (conservative oligarchy) with strong decentralising and low-legitimacy spirits; member provinces keep their own armies. | **No supreme leader** ("a political community with no common leader"). Founder Zhang Jian died 1926; strongman Li Yuanhong died **1928-06-03** in a fire at his Wuchang residence. Names of the 1930s leaders: **wiki silent**. The wiki's rule is to use a real historical figure where one fits, otherwise a fictional one. | **Japan + UK:** loans, advisers, Yangtze transport, guards at key points | china-federation.md; china-1937-1940.md |
| **中華民国 (Republic of China), Canton** | New tag (e.g. `ROC`). PRC is not suitable. | **Guangzhou** | Guangdong, Guangxi (the New Guangxi clique of Li Zongren and Bai Chongxi is a "quasi-member" keeping its own army and finances), **most of Hunan**, **Jiangxi** (changed sides in 1928, dice) | A coalition of the KMT and regional warlords. Aims: republican revolution, national unity, revision of the unequal treaties. Suggest non-aligned / authoritarian nationalist with strong faction spirits. | **Chiang Kai-shek**, military leader with a "shaky" position. Factions: Wang Jingwei (KMT left), Hu Hanmin (KMT right), Li Zongren and Bai Chongxi (Guangxi), Tang Shengzhi (Hunan), Chen Jitang (Guangdong). | **US:** private credit and diplomacy. **Germany:** advisers and equipment, which continue past 1938. **USSR:** advisers and party organisation. Pro-German and pro-Soviet factions clashed in the mid-1930s, but aid from both continued (dice). | republic-of-china-canton.md |
| **CCP** | No starting tag | none | Underground networks in Shanghai, Wuhan, Tianjin and Beijing (Federation territory); active in Guangzhou and Hunan. 50–100k members. | The First United Front with the KMT **ended in 1927**, without a Shanghai massacre. Mao is an important peasant leader but not party leader. | Chen Duxiu and Zhou Enlai are named | USSR | republic-of-china-canton.md |
| **Fengtian clique** | Reuse **MAN** with a new name, or a new tag | Mukden | **Fengtian province only.** It failed to unite the Three Eastern Provinces (dice). | Independent military regime, not a Federation member. Its older generation includes Qing loyalists. | Whether Zhang Zuolin rose to power is "uncertain"; the 1936 leader is **wiki silent**. | Secondary Anglo-Japanese ties. The British-financed railway Shanhaiguan–Yingkou–Mukden–Tieling runs through it. In the mid-1930s, contacts between Puyi's aides and this clique came to light; no restoration followed (dice). | chinese-warlords.md; people/puyi.md |
| Jilin and Heilongjiang warlords | One or two new minor tags | Jilin / Qiqihar | Jilin; Heilongjiang (a separate local warlord in each) | Local and **not pro-Russian** | **wiki silent** | none named | chinese-warlords.md (n7) |
| Shanxi clique | **SHX** | Taiyuan | Shanxi | Provincial autonomy and industrial development; not a Federation member | Yan Xishan | none fixed | chinese-warlords.md |
| Yunnan clique | **YUN** | Kunming | Yunnan; part of Guizhou in the 1920s | Independent "federalist" third force; refuses any share of Qing debt | Tang Jiyao, later Long Yun ("候補", a candidate) | **France** (Indochina railway and mines) | chinese-warlords.md |
| Guizhou clique | Minor tag or fold into YUN | Guiyang | Guizhou | "Independent, leaning to Yunnan" | 1936 leader silent | France (secondary) | chinese-warlords.md |
| Old Guangxi clique (Lu Rongting) | Suggest **no tag** | none | In 1925 it was "neutral, leaning to the Federation". By 1930 the wiki counts Guangxi as ROC territory. Its 1936 status is **wiki silent**. | none | none | France backed both Yunnan **and Guangxi** in 1912–30 | chinese-warlords.md |
| Sichuan cliques | One new tag (e.g. `SIC`) or several | Chengdu / Chongqing | Sichuan, still divided and fighting internally in 1930 | Against central rule, republican; deals with foreign powers one by one | Liu Xiang and Liu Wenhui | US investment is possible | chinese-warlords.md |
| Ma cliques | **XSM** | Lanzhou / Xining | Gansu, Qinghai, Ningxia | Mix of Qing loyalists and local autonomists | Ma Anliang and Ma Qi (1910s figures); 1936 leader silent | none | chinese-warlords.md |
| Shaanxi clique | Minor tag or fold into XSM | Xi'an | Shaanxi | Local new-army officers | silent | none | chinese-warlords.md |
| Fujian | Suggest the ROC as owner or a neutral minor | Fuzhou | Fujian | "Neutral to ROC-leaning", internally divided (proposal) | silent | none | events/northern-expedition.md |
| Xinjiang / Tibet / Mongolia | SIK / TIB / MON | — | see §1.3 | — | — | — | — |

**Front line:** the Federation and ROC meet on the border of northern Hunan with Hubei and Jiangxi. In autumn 1939 the ROC's limited offensive advances there (see §3).

**Puyi:** never abdicated.
- He fled to Vladivostok in 1912 and lived under the Russian Empire's protection.
- In **1918** he moved to **Japan**, on condition of no political activity; the Federation was informed and agreed. He calls himself emperor but has no political power.
- Japan does not recognise him as emperor. In the mid-1930s Japan restricted his entourage after the contacts with the Fengtian clique came to light.
- HoI4: Puyi is not a country leader. At most he is the subject of a flavour or decision event in Japan. **No Manchukuo.**
- Sources: people/puyi.md, events/siberian-intervention.md.

### 1.5 Concessions and foreign-run zones

The data is in geography/assignments/{sovereignty,legal_status,administration_foreign}.json and geography/entities/foreign.json. In every case China keeps formal sovereignty (`foreign_china`); only administration is foreign. Around 1930 these zones became *quasi-states*: they run their own police, taxes, courts and debt (diplomacy/interwar-china.md "外国施政地域の準国家化").

| Zone | Administrator | Legal status | Notes |
|---|---|---|---|
| Shanghai International Settlement | Shanghai Municipal Council | concession | Effectively an internationally run city |
| Shanghai French Concession | France | concession | — |
| Tianjin: British, French, **Italian, Austro-Hungarian** concessions | UK / FR / IT / A-H | concession | Italian and Austro-Hungarian concessions exist (dice) and **were not seized in WWI**; their post-war fate is undecided. **No Japanese, Russian, Belgian or German concession at Tianjin** (dice). interwar-china.md lists "Japan" among the Tianjin powers, which conflicts; the dice result is newer. |
| Hankou: British, French, **German** concessions | UK / FR / DE | concession | The German concession exists and was not seized in WWI (dice). It was **never recovered by the ROC**, because the Northern Expedition never reached Wuhan. |
| Jiujiang | UK | — | Protection agreement with the Federation (proposal). There is no geometry for it in the data. |
| Guangzhou Shamian Island | UK / FR | concession | Tense with the ROC |
| Xiamen Gulangyu | Gulangyu Municipal Council | concession | — |
| Beijing Legation Quarter | Legations jointly, with guards | legation quarter | — |
| **Weihaiwei** (Liugong Island and the harbour, from 1889) | UK | port_zone, **not a lease** | It stays British (author decision #18) and was **not returned in 1930** as it was historically. |
| **Qingdao** (urban area, from 1912) | **Qingdao Administrative Commission**, British-led (British consul, Shandong government, port company, foreign residents, Chinese merchants) | special_zone | **No German lease ever existed** (no Kiautschou). Developed as a commercial port with British-led Anglo-Japanese capital. The Qingdao–Jinan railway is run by an Anglo-Japanese company. No fortress, no siege of 1914, no Shandong Question. (regions/qingdao.md) |
| Hong Kong (incl. New Territories) | UK | — | Not in the geography data, so presumably historical. Japan's fleet may use it under the joint base-use arrangement from 1938–39. |
| Guangzhouwan | FR (historical) | — | **wiki silent** apart from the historical comparison table. Default historical. |
| Macau | Portugal | — | **wiki silent**. Default historical. |
| Port Arthur / Dalian (Kwantung) | Chinese; **no foreign lease** | — | Returned to Qing after the 1889 war (proposal). Russia never leased them (author decision #16). |

HoI4 suggestion: Shanghai, Tianjin and Hankou should **not** become separate country tags. Represent them with state modifiers or small British-controlled enclaves only if gameplay needs it. Weihaiwei and Hong Kong can be British-owned or British-controlled provinces.

---

## 2. Great powers on 1936-01-01

| Country | Setup on 1936-01-01 | Source |
|---|---|---|
| **UK (ENG)** | Democratic. **Prime minister and party: wiki silent** (the only government named is MacDonald's 1931 National Government). **No Anglo-German Naval Agreement of 1935.** Linked to Japan through a yen–sterling bloc (1931–32) and the 1930/32 maritime defence agreement. From 1937 the UK treats the **US as its main strategic rival** and gives Germany room in central Europe. | events/nazi-germany-1933.md; events/europe-1937-1939.md; history/1930-1937-thirties.md |
| **USA (USA)** | Democratic, **FDR**, inaugurated 1933-03-04, re-elected 1936. **No Civil War**, so states' rights are stronger and **slavery is still legal in the Deep South in 1937**. **Never joined the League** (the Senate rejected the 1919 treaty). Isolationist, focused on the Western Hemisphere and the Pacific. Its 1935 Neutrality Act embargoes arms to both sides, and oil sales to Italy continued. **Hostile to the Anglo-Japanese bloc:** war plans Orange and Red are both in force. Backs the Canton ROC with money and diplomacy and pushes the Open Door; there is no Nine-Power Treaty. Fleet on 1937-01-01: **16 battleships / 7 carriers** (UK 14/7, Japan 9/6). Holds the Philippines and Guam with **freedom to fortify**. | events/american-civil-war-avoided.md; diplomacy/us-politics-1937-1940.md; diplomacy/paris-peace-league.md; chronology.md |
| **Germany (GER)** | **Nazi, as historical**: Hitler chancellor 1933-01-30; Germany left the League (notice given October 1933). Relations with the US were warm in 1933–35 and cooled after the Rhineland. **No rapprochement with Japan** (no Anti-Comintern Pact with Japan); the two compete economically in China. **Backs the Canton ROC** with advisers and arms and **keeps doing so after 1938**. | events/nazi-germany-1933.md; diplomacy/us-germany-relations.md |
| **France (FRA)** | Democratic. Wants to deter Germany and keep its eastern alliances; worried about how far the UK will commit. Backs the Yunnan and Guangxi cliques. **Leaders: wiki silent.** | events/europe-1937-1939.md; chinese-warlords.md |
| **Italy (ITA)** | Fascist. **The Ethiopian war is under way**: invaded October 1935, annexation declared May 1936. Japan joined League sanctions but **blocked a naval blockade**; the UK dropped it. Sanctions were lifted around July 1936. Japan and the UK **never recognise the annexation** (historically Japan did recognise it), and Haile Selassie goes into exile in the UK. | events/second-italo-ethiopian-war.md; chronology.md |
| **USSR (SOV)** | Communist. A League member (and **not expelled** in December 1939). The US recognised it in November 1933. Holds the whole Far East including all of Sakhalin. Aids the Canton ROC; has influence in Xinjiang and Mongolia. | diplomacy/paris-peace-league.md; events/nazi-germany-1933.md |
| **Dominions** | Australia, New Zealand and Canada consented to the 1932 protocol in 1933–34. **Australia** (1937-09-15) and **New Zealand** (1937-10-20) acceded to Articles 1–2 of the 1937 alliance treaty, for the Pacific and Indian Oceans only. **Canada, South Africa and Ireland did not accede.** | chronology.md; diplomacy/anglo-japanese-alliance-1937.md |
| Others: Belgium, Netherlands, Poland, Czechoslovakia, Finland, Spain, Portugal, Siam, Netherlands Indies, French Indochina | No divergence stated, so historical by default. **Spanish Civil War: wiki silent** ("scale of Italian intervention in Spain" is listed as undecided, which implies the war happens). | events/europe-1937-1939.md |

**League of Nations on 1936-01-01:** Japan is a member with a permanent Council seat. The UK, France, Italy and the USSR are members (Italy announces withdrawal in December 1937). Germany has left. The **US was never a member** (paris-peace-league.md).

**Agreements in force on 1936-01-01** (diplomacy/anglo-japanese-maritime-defense-agreement.md, anglo-japanese-alliance-1937.md, history/1930-1937-thirties.md):
- **Anglo-Japanese Maritime Commerce Defence Agreement**, signed and in force **1930-04-21**.
  - Protects ships by flag, with no geographic limit.
  - No general duty to join a war.
  - Ends on one year's notice.
- **First Additional Protocol** (autumn–winter 1932): a "limited maritime commerce defence alliance".
  - Joint defence is owed even if only one party's merchant ships are attacked, or if a party faces a lawful blockade.
  - Nothing is owed if the party started a war of aggression itself.
  - Covers shared bases and supply, and sets up an Anglo-Japanese Naval Council without command powers.
- **Second Additional Protocol** (end of 1934): consultation before any League military sanctions or blockade of third countries.
- **London Naval Treaty (1930)**: total tonnage ratio **US 100 : UK 85 : Japan 65**. The US counted the Japanese and British navies together.
- **Second London Naval Conference**: opened December 1935, so it is in session on 1936-01-01. It collapses in spring 1936.

**HoI4 starting relations (suggested):**
- JAP–ENG: in one faction, or at least a defensive pact that becomes a full alliance on 1937-04-01.
- USA vs JAP/ENG: rival / negative opinion (each side's planning names the other as the likely enemy).
- USA–GER: cool after March 1936.
- GER–JAP: neutral to negative, economic competition.
- FRA: friendly to ENG but **outside** the Anglo-Japanese bloc.
- SOV: hostile to the Anglo-Japanese order in China, otherwise neutral.

---

## 3. International timeline, 1936-01-01 to 1940-12-04

Dates are exact where the wiki gives them. "HoI4 divergence" means what differs from vanilla scripted history or typical AI behaviour. Main sources: `chronology.md`, `history/1938-1940-european-war.md`, and the event articles cited.

| Date | Event | HoI4 divergence / note |
|---|---|---|
| Early 1936 | At the Second London Conference the US demands parity with **Japan and the UK combined** (second-london-conference.md) | — |
| **March 1936** (day not given; historically 7 March) | Germany remilitarises the Rhineland. The UK and France only protest. **The US refuses to accept it**: the US–German rapprochement stops and the US moves further into isolation | Vanilla event fine; add US–German opinion penalty |
| Spring 1936 | The Second London Conference **collapses completely**; even a partial deal on qualitative limits fails. Japan and the UK begin preliminary talks on widening their alliance | No Second London Treaty |
| 1936 (spring–summer) | The US studies a fleet able to fight major operations in both oceans at once | — |
| 1936 | Japanese and British navies formally adopt the doctrine that air power is the main striking arm. The UK cancels its new battleship programme | (naval content for another brief) |
| May 1936 | Italy annexes Ethiopia (as historical) | — |
| **1936-06-01** | Formal Anglo-Japanese alliance talks open in London | — |
| ~July 1936 | Sanctions on Italy lifted. Japan and the UK do not recognise the annexation; Haile Selassie goes into exile in the UK | Japan must not recognise the annexation |
| Autumn 1936 | Rome–Berlin Axis formed (as historical) | Vanilla Axis faction OK **without Japan** |
| Spanish Civil War (from July 1936?) | **wiki silent** | Default historical (assumption) |
| **1936-11-20** | Alliance treaty initialled | — |
| **1936-12-31** | **All naval arms limits expire** | — |
| 1937 | US **Naval Expansion Act of 1937**, i.e. two-ocean navy legislation (historically 1940); exact date not given | Move the US two-ocean navy focus/event to 1937 |
| **1937-01-22** | **Anglo-Japanese Alliance Treaty signed** in London; Japan ratifies 3-18, UK 3-25 | — |
| **1937-04-01** | Ratifications exchanged; the **alliance treaty takes effect** at once. The naval council becomes the Alliance Council | Full Anglo-Japanese alliance from here |
| May–June 1937 | Imperial Conference: Japan and the UK explain the treaty to the Dominions | — |
| 1937 (all year) | **No Sino-Japanese War.** No Marco Polo Bridge | Remove the whole vanilla China war |
| **1937-09-15 / 1937-10-20** | Australia and New Zealand accede to Articles 1–2 | — |
| November 1937 | Hossbach conference (as historical) | — |
| December 1937 | Italy announces it will leave the League (as historical) | — |
| 1937–38 | Germany keeps and strengthens military aid to the Canton ROC (historically recalled in 1938) | — |
| **March 1938** (day not given; historically 12–13 March) | **Anschluss.** The UK protests only; Italy accepts it. Japan and the UK adopt "emergency build-up" and bring their target forward a year, to end-1942 | Vanilla Anschluss OK |
| **1938-06-14 / 1938-07-05** | Australia and New Zealand let the Japanese fleet use their bases (Sydney, Brisbane, Auckland, Wellington, etc.) | — |
| 1938 (autumn) | **Czechoslovakia: Sudetenland ceded through British mediation, "as historical".** Whether a Munich conference is named, and who attends, is undecided | Vanilla Munich OK; the participants may need adjusting |
| October 1938 | Germany demands Danzig and a road and rail route across the corridor | — |
| **March 1939** | Germany occupies the Czech lands. The UK distrusts Germany more and rearms faster but **does not go to war** | Vanilla OK |
| 1939 (spring) | **The UK gives no guarantee to Poland.** It warns Germany in advance that it will go to war only if Germany invades **Belgium or the Netherlands** | **Block the vanilla British guarantee to Poland**; script British guarantees for BEL and HOL |
| July–August 1939 | The US refuses extra official credit and arms help for the ROC (dice) | — |
| **August 1939** | **Molotov–Ribbentrop Pact with a secret protocol partitioning Poland.** Its scope beyond Poland (the Baltic states, Bessarabia) is undecided | Vanilla MR pact OK; the spheres are an open question |
| **September 1939** (month only; historical dates are placeholders) | **Germany invades Poland**, and Poland is partitioned by Germany and the USSR. **France alone declares war**, mobilises and takes limited action in the west. **The UK stays out, armed and neutral**, and so does Japan | France must be at war **without** the UK; France and the UK cannot share a faction in a way that drags the UK in |
| September–October 1939 | **China:** the ROC's limited offensive from northern Hunan towards Hubei and Jiangxi advances locally (dice 94 and 70). The **1928 ceasefire collapses**. No fall of Wuhan | ROC–Federation war, limited |
| October–November 1939 | Japan and the UK **fail to agree on sending extra guards** to the Federation (dice 32 vs 55). Existing guards stay. No US escorts, no clash with the US | Japan and the UK must **not** join the China war |
| Autumn 1939 | Germany explicitly promises the USSR it will not intervene over Finland | — |
| **1939-11-30** | **USSR invades Finland: the Winter War begins** (as historical) | — |
| December 1939 | The League **does not expel** the USSR. **Japan approves official funding and arms aid to Finland**; the US gives none. France plans a Nordic expedition and the UK joins the planning while still neutral | Japan sends aid to Finland (lend-lease or volunteers style); the US sends none |
| End of 1939 | France and Germany at war; the UK armed but neutral; limited war in China; the Winter War continues | — |
| January–February 1940 | Nordic transit agreed for Japanese aid. Norway and Sweden **refuse transit to French and British troops** | — |
| March 1940 | Japan's first aid shipment to Finland arrives. **No Moscow peace; the Winter War goes on.** Germany does not push ahead with plans to occupy Scandinavia | **Suppress the vanilla Winter War peace in March 1940** |
| **1940-04-09** | **No German invasion of Denmark or Norway** | Suppress Weserübung |
| **1940-05-10** | **No western offensive.** France does not surrender | Suppress Fall Gelb / Fall of France |
| May – first half of June 1940 | Germany sounds out France on a preliminary peace, with no new claims on France but keeping Poland. Talks **break down** over restoring Poland and a 60-day truce | Optional event chain |
| June 1940 | First major Soviet breakthrough in Finland; Finland refuses to negotiate. The Republicans nominate **Dewey** with **Vandenberg** as running mate | — |
| Late June 1940 | Germany approves its western offensive plan with the main thrust through **central Belgium**, not the Ardennes | — |
| July 1940 | The Democrats nominate **FDR** for a third term, with **Wallace**. Norway allows transit to French and British troops on conditions; Sweden refuses | — |
| August 1940 | Petsamo (Liinahamari) under Soviet occupation. Finland and the USSR agree to preliminary talks. German preparations for the western offensive are complete by the end of August | — |
| **1940-09-10** | **Germany invades Belgium only**, not the Netherlands or Luxembourg. Belgium asks Britain and France for help the same day | War trigger |
| **1940-09-11** | **The UK declares war on Germany** and begins a naval blockade | The UK's war starts here, not in 1939 |
| **1940-09-12** | **Australia** joins the war. France decides to advance into central Belgium. The UK sends a first army corps (2 divisions) | — |
| 1940-09-12 to 14 | **New Zealand and Ireland stay non-belligerent**. NZ refuses British pressure, causing a constitutional clash | NZL is not at war on 1940-12-04 |
| **1940-09-18 / 1940-09-20** | **Canada** (9-18) and **South Africa** (9-20) join the war through their own procedures | Dominions join individually, not automatically |
| 1940-09-22 to 24; 10-01 to 03 | German breakthrough attempts in central Belgium **fail** | — |
| **1940-09-25** | Japan and the UK **jointly approve** Japanese entry under the alliance treaty, with Japan's cabinet and Diet approval. Not automatic | — |
| **1940-09-26** | **Japan declares war on Germany.** Japan takes over sea-lane defence in Asia and the Indian Ocean and keeps deterring the US in the Pacific. **No Japanese army sent to Europe; no war with the US or USSR** | Replaces the Tripartite Pact (historically 9-27) |
| October 1940 | The main German thrust shifts to the **Belgian Ardennes and the Meuse at Dinant**. Third Soviet breakthrough in Finland. French strategic reserve assembled by 10-20 | — |
| **1940-11-05** | **US election:** FDR and Wallace beat **Dewey and Vandenberg**, 326–205 electoral votes. **House: R 217, D 214, Progressive 3, American Labor 1, no majority.** Senate: D 63, R 32, Independent 1 | Replace the vanilla election event; no Willkie |
| 1940-11-06 to 18 | US sounds out a **$25M civilian credit for the Canton ROC**. The ROC asks for changes; the work splits into separate negotiations with each province and supplier | — |
| **1940-11-11** | German offensive through the Ardennes towards Dinant begins. Germans reach the east bank of the Meuse on **11-20** | — |
| **1940-11-18 / 11-20** | Finland and the USSR agree a **14-day provisional ceasefire**; it takes effect on 11-20 | — |
| **1940-11-21** | The UK agrees to joint planning of a **limited naval demonstration** (no contact, boarding or blockade) over the US loan. The UK refuses special Hong Kong help for the loan | — |
| **1940-11-21 to 23** | **First Meuse crossing fails** | Historically the crossing succeeded on 13 May 1940 |
| **1940-11-28 to 30** | **Second Meuse crossing fails**. No German bridgehead | — |
| **1940-12-01** | Germany **halts its large-scale offensive** and switches to winter defence. The USSR accepts Finland's reduced proposal as the basis for talks | — |
| **1940-12-03 / 1940-12-04** | Winter War ceasefire **extended without a gap to the end of 12-18**. Map and text drafting finished; no treaty signed | — |

**State on 1940-12-04** (editorial/simulation-resume-1940-12-04.md):
- **At war:**
  - Germany against France (since 1939), Belgium, the UK, Australia, Canada, South Africa and Japan.
  - Federation against ROC, in a limited war since autumn 1939.
  - USSR against Finland, under ceasefire.
- **Not at war:** the US, Italy, the Netherlands, Luxembourg, Denmark, Norway, Sweden, New Zealand, Ireland.
- **Not settled:** whether Italy enters the war, Soviet moves on the Baltics and Bessarabia, and how Japan handles German advisers in ROC China. The wiki treats these as **not automatically historical**.
- **Frozen/pending:** the US loan has paid out $0. The Anglo-Japanese demonstration plan is 31 of 76 work points done and nothing has sailed. The US has not been notified.

---

## 4. HoI4 scripting implications

### 4.1 Remove or disable (they contradict the wiki)

| Vanilla content | Why | Action |
|---|---|---|
| **Manchukuo (MAN)** as a Japanese puppet; Japan owning Kwantung | No Manchurian Incident and no Kwantung lease | Give the Manchurian states to the Fengtian, Jilin and Heilongjiang tags. Drop Japan's subject relationships |
| **Mengjiang (MEN)** and Japanese-backed Inner Mongolia | No Kwantung Army | Disable the tag and its release |
| **Korea owned by Japan** | Korea is independent | Make KOR an independent Korean Empire owning the whole peninsula |
| **Karafuto (south Sakhalin) owned by Japan** | Sakhalin is Soviet | Give it to SOV |
| **Marco Polo Bridge / Sino-Japanese War** (Japanese focus tree, CHI war events) | No war between Japan and China | Remove. Add `has_war_with` guards so the AI never declares war |
| **China's United Front with the CCP; the Xi'an Incident; CCP and PRC focuses** | No Nationalist-communist civil war over territory; the First United Front already ended in 1927; the CCP has no territory | Disable the PRC tag at start (leave it releasable, flavour only) |
| **CHI = Nationalist China of Chiang in Nanjing** | CHI here is the Federation, with no leader, run from Beijing, Nanjing and Wuhan | Rewrite CHI history, leaders and focus tree. Create a new ROC tag for Canton |
| Warlord cliques joining a United Front / national reunification | Different alignments: Guangxi under the ROC, Yunnan backed by France, Shanxi independent | Redo the cliques' starting subject and alignment |
| **Wang Jingwei's Reorganized Government (Nanjing, 1940)** | Does not happen; Nanjing is a Federation core city | Disable |
| **Anti-Comintern Pact including Japan; Tripartite Pact; Japan joining the Axis** | Japan is allied to the UK and fights Germany | Remove Japan from all Axis content. The Rome–Berlin Axis may still form in autumn 1936 |
| **Soviet–Japanese border conflicts** (Lake Khasan, Khalkhin Gol border-war decisions) | No shared border | Disable |
| **British guarantee of Poland**; Allied entry over Poland | The UK refuses to guarantee Poland | Block it. Script British guarantees for **Belgium and the Netherlands** instead |
| **France and UK in one faction from the start** | France fights alone from 1939; the UK joins only in September 1940 | Keep FRA out of the UK–Japan faction (FRA could lead its own faction, or have no faction plus an alliance with Poland). In September 1940, link FRA, BEL and ENG through co-belligerence or a merged faction |
| **Weserübung** (Denmark and Norway) | Does not happen | Suppress the event/focus, or give AI strategy weights against it |
| **Fall Gelb, Fall of France, Vichy, Dunkirk; invasion of the Netherlands and Luxembourg** | The 1940 western offensive starts **1940-09-10**, hits Belgium only, and fails at the Meuse | Script Germany's war on Belgium for 1940-09-10. France must not capitulate before 12-04 (or must be heavily favoured) |
| **Winter War peace in March 1940 (Moscow Treaty)** | War lasts until a ceasefire on 1940-11-20 | Disable the vanilla peace; script a ceasefire/peace event with the terms in §3 |
| **Japan's Army–Navy rivalry and militarist drift** (2-26 Incident, cabinet politics mechanic) | The emperor has no independent command authority; **the 2-26 Incident does not happen**; the cabinet controls the military (politics/politics-1930s-currents.md) | Covered in the Japan brief; mentioned here because it interacts with Axis content |
| **US Lend-Lease, destroyers-for-bases, aid to the UK and France; Willkie in 1940** | The US is a rival of the UK–Japan bloc, gives no aid to Finland, and FDR beats **Dewey** | Rewrite the US focus tree and election events. Block Lend-Lease to ENG, JAP and FRA (wiki silent on France) |
| **US oil and steel embargo on Japan; Japan's southern expansion (Dutch East Indies, French Indochina)** | Not in the wiki; Japan buys oil from the Dutch East Indies, the US and the USSR | Disable |
| **1935 Anglo-German Naval Agreement** (if modelled) | Never signed | Germany is not tied to a 35% navy |
| **Weihaiwei returned to China (1930)** | Stays British | Keep it as a British port zone |
| **German Kiautschou** (if any mod content) | Never leased | none |

### 4.2 Keep, with adjustments

- **Rhineland** (March 1936): add US opinion penalty toward Germany.
- **Ethiopian war:** add events where Japan and the UK refuse to recognise the annexation.
- **Rome–Berlin Axis** (autumn 1936).
- **Anschluss** (March 1938), **Sudetenland compromise** (1938) and **occupation of the Czech lands** (March 1939). These are historical, but the Sudetenland compromise is mediated by the UK and its exact form is undecided.
- **Molotov–Ribbentrop with the Poland partition** (August 1939). The Baltic and Bessarabia spheres are undecided, so a mod setting must be chosen.
- **Invasion of Poland** (September 1939): war goal Germany vs Poland. **France joins through its own alliance with Poland; the UK does not.**
- **Winter War** start (1939-11-30), with Japanese aid to Finland and no League expulsion of the USSR.
- **Second Italo-Ethiopian War** (already running on 1936-01-01).

### 4.3 New scripted content needed

1. **Anglo-Japanese alliance chain:**
   - 1936-06-01 talks open.
   - 11-20 treaty initialled.
   - **1937-01-22** treaty signed.
   - **1937-04-01** alliance takes effect (faction or upgraded defensive pact).
   - Australia and New Zealand accede in 1937 (Pacific and Indian Ocean scope only); Canada and South Africa stay outside.
   - Joint war needs **prior agreement by both** (Art. 3), so Japan's war entry is a two-step event: 9-25 joint approval, then 9-26 declaration. The alliance gives no automatic help for China (the Federation is not a party).
2. **Naval treaty collapse:** spring 1936 conference failure → limits expire **1936-12-31** → US two-ocean act in 1937 → Japanese and British "emergency build-up" after the Anschluss in 1938.
3. **Canton ROC vs Federation:**
   - Ceasefire state from 1928.
   - Rebuilding programmes from 1937 to 1940 (wiki has quarterly progress tables in diplomacy/china-1937-1940.md).
   - **Autumn 1939 limited ROC offensive** and the end of the ceasefire.
   - Failed Anglo-Japanese extra deployment (October–November 1939).
   - US credit offer of November 1940, with a possible limited Anglo-Japanese naval demonstration.
   - Germany and the USSR supply the ROC; the US supplies money only.
4. **German–French war and failed western offensive:**
   - France at war alone from 1939.
   - German–French peace feelers May–June 1940.
   - Belgium invaded **1940-09-10**; **UK declares war 1940-09-11**; Dominions join on their own dates (AST 9-12, CAN 9-18, SAF 9-20; NZL and IRE stay out).
   - Meuse crossings fail (11-21 to 23 and 11-28 to 30); offensive halted **1940-12-01**.
   - AI and battle-plan steering, or decisive scripting, will be needed so Germany does not overrun France or the Low Countries.
5. **Winter War with no March peace:**
   - Petsamo taken by the USSR in August 1940.
   - **Provisional ceasefire 1940-11-20, extended 12-04 to 12-18.**
   - Draft terms: Finland keeps Viipuri; four Gulf islands ceded; a 10-year island base with up to 2,000 troops instead of Hanko; compensating territory around Repola and Porajärvi; Petsamo returned within 30 days; no reparations.
6. **US politics:**
   - FDR's third term against **Dewey and Vandenberg**, 1940-11-05.
   - **Hung House** (R 217 / D 214 / Progressive 3 / American Labor 1).
   - Isolationist but hostile to the UK–Japan bloc. No formal US–German alliance (proposals refused 1937; the Democratic 1940 platform rules out joint military planning with Germany).
7. **Japanese aid to Finland** (approved December 1939, first shipment by March 1940).

### 4.4 Gaps where the mod must decide (wiki silent)

- UK prime minister 1936–40 (and whether Churchill takes office in 1940).
- French leaders.
- Korean emperor's name and prime minister.
- Federation leaders after 1928.
- Fengtian, Jilin and Heilongjiang leaders.
- 1930s leaders of Xinjiang, Guizhou and the Ma cliques.
- Status of Tibet, Mongolia, Tuva and Inner Mongolia.
- Spanish Civil War.
- Italy's entry into the war (undecided as of 1940-12-04).
- Soviet takeover of the Baltics and Bessarabia.
- Albania.
- Philippine independence timetable.
- Hong Kong, Guangzhouwan and Macau beyond the historical default.
- Exact days for the Rhineland, Anschluss and Poland (the wiki gives months only; historical days are fine as placeholders).
- Fate of German advisers in ROC China after Japan declares war (1940-09-26).
- Front lines in China after autumn 1939.
