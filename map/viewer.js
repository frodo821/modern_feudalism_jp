// 近代封建制日本 地図ビューア（RFC 0001 第11節）
// 形状（TopoJSON）と帰属（assignments.json）を別に読み、表示時点の状態をブラウザで解決する。

const $ = (id) => document.getElementById(id);
const STATUS_LABEL = { confirmed: "確定", provisional: "暫定", draft: "検討案", undecided: "未決", unknown: "設定なし" };
const STATUS_COLOR = { confirmed: "#3b8f4f", provisional: "#4aa3a2", draft: "#e0b23a", undecided: "#e07b39", unknown: "#9a9a9a" };
const METHOD_LABEL = { stated: "設定で明示", estimated: "推計", dice: "ダイス判定", historical: "史実を当てる" };
const KIND_COLOR = { imperial_direct: "#7d8fa8", imperial_land: "#5d6d85", religious: "#b58fc7", state: "#c9c1a8", unknown: "#bdbdbd" };

const [topo, asg, wikiGeo, facs, rails, roads] = await Promise.all(
  ["data/geometry.topojson", "data/assignments.json", "data/wiki_geo.json", "data/facilities.geojson", "data/railways.geojson", "data/roads.geojson"].map((u) => fetch(u).then((r) => r.json()))
);
const layer = (name) => topojson.feature(topo, topo.objects[name]);
const provinces = layer("provinces");
// 同じ識別子の形状が版を重ねることがある（RFC 3.1）。表示の選別は「識別子@版」で行う
for (const f of provinces.features) f.properties.key = `${f.properties.id}@${f.properties.version || 1}`;
const districts = layer("districts");
const territories = layer("territories");
const zones = layer("zones");
const foreign = layer("foreign");
for (const f of foreign.features) f.properties.key = `${f.properties.id}@${f.properties.version || 1}`;
const land = topo.objects.land ? layer("land") : null;
const lakes = topo.objects.lakes ? layer("lakes") : null;
const cities = layer("cities");
const indz = layer("industry_zones");
for (const f of facs.features) f.properties.key = `${f.properties.id}@${f.properties.version || 1}`;
const FAC_COLOR = { steel: "#c0392b", shipyard: "#1f618d", naval: "#17202a", coal_mine: "#3a3a3a", metal_mine: "#b7950b" };
const FAC_LABEL = { steel: "製鉄所", shipyard: "造船所", naval: "軍港", coal_mine: "炭鉱", metal_mine: "金属鉱山" };
for (const f of [...cities.features, ...indz.features]) f.properties.key = `${f.properties.id}@${f.properties.version || 1}`;
const IND_COLOR = { coalfield: "#3a3a3a", oilfield: "#7a4f1d", industrial: "#c0392b", hydro: "#2e86c1" };
const IND_LABEL = { coalfield: "炭田", oilfield: "油田", industrial: "工業地帯", hydro: "水力（流域）" };
const units = { type: "FeatureCollection", features: [...districts.features, ...territories.features, ...zones.features] };
// 郡は埋立地・干拓地を加えるたびに版を重ねる
for (const f of units.features) f.properties.key = `${f.properties.id}@${f.properties.version || 1}`;
let liveUnitKeys = [];
const ents = asg.entities;
const lordship = asg.attributes.lordship || {};
// 外国施政区域の施政主体（administration）は、表示のため単独の持分の形に直す
const adminRows = Object.fromEntries(Object.entries(asg.attributes.administration || {}).map(([k, rows]) => [k, rows.map((r) => ({ ...r, v: [[r.v, 1]] }))]));
const rowsFor = (id) => lordship[id] || adminRows[id];

// ---- 時点の解決（RFC 4.2：粗い方の精度に切り捨てて比較し、前後が重なれば後のレコード） ----
const yearOf = (s) => (s == null ? null : parseInt(String(s).slice(0, 4), 10));
function resolve(rows, y) {
  if (!rows) return null;
  const hits = rows.filter((r) => {
    const f = yearOf(r.f), t = yearOf(r.t);
    return f <= y && (t === null || y < t || (y === t && t !== f));
  });
  if (!hits.length) return null;
  const last = hits[hits.length - 1];
  return { rec: last, uncertain: hits.length > 1 };
}

// ---- 色 ----
function hashColor(s) {
  let h = 0;
  for (const c of s) h = (h * 31 + c.charCodeAt(0)) >>> 0;
  return `hsl(${h % 360}, ${45 + (h >> 9) % 30}%, ${52 + (h >> 17) % 18}%)`;
}
const entColor = (i) => {
  const e = ents[i];
  if (!e) return KIND_COLOR.unknown;
  return e.color || KIND_COLOR[e.kind] || hashColor(e.id);
};

// ---- 地図 ----
const map = new maplibregl.Map({
  container: "map",
  style: {
    version: 8,
    sources: {},
    layers: [{ id: "bg", type: "background", paint: { "background-color": getComputedStyle(document.documentElement).getPropertyValue("--sea").trim() || "#dfe9f0" } }],
  },
  center: [137.5, 37.5], zoom: 4.6, minZoom: 3, maxZoom: 12, attributionControl: false,
});
map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");

map.on("load", () => {
  if (land) {
    map.addSource("land", { type: "geojson", data: land });
    map.addLayer({ id: "land-fill", type: "fill", source: "land", paint: { "fill-color": "#ebe8e0" } });
  }
  if (lakes) {  // 湖沼（郡から除いた湖面）は海と同じ色
    map.addSource("lakes", { type: "geojson", data: lakes });
    map.addLayer({ id: "lakes-fill", type: "fill", source: "lakes",
      paint: { "fill-color": getComputedStyle(document.documentElement).getPropertyValue("--sea").trim() || "#dfe9f0" } });
  }
  map.addSource("units", { type: "geojson", data: units, promoteId: "key" });
  map.addSource("provinces", { type: "geojson", data: provinces, promoteId: "key" });
  map.addLayer({ id: "units-fill", type: "fill", source: "units",
    paint: { "fill-color": ["coalesce", ["feature-state", "color"], "#cccccc"], "fill-opacity": ["coalesce", ["feature-state", "opacity"], 0.6] } });
  map.addLayer({ id: "dist-line", type: "line", source: "units", paint: { "line-color": "#ffffff", "line-width": 0.4, "line-opacity": 0.8 } });
  map.addLayer({ id: "prov-line", type: "line", source: "provinces", paint: { "line-color": "#333", "line-width": 1.1 } });
  map.addSource("foreign", { type: "geojson", data: foreign, promoteId: "key" });
  map.addLayer({ id: "foreign-fill", type: "fill", source: "foreign",
    paint: { "fill-color": ["coalesce", ["feature-state", "color"], "#999"], "fill-opacity": 0.75 } });
  map.addLayer({ id: "foreign-line", type: "line", source: "foreign", paint: { "line-color": "#333", "line-width": 1 } });
  map.addSource("cities", { type: "geojson", data: cities, promoteId: "key" });
  map.addLayer({ id: "city-fill", type: "fill", source: "cities", paint: { "fill-color": "#f4e04d", "fill-opacity": 0.55 } });
  map.addLayer({ id: "city-line", type: "line", source: "cities", paint: { "line-color": "#8a6d00", "line-width": 0.8 } });
  map.addSource("indz", { type: "geojson", data: indz, promoteId: "key" });
  map.addLayer({ id: "ind-line", type: "line", source: "indz",
    paint: { "line-color": ["match", ["get", "kind"], ...Object.entries(IND_COLOR).flat(), "#555"], "line-width": 2, "line-dasharray": [2, 1] } });
  map.addSource("facs", { type: "geojson", data: facs, promoteId: "key" });
  map.addLayer({ id: "fac-pt", type: "circle", source: "facs",
    paint: { "circle-radius": 5, "circle-color": ["match", ["get", "kind"], ...Object.entries(FAC_COLOR).flat(), "#555"],
             "circle-stroke-color": "#fff", "circle-stroke-width": 1.2 } });
  roads.features.forEach((f, i) => (f.id = i));
  map.addSource("roads", { type: "geojson", data: roads });
  map.addLayer({ id: "road-line", type: "line", source: "roads", filter: ["!=", ["get", "class"], "ferry"],
    paint: { "line-color": ["coalesce", ["feature-state", "color"], "#9a8a70"], "line-width": ["coalesce", ["feature-state", "width"], 0.8] } }, "fac-pt");
  map.addLayer({ id: "road-ferry", type: "line", source: "roads", filter: ["==", ["get", "class"], "ferry"],  // 渡し
    paint: { "line-color": "#8a6d4a", "line-width": 1, "line-dasharray": [2, 2] } }, "fac-pt");
  rails.features.forEach((f, i) => (f.id = i));
  map.addSource("rails", { type: "geojson", data: rails });
  map.addLayer({ id: "rail-double", type: "line", source: "rails", filter: ["==", ["get", "class"], "double"],
    paint: { "line-color": ["coalesce", ["feature-state", "color"], "#333"], "line-width": 5 } }, "fac-pt");
  map.addLayer({ id: "rail-line", type: "line", source: "rails", filter: ["match", ["get", "class"], ["ferry", "double"], false, true],
    paint: { "line-color": ["coalesce", ["feature-state", "color"], "#333"], "line-width": ["match", ["get", "class"], "trunk", 2.4, 1.1] } }, "fac-pt");
  map.addLayer({ id: "ferry-line", type: "line", source: "rails", filter: ["==", ["get", "class"], "ferry"],
    paint: { "line-color": "#555", "line-width": 1.2, "line-dasharray": [2, 2] } }, "fac-pt");
  const railById = Object.fromEntries(rails.features.map((f) => [f.properties.id, f.properties]));
  map.addLayer({ id: "sel", type: "line", source: "units", paint: { "line-color": "#d22", "line-width": 2.5 }, filter: ["==", ["get", "id"], ""] });
  // 重なった地物は、点・線・小さい面・区域の順に優先して一つだけ表示する
  const CLICK = [
    ["fac-pt", (f) => showFeature(f.properties)],
    ["rail-double", (f) => showRail(railById[rails.features[f.id].properties.parent])],
    ["rail-line", (f) => showRail(rails.features[f.id].properties)],
    ["ind-line", (f) => showFeature(f.properties)],
    ["road-line", (f) => showRoad(roads.features[f.id].properties)],
    ["city-fill", (f) => showFeature(f.properties)],
    ["foreign-fill", (f) => showInfo(f.properties.id)],
    ["units-fill", (f) => showInfo(f.properties.id)],
  ];
  map.on("click", (e) => {
    for (const [id, fn] of CLICK) {
      if (!map.getLayer(id) || map.getLayoutProperty(id, "visibility") === "none") continue;
      const r = id.endsWith("-fill") ? 0 : 4; // 線と点は少し外れても拾う
      const fs = map.queryRenderedFeatures(r ? [[e.point.x - r, e.point.y - r], [e.point.x + r, e.point.y + r]] : e.point, { layers: [id] });
      if (fs.length) return fn(fs[0]);
    }
  });
  map.on("mouseenter", "units-fill", () => (map.getCanvas().style.cursor = "pointer"));
  map.on("mouseleave", "units-fill", () => (map.getCanvas().style.cursor = ""));
  render();
});

let selected = null;
// 形状の有効期間：境界の年は後の形状を表示する（半開区間）
function liveAt(p, y) {
  const f = yearOf(p.from), t = yearOf(p.to);
  return f <= y && (t === null || y < t);
}
function provinceAt(y) {
  const ids = provinces.features.filter((f) => liveAt(f.properties, y)).map((f) => f.properties.key);
  return ids;
}
function render() {
  const y = +$("year").value;
  $("yearLabel").textContent = `${y}年`;
  const mode = $("mode").value;
  const legend = new Map();
  let nUnknown = 0, nUncertain = 0;
  const liveUnits = [];
  for (const f of units.features) {
    const id = f.properties.id;
    if (!liveAt(f.properties, Math.max(y, 1868))) continue;
    liveUnits.push(f.properties.key);
    const r = resolve(lordship[id], y);
    let color = "#d0d0d0", opacity = 0.35;
    if (mode === "lordship") {
      if (r) {
        const top = [...r.rec.v].sort((a, b) => b[1] - a[1])[0];
        color = entColor(top[0]);
        opacity = 0.35 + 0.55 * top[1];
        const key = top[0];
        legend.set(key, (legend.get(key) || 0) + 1);
      } else nUnknown++;
    } else if (mode === "administration") {
      const a = resolve(adminRows[id], y);
      if (a) {
        const key = a.rec.v[0][0];
        color = entColor(key); opacity = 0.8;
        const lk = ents[key]?.kind === "joint_body" ? "union" : key;  // 郡の行政組合は凡例で一つにまとめる
        legend.set(lk, (legend.get(lk) || 0) + 1);
      } else nUnknown++;
    } else if (mode === "status") {
      const st = r ? asg.status[r.rec.s] : "unknown";
      color = STATUS_COLOR[st]; opacity = 0.8;
      legend.set(st, (legend.get(st) || 0) + 1);
    } else {
      color = hashColor(f.properties.province_1868 || id); opacity = 0.75;
    }
    if (r?.uncertain) nUncertain++;
    map.setFeatureState({ source: "units", id: f.properties.key }, { color, opacity });
  }
  const liveForeign = [];
  for (const f of foreign.features) {
    if (!liveAt(f.properties, Math.max(y, 1868))) continue;
    liveForeign.push(f.properties.key);
    const r = resolve(adminRows[f.properties.id], y);
    map.setFeatureState({ source: "foreign", id: f.properties.key }, { color: r ? entColor(r.rec.v[0][0]) : "#999" });
  }
  map.setFilter("foreign-fill", ["in", ["get", "key"], ["literal", liveForeign]]);
  map.setFilter("foreign-line", ["in", ["get", "key"], ["literal", liveForeign]]);
  const unitFilter = ["in", ["get", "key"], ["literal", liveUnits]];
  liveUnitKeys = liveUnits;
  if (selected) map.setFilter("sel", ["all", ["==", ["get", "id"], selected], unitFilter]);
  map.setFilter("units-fill", unitFilter);
  map.setFilter("dist-line", unitFilter);
  const live = new Set(provinceAt(Math.max(y, 1868)));
  map.setFilter("prov-line", ["in", ["get", "key"], ["literal", [...live]]]);
  map.setLayoutProperty("prov-line", "visibility", $("showProv").checked ? "visible" : "none");
  map.setLayoutProperty("dist-line", "visibility", $("showDist").checked ? "visible" : "none");
  const yy = Math.max(y, 1868);
  const liveKeys = (fc) => fc.features.filter((f) => liveAt(f.properties, yy)).map((f) => f.properties.key);
  const cityF = ["in", ["get", "key"], ["literal", liveKeys(cities)]];
  map.setFilter("city-fill", cityF);
  map.setFilter("city-line", cityF);
  map.setFilter("ind-line", ["in", ["get", "key"], ["literal", liveKeys(indz)]]);
  for (const id of ["city-fill", "city-line"]) map.setLayoutProperty(id, "visibility", $("showCity").checked ? "visible" : "none");
  map.setLayoutProperty("ind-line", "visibility", $("showInd").checked ? "visible" : "none");
  map.setFilter("fac-pt", ["in", ["get", "key"], ["literal", liveKeys(facs)]]);
  const RAIL_COLOR = { imperial: "#1a1a1a", fief: "#c0392b", private: "#2471a3" };
  const liveRail = [];
  rails.features.forEach((f, i) => {
    if (yearOf(f.properties.from) > yy) return;
    liveRail.push(f.properties.id);
    const o = ownerAt(f.properties, yy);
    map.setFeatureState({ source: "rails", id: i }, { color: RAIL_COLOR[o?.kind] || "#333" });
  });
  map.setFilter("rail-line", ["all", ["match", ["get", "class"], ["ferry", "double"], false, true], ["in", ["get", "id"], ["literal", liveRail]]]);
  map.setFilter("rail-double", ["all", ["==", ["get", "class"], "double"], ["in", ["get", "id"], ["literal", liveRail]]]);
  map.setFilter("ferry-line", ["all", ["==", ["get", "class"], "ferry"], ["in", ["get", "id"], ["literal", liveRail]]]);
  for (const id of ["rail-line", "rail-double", "ferry-line"]) map.setLayoutProperty(id, "visibility", $("showRail").checked ? "visible" : "none");
  map.setLayoutProperty("fac-pt", "visibility", $("showInd").checked ? "visible" : "none");
  // 道路：その年の格付けで色と太さを変える
  const ROAD_STYLE = { 五街道: ["#6b4a2b", 2.2], 国道: ["#a0522d", 1.8], 高速国道: ["#d35400", 2.6], 道: ["#9a8a70", 0.8], 領道: ["#9a8a70", 0.8],
    官道: ["#a0522d", 1.8], 地方道: ["#9a8a70", 0.8] };
  const liveRoad = [];
  roads.features.forEach((f, i) => {
    if (yearOf(f.properties.from) > yy) return;
    liveRoad.push(f.properties.id);
    const r = rankAt(f.properties, yy);
    const [c, w] = ROAD_STYLE[r?.rank] || ["#9a8a70", 0.8];
    const imp = f.properties.improved_from && yearOf(f.properties.improved_from) <= yy;  // 舗装・拡幅の済んだ道は太く
    map.setFeatureState({ source: "roads", id: i }, { color: c, width: imp ? w + 1.2 : w });
  });
  map.setFilter("road-line", ["all", ["!=", ["get", "class"], "ferry"], ["in", ["get", "id"], ["literal", liveRoad]]]);
  map.setFilter("road-ferry", ["all", ["==", ["get", "class"], "ferry"], ["in", ["get", "id"], ["literal", liveRoad]]]);
  for (const id of ["road-line", "road-ferry"]) map.setLayoutProperty(id, "visibility", $("showRoad").checked ? "visible" : "none");

  const notes = [];
  if (y < 1868) notes.push("1868年より前の状態はまだ記録していません（1868年の基準状態を表示）。");
  if (nUnknown) notes.push(`帰属の記録がない区域：${nUnknown}`);
  if (nUncertain) notes.push(`境界の年が不確実な区域：${nUncertain}（後の状態を表示）`);
  $("note").textContent = notes.join(" ／ ");

  const lg = $("legend");
  lg.innerHTML = "";
  const items = [...legend.entries()].sort((a, b) => b[1] - a[1]).slice(0, 14);
  for (const [k, n] of items) {
    const d = document.createElement("div");
    const sw = document.createElement("span");
    sw.className = "sw";
    const label = mode === "status" ? STATUS_LABEL[k] : k === "union" ? "郡の行政組合" : ents[k]?.name ?? "（不明）";
    sw.style.background = mode === "status" ? STATUS_COLOR[k] : k === "union" ? "#b7a77a" : entColor(k);
    d.append(sw, `${label}（${n}）`);
    lg.append(d);
  }
  if (selected) showInfo(selected);
}

function srcLink(s) {
  if (s.startsWith("wiki:")) {
    const p = s.slice(5);
    return `<a href="../wiki/${p.replace(/\.md$/, ".html")}" target="_blank">${p}</a>`;
  }
  return s;
}

function showInfo(id) {
  selected = id;
  map.setFilter("sel", ["all", ["==", ["get", "id"], id], ["in", ["get", "key"], ["literal", liveUnitKeys]]]);
  const y = +$("year").value;
  const f = units.features.find((x) => x.properties.id === id && liveUnitKeys.includes(x.properties.key)) || units.features.find((x) => x.properties.id === id) || foreign.features.find((x) => x.properties.id === id);
  const p = f.properties;
  const r = resolve(rowsFor(id), y);
  let html = `<h2>${p.name}${p.province_1868 ? `<span class="muted">（${p.province_1868}）</span>` : ""}</h2>`;
  html += `<div class="muted">${id}</div>`;
  if (units.features.filter((x) => x.properties.id === id).length > 1) html += `<div class="muted">形状：${p.from}〜${p.to ?? ""}年の版（江戸末期の海岸線に、年の分かる埋立地・干拓地を加える）</div>`;
  if (r) {
    html += "<table>";
    for (const [i, share] of [...r.rec.v].sort((a, b) => b[1] - a[1])) {
      const e = ents[i];
      const name = e ? (e.wiki ? `<a href="../wiki/${e.wiki.replace(/\.md$/, ".html")}" target="_blank">${e.name}</a>` : e.name) : "（不明）";
      html += `<tr><td><span class="sw" style="display:inline-block;background:${entColor(i)}"></span></td><td>${name}</td><td style="text-align:right">${(share * 100).toFixed(1)}%</td></tr>`;
    }
    html += "</table>";
    const st = asg.status[r.rec.s], me = r.rec.m != null ? asg.method[r.rec.m] : null;
    html += `<div>確定度：${STATUS_LABEL[st]}${me ? ` ／ ${METHOD_LABEL[me]}` : ""}${r.uncertain ? " ／ 境界の年が不確実" : ""}</div>`;
    html += `<div class="muted">有効期間：${r.rec.f}〜${r.rec.t ?? ""}${r.rec.date_label ? `（${r.rec.date_label}）` : ""}</div>`;
    if (r.rec.note) html += `<div class="muted">${r.rec.note}</div>`;
    if (r.rec.src?.length) html += `<div>典拠：${r.rec.src.map((i) => srcLink(asg.sources[i])).join("、")}</div>`;
    const a = lordship[id] && resolve(adminRows[id], y);
    if (a) html += `<div>行政・第一審：${ents[a.rec.v[0][0]]?.name ?? "（不明）"}${a.rec.note ? `<span class="muted">（${a.rec.note}）</span>` : ""}</div>`;
  } else {
    html += `<div class="muted">${y}年の帰属は記録されていません。</div>`;
  }
  const LEGAL_LABEL = { territory: "領土", leased: "租借地", railway_zone: "鉄道附属地", port_zone: "港湾区域", concession: "租界", foreign: "外国",
    occupied: "占領地", mandate: "委任統治地域", condominium: "雑居地（共同統治）", legation_quarter: "公使館区域", special_zone: "特別行政区域" };
  const sv = resolve(asg.attributes.sovereignty?.[id], y), lg = resolve(asg.attributes.legal_status?.[id], y);
  if (sv || lg) html += `<div>主権：${sv ? ents[sv.rec.v]?.name ?? "（不明）" : "―"} ／ 法的地位：${lg ? LEGAL_LABEL[lg.rec.v] ?? lg.rec.v : "―"}</div>`;
  const arts = wikiGeo[id];
  if (arts?.length) html += `<div>記事：${arts.map((a) => `<a href="../wiki/${a.path.replace(/\.md$/, ".html")}" target="_blank">${a.title}</a>`).join("、")}</div>`;
  $("info").innerHTML = html;
}

for (const el of ["year", "mode", "showProv", "showDist", "showCity", "showInd", "showRail", "showRoad"]) $(el).addEventListener("input", render);

function rankAt(p, y) {
  const rs = typeof p.ranks === "string" ? JSON.parse(p.ranks) : p.ranks;
  return rs.filter((r) => yearOf(r.from) <= y && (r.to == null || y < yearOf(r.to))).pop();
}
function showRoad(p) {
  const rs = typeof p.ranks === "string" ? JSON.parse(p.ranks) : p.ranks;
  let html = `<h2>${p.name}</h2><div class="muted">${p.id}</div><div>${p.km}km</div>`;
  html += "<div>格付け：" + rs.map((r) => `${r.from}〜${r.to ?? ""} ${r.rank}`).join("<br>") + "</div>";
  html += `<div>改良（舗装・拡幅）：${p.improved_from ? p.improved_from + "年" : "なし（1937年まで）"}</div>`;
  if (p.note) html += `<div class="muted">${p.note}</div>`;
  $("info").innerHTML = html;
}
function ownerAt(p, y) {
  const os = typeof p.owners === "string" ? JSON.parse(p.owners) : p.owners;
  return os.filter((o) => yearOf(o.from) <= y && (o.to == null || y < yearOf(o.to))).pop();
}
function showRail(p) {
  const y = +$("year").value;
  const os = typeof p.owners === "string" ? JSON.parse(p.owners) : p.owners;
  let html = `<h2>${p.route ? p.route + "（" + p.name + "）" : p.name}</h2><div class="muted">${p.id}${p.route_id ? " ／ " + p.route_id : ""}${p.company && !(p.route || "").startsWith(p.company) ? " ／ " + p.company : ""}</div><div>開業：${p.from}年 ／ ${p.km}km</div>`;
  html += "<div>経営：" + os.map((o) => `${o.from}〜${o.to ?? ""} ${o.owner}`).join("<br>") + "</div>";
  const ts = typeof p.tracks === "string" ? JSON.parse(p.tracks) : p.tracks;
  if (ts) html += "<div>区間：" + ts.map((t) => `${t.a}–${t.b}（${t.km}km）${t.double_from ? t.double_from + "年〜複線" : "単線"}・${t.electric_from ? t.electric_from + "年〜電化" : "非電化"}`).join("<br>") + "</div><div class=\"muted\">（1937年まで）</div>";
  else if (p.class === "branch") html += `<div>${p.double_from ? p.double_from + "年〜複線" : "単線"}・${p.electric_from ? p.electric_from + "年〜電化" : "非電化"}（1937年まで）</div>`;
  if (p.note) html += `<div class="muted">${p.note}</div>`;
  $("info").innerHTML = html;
}

// 都市・産業の面の情報（帰属の時系列を持たない地物）
function showFeature(p) {
  let html = `<h2>${p.name}</h2><div class="muted">${p.id}</div>`;
  if (p.kind) html += `<div>${IND_LABEL[p.kind] || FAC_LABEL[p.kind] || p.kind}</div>`;
  if (p.operator) html += `<div>経営・持ち主：${p.operator}</div>`;
  html += `<div class="muted">期間：${p.from}〜${p.to ?? ""}</div>`;
  if (p.note) html += `<div class="muted">${p.note}</div>`;
  $("info").innerHTML = html;
}
$("attrib").textContent = "形状：" + (topo.attribution || "「幕末期近世村領域データ」（本田謙一）、農林水産省「農業集落境界データ（2015年）」、国土交通省「国土数値情報（行政区域データ）」（1920年）、Natural Earth、Christian Henriot（上海の租界、CC BY 3.0）、OpenHistoricalMap を加工（CC BY-SA 4.0）") + "。地図ライブラリ：MapLibre GL JS。";
window.viewer = { map, showInfo };
