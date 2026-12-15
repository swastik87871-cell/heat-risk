const E = window.HeatEngine;
const $ = s => document.querySelector(s);

// All user-facing text, in English and Hindi. Keys used in index.html via data-t="key".
const T = {
  en: {
    title: "Heat Risk India",
    sub: "A 7-day heat-stress outlook for any town in India, with the hours when outdoor work is safer. It counts humidity, not just temperature.",
    placeLabel: "Town or city", placeholder: "e.g. Nagpur, Banda, Chennai", check: "Check", locate: "Use my location",
    levels: ["Low (green)", "Caution (yellow)", "Danger (orange)", "Extreme (red)"],
    advice: [
      "Normal conditions. Drink water as usual.",
      "Long hours in the heat or hard work can cause heat exhaustion. Drink water every 15-20 minutes even if not thirsty, rest in shade, and do the hardest work in the safer hours.",
      "Heat exhaustion is likely and heatstroke is possible. Avoid hard outdoor work outside the safer hours. Stay out of direct sun from 12 to 3 pm.",
      "Heatstroke is likely with any long exposure. Stay in the coolest place you can. Check on elderly neighbours, children and sick people twice a day.",
    ],
    hw: { "Heat wave": "Heat wave (IMD rule)", "Severe heat wave": "Severe heat wave (IMD rule)" },
    legendH: "What the levels mean",
    signsH: "Warning signs of heatstroke",
    signs: "Confusion or slurred speech, very hot skin, no sweating, fainting, seizures. <strong>This is an emergency: call 108 or 112.</strong> Move the person to shade, loosen clothes, pour cool water on the skin and fan them while you wait.",
    riskH: "Who is most at risk",
    risk: "Outdoor workers (construction, farm, delivery, street vendors), people over 65, babies and young children, pregnant women, people with heart, kidney or lung disease, and anyone without a fan or cool room at night.",
    footer: 'Forecast data: <a href="https://open-meteo.com/">Open-Meteo</a>. Rules: US National Weather Service heat index, Stull (2011) wet-bulb formula, IMD heat-wave criteria. Guidance only, <strong>not an official IMD warning</strong>: check <a href="https://mausam.imd.gov.in/">mausam.imd.gov.in</a> for official alerts. <a href="https://github.com/swastik87871-cell/heat-risk">Source code</a>.',
    loading: "Loading forecast...", loadingNormals: "Loading the normal temperatures for this place (first time only)...",
    noNormals: "Could not load normal temperatures, so only IMD's 45°C / 47°C rule is used.",
    notFound: n => `Could not find "${n}" in India. Try the district name.`,
    pick: "Several places match. Pick one:",
    dangerHours: n => n ? `${n} h too hot for hard work` : "OK for hard work",
    safer: "Safer hours for hard outdoor work (05-21h)", none: "none in daytime",
    hoursDanger: "Hours too hot for hard outdoor work", air: "Air temperature", max: "max", min: "min",
    hotNight: " (hot night: the body gets little chance to recover)",
    vsNormal: "Compared with normal for this date", felt: "Feels like (heat index)", upTo: "up to",
    wet: "Wet-bulb temperature", wetNote: "(sweat stops cooling you well as this nears 31°C)",
    strip: "Each box is one hour (local time), coloured by level. Boxes marked ✕ are too hot for hard outdoor work. Hover or long-press for details.",
    workNo: "too hot for hard work",
    yourLoc: "Your location", noGeo: "Location is not available in this browser.", finding: "Finding your location...",
    geoDenied: "Location permission was denied. Type a town name instead.",
    netErr: "Could not reach the weather service. Check your internet and try again.",
    locale: "en-IN", langBtn: "हिंदी",
    indiaH: "Across India: next 3 days", short: ["Low", "Caution", "Danger", "Extreme"],
    indiaNote: when => `Hottest first. Updated daily from the Open-Meteo forecast, last at ${when}. Uses the IMD 45/47 °C rule only; tap a city for the full outlook with normals.`,
    hrsHot: n => n ? `${n} h too hot for hard work` : "",
    wn: { "Warm night": "Warm night (IMD rule)", "Very warm night": "Very warm night (IMD rule)" },
    wnNote: "the night stays much warmer than normal, so the body cannot recover. Sleep in the coolest room, use a fan or wet cloth, and check on elderly people in the morning.",
    offline: when => `You are offline or the weather service is down. Showing the forecast saved on ${when}.`,
    share: "Share on WhatsApp", copied: "Link copied.",
    shareText: (place, day, level, safe) => `Heat risk for ${place}, ${day}: ${level}. Safer hours for hard outdoor work: ${safe}.`,
  },
  hi: {
    title: "हीट रिस्क इंडिया",
    sub: "भारत के किसी भी शहर या कस्बे के लिए अगले 7 दिन का गर्मी-खतरा अनुमान, और वे घंटे जब बाहर काम करना कम खतरनाक है। इसमें सिर्फ तापमान नहीं, नमी (ह्यूमिडिटी) भी गिनी जाती है।",
    placeLabel: "शहर या कस्बा", placeholder: "जैसे Nagpur, Banda, Chennai", check: "देखें", locate: "मेरी लोकेशन",
    levels: ["सामान्य (हरा)", "सावधान (पीला)", "खतरा (नारंगी)", "अत्यधिक खतरा (लाल)"],
    advice: [
      "सामान्य हालात। आम दिनों की तरह पानी पीते रहें।",
      "देर तक गर्मी में रहने या भारी काम से लू लग सकती है। प्यास न लगे तब भी हर 15-20 मिनट में पानी पिएँ, छाँव में आराम करें, और सबसे भारी काम सुरक्षित घंटों में करें।",
      "लू लगना आम है और हीटस्ट्रोक हो सकता है। सुरक्षित घंटों के बाहर भारी बाहरी काम न करें। दोपहर 12 से 3 बजे सीधी धूप से बचें।",
      "ज़रा देर भी गर्मी में रहने पर हीटस्ट्रोक की पूरी आशंका है। सबसे ठंडी जगह पर रहें। बुज़ुर्गों, बच्चों और बीमार लोगों का दिन में दो बार हाल पूछें।",
    ],
    hw: { "Heat wave": "लू (IMD नियम)", "Severe heat wave": "भीषण लू (IMD नियम)" },
    legendH: "स्तरों का मतलब",
    signsH: "हीटस्ट्रोक के लक्षण",
    signs: "भ्रम या लड़खड़ाती बोली, बहुत गर्म त्वचा, पसीना न आना, बेहोशी, दौरे। <strong>यह इमरजेंसी है: 108 या 112 पर कॉल करें।</strong> इंतज़ार करते समय व्यक्ति को छाँव में ले जाएँ, कपड़े ढीले करें, त्वचा पर ठंडा पानी डालें और हवा करें।",
    riskH: "सबसे ज़्यादा खतरा किसे है",
    risk: "बाहर काम करने वाले (मज़दूर, किसान, डिलीवरी, रेहड़ी-पटरी वाले), 65 साल से ज़्यादा उम्र के लोग, छोटे बच्चे, गर्भवती महिलाएँ, दिल, किडनी या फेफड़ों के मरीज़, और जिनके पास रात में पंखा या ठंडा कमरा नहीं है।",
    footer: 'मौसम डेटा: <a href="https://open-meteo.com/">Open-Meteo</a>। नियम: अमेरिकी मौसम सेवा का हीट इंडेक्स, Stull (2011) वेट-बल्ब फ़ॉर्मूला, IMD के लू के मानदंड। यह सिर्फ मार्गदर्शन है, <strong>IMD की आधिकारिक चेतावनी नहीं</strong>: आधिकारिक अलर्ट के लिए <a href="https://mausam.imd.gov.in/">mausam.imd.gov.in</a> देखें। <a href="https://github.com/swastik87871-cell/heat-risk">सोर्स कोड</a>।',
    loading: "मौसम का अनुमान लोड हो रहा है...", loadingNormals: "इस जगह का सामान्य तापमान लोड हो रहा है (सिर्फ पहली बार)...",
    noNormals: "सामान्य तापमान लोड नहीं हो सका, इसलिए सिर्फ IMD का 45°C / 47°C वाला नियम लगाया गया है।",
    notFound: n => `भारत में "${n}" नहीं मिला। ज़िले का नाम अंग्रेज़ी में लिखकर देखें।`,
    pick: "कई जगहें मिलीं। एक चुनें:",
    dangerHours: n => n ? `${n} घंटे भारी काम के लिए बहुत गर्म` : "भारी काम ठीक",
    safer: "भारी बाहरी काम के लिए सुरक्षित घंटे (सुबह 5 से रात 9)", none: "दिन में कोई नहीं",
    hoursDanger: "भारी बाहरी काम के लिए बहुत गर्म घंटे", air: "हवा का तापमान", max: "अधिकतम", min: "न्यूनतम",
    hotNight: " (गर्म रात: शरीर को आराम का मौका कम मिलता है)",
    vsNormal: "इस तारीख के सामान्य तापमान से तुलना", felt: "महसूस होने वाला तापमान (हीट इंडेक्स)", upTo: "",
    wet: "वेट-बल्ब तापमान", wetNote: "(31°C के पास पहुँचने पर पसीना ठीक से ठंडक नहीं देता)",
    strip: "हर डिब्बा एक घंटा है (स्थानीय समय), रंग स्तर बताता है। ✕ वाले घंटे भारी बाहरी काम के लिए बहुत गर्म हैं। जानकारी के लिए उँगली रखें।",
    workNo: "भारी काम के लिए बहुत गर्म",
    yourLoc: "आपकी लोकेशन", noGeo: "इस ब्राउज़र में लोकेशन उपलब्ध नहीं है।", finding: "आपकी लोकेशन ढूँढ रहे हैं...",
    geoDenied: "लोकेशन की अनुमति नहीं मिली। शहर का नाम लिखें।",
    netErr: "मौसम सेवा से संपर्क नहीं हो सका। इंटरनेट जाँचें और फिर कोशिश करें।",
    locale: "hi-IN", langBtn: "English",
    indiaH: "पूरे भारत में: अगले 3 दिन", short: ["सामान्य", "सावधान", "खतरा", "अत्यधिक"],
    indiaNote: when => `सबसे गर्म ऊपर। Open-Meteo पूर्वानुमान से रोज़ अपडेट, पिछली बार ${when}। इसमें सिर्फ IMD का 45/47 °C नियम है; पूरा अनुमान (सामान्य से तुलना सहित) देखने के लिए शहर पर टैप करें।`,
    hrsHot: n => n ? `${n} घंटे भारी काम के लिए बहुत गर्म` : "",
    wn: { "Warm night": "गर्म रात (IMD नियम)", "Very warm night": "बहुत गर्म रात (IMD नियम)" },
    wnNote: "रात सामान्य से काफ़ी गर्म रहेगी, इसलिए शरीर को आराम नहीं मिलेगा। सबसे ठंडे कमरे में सोएँ, पंखा या गीला कपड़ा इस्तेमाल करें, और सुबह बुज़ुर्गों का हाल पूछें।",
    offline: when => `इंटरनेट नहीं है या मौसम सेवा बंद है। ${when} को सेव किया गया अनुमान दिखाया जा रहा है।`,
    share: "WhatsApp पर भेजें", copied: "लिंक कॉपी हो गया।",
    shareText: (place, day, level, safe) => `${place} में ${day} को गर्मी का खतरा: ${level}। भारी बाहरी काम के लिए सुरक्षित घंटे: ${safe}।`,
  },
};

let lang = localStorage.getItem("lang") || ((navigator.language || "").startsWith("hi") ? "hi" : "en");
let lastDays = null, lastPlace = null, selected = 0;
const t = () => T[lang];

const status = msg => { $("#status").textContent = msg; };
const hh = h => String(h).padStart(2, "0") + ":00";
const windows = ws => ws.length ? ws.map(([a, b]) => `${hh(a)}-${hh(b)}`).join(", ") : t().none;
const dayName = d => new Date(d + "T12:00").toLocaleDateString(t().locale, { weekday: "short", day: "numeric", month: "short" });

function applyLang() {
  document.documentElement.lang = lang;
  document.title = t().title;
  document.querySelectorAll("[data-t]").forEach(el => { el.innerHTML = t()[el.dataset.t]; });
  $("#place").placeholder = t().placeholder;
  $("#lang").textContent = t().langBtn;
  $("#legend").innerHTML = t().levels.map((name, i) =>
    `<dt><span class="pill l${i}">${name}</span></dt><dd>${t().advice[i]}</dd>`).join("");
  if (lastDays) render();
  renderIndia();
}

// Daily all-India snapshot, built by scripts/snapshot.py in CI. Missing file = section stays hidden.
let india = null;
fetch("today.json").then(r => r.ok ? r.json() : null).then(j => { india = j; renderIndia(); }).catch(() => {});

function renderIndia() {
  if (!india || !india.cities) return;
  const L = t();
  const when = new Date(india.generated_utc.replace("Z", ":00Z")).toLocaleString(L.locale, { dateStyle: "medium", timeStyle: "short" });
  $("#indiaNote").textContent = L.indiaNote(when);
  const box = $("#indiaList");
  const dates = (india.cities[0] || { days: [] }).days.map(d => d.date);
  box.innerHTML = `<li class="head" aria-hidden="true"><span></span>${dates.map(d => `<span>${dayName(d)}</span>`).join("")}</li>`;
  india.cities.forEach(c => {
    const row = document.createElement("li");
    const b = document.createElement("button");
    b.type = "button"; b.className = "ghost small"; b.textContent = b.title = c.name;
    b.onclick = () => { show({ label: `${c.name}, ${c.state}`, lat: c.lat, lon: c.lon }).catch(err => status(err.message)); scrollTo(0, 0); };
    row.appendChild(b);
    c.days.forEach(d => {
      const pill = document.createElement("span");
      pill.className = `pill l${d.level}`;
      pill.textContent = L.short[d.level];
      pill.title = `${dayName(d.date)}: ${Math.round(d.tmax)}°C. ${L.hrsHot(d.no_hard_work_hours)}`;
      row.appendChild(pill);
    });
    const worst = Math.max(0, ...c.days.map(d => d.no_hard_work_hours));
    if (worst) row.insertAdjacentHTML("beforeend", `<small>${L.hrsHot(worst)}</small>`);
    box.appendChild(row);
  });
  $("#india").hidden = false;
}

$("#lang").addEventListener("click", () => {
  lang = lang === "en" ? "hi" : "en";
  localStorage.setItem("lang", lang);
  applyLang();

// Opened from a shared link? Show that place straight away.
{
  const q = new URLSearchParams(location.search);
  const lat = parseFloat(q.get("lat")), lon = parseFloat(q.get("lon"));
  if (Number.isFinite(lat) && Number.isFinite(lon) && Math.abs(lat) <= 90 && Math.abs(lon) <= 180) {
    show({ label: (q.get("name") || "").slice(0, 80) || "__me", lat, lon }).catch(err => status(err.message));
  } else if (savedForecast()) {
    show(savedForecast().place).catch(err => status(err.message));  // returning visitor: their town at once
  }
}

if ("serviceWorker" in navigator && location.protocol === "https:") {
  navigator.serviceWorker.register("sw.js").catch(() => {});  // offline support is a bonus, never a blocker
}
});

function savedForecast() {
  try { return JSON.parse(localStorage.getItem("last")); } catch (_) { return null; }
}

async function getJSON(url) {
  let r;
  try { r = await fetch(url); } catch (_) { throw new Error(t().netErr); }
  const j = await r.json().catch(() => ({}));
  if (!r.ok || j.error) throw new Error(j.reason || `HTTP ${r.status}`);
  return j;
}

async function geocode(name) {
  const j = await getJSON(`https://geocoding-api.open-meteo.com/v1/search?count=5&countryCode=IN&name=${encodeURIComponent(name)}`);
  const res = (j.results || []).filter(p => p.country_code === "IN");  // never show places outside India
  if (!res.length) throw new Error(t().notFound(name));
  return res.map(p => ({
    label: [p.name, p.admin2 && p.admin2 !== p.name ? p.admin2 : null, p.admin1].filter(Boolean).join(", "),
    lat: p.latitude, lon: p.longitude,
  }));
}

// Normal Tmax for IMD's departure rule, from ERA5 reanalysis 2011-2020 via Open-Meteo.
// shortcut: 10 years, not IMD's 30, to stay inside Open-Meteo's free per-minute limit
// (long requests count as many calls). Cached per ~25 km cell so it is fetched once.
async function normalsFor(lat, lon) {
  const key = `normals2:${(Math.round(lat * 4) / 4).toFixed(2)},${(Math.round(lon * 4) / 4).toFixed(2)}`;
  let recs = null;
  try { recs = JSON.parse(localStorage.getItem(key)); } catch (_) {}
  if (!recs) {
    const j = await getJSON(`https://archive-api.open-meteo.com/v1/archive?latitude=${lat}&longitude=${lon}` +
      "&start_date=2011-01-01&end_date=2020-12-31&daily=temperature_2m_max,temperature_2m_min&timezone=auto");
    recs = {
      tmax: Object.fromEntries(j.daily.time.map((d, i) => [d, j.daily.temperature_2m_max[i]])),
      tmin: Object.fromEntries(j.daily.time.map((d, i) => [d, j.daily.temperature_2m_min[i]])),
    };
    try { localStorage.setItem(key, JSON.stringify(recs)); } catch (_) {}
  }
  return { tmax: E.dailyNormals(recs.tmax), tmin: E.dailyNormals(recs.tmin) };
}

async function show(place) {
  $("#choices").innerHTML = "";
  status(t().loading);
  let j, offlineNote = "";
  try {
    j = await getJSON(`https://api.open-meteo.com/v1/forecast?latitude=${place.lat}&longitude=${place.lon}` +
      "&hourly=temperature_2m,relative_humidity_2m&forecast_days=7&timezone=auto");
    try { localStorage.setItem("last", JSON.stringify({ place, j, at: Date.now() })); } catch (_) {}
  } catch (err) {
    // Offline or the service is down: fall back to the last forecast this phone saved.
    const last = savedForecast();
    if (!last) throw err;
    ({ place, j } = last);
    offlineNote = t().offline(new Date(last.at).toLocaleString(t().locale, { dateStyle: "medium", timeStyle: "short" }));
  }
  const hilly = j.elevation >= 1000;  // rough stand-in for IMD's "hilly regions"
  const h = j.hourly;
  const today = new Date().toLocaleDateString("en-CA");  // YYYY-MM-DD, local
  const raw = [...E.groupByDay(h.time, h.temperature_2m, h.relative_humidity_2m)]
    // skip part-days; in a saved (offline) forecast also skip days already gone
    .filter(([d, v]) => v[0].length >= 20 && (!offlineNote || d >= today));
  const build = n => raw.map(([d, v]) => ({ date: d, raw: v, s: E.summarizeDay(...v, n.tmax(d), hilly, n.tmin(d)) }));
  // Show the forecast at once; the 10-year normals can take ~15 s the first time,
  // so they are added in a second pass (IMD departure rule + "vs normal" line).
  lastDays = build({ tmax: () => null, tmin: () => null });
  lastPlace = place;
  // Put the place in the address so the page can be bookmarked or shared.
  const q = new URLSearchParams({ lat: place.lat, lon: place.lon, name: place.label });
  history.replaceState(null, "", `?${q}`);
  selected = 0;
  if (!raw.length) { status(offlineNote || t().netErr); return; }
  render();
  status(offlineNote || t().loadingNormals);
  const token = place;  // ignore a slow answer if the person has searched again meanwhile
  try {
    const normal = await normalsFor(place.lat, place.lon);
    if (lastPlace !== token) return;
    lastDays = build(normal);
    render();
    status(offlineNote);
  } catch (_) {
    if (lastPlace === token) status(offlineNote || t().noNormals);
  }
}

function render() {
  $("#where").textContent = lastPlace.label === "__me" ? t().yourLoc : lastPlace.label;
  $("#days").innerHTML = lastDays.map((d, i) => `
    <button class="day l${d.s.level}${i === selected ? " sel" : ""}" data-i="${i}" aria-pressed="${i === selected}">
      <span class="dn">${dayName(d.date)}</span>
      <span class="lv">${t().levels[d.s.level]}</span>
      <span class="tt">${d.s.tmax}° / ${d.s.tmin}°</span>
      <span class="dh">${t().dangerHours(d.s.no_hard_work_hours)}</span>
      ${d.s.imd ? `<span class="imd">${t().hw[d.s.imd]}</span>` : ""}
      ${d.s.warm_night ? `<span class="imd">${t().wn[d.s.warm_night]}</span>` : ""}
    </button>`).join("");
  $("#result").hidden = false;
  detail();
}

$("#days").addEventListener("click", e => {
  const b = e.target.closest(".day");
  if (b) { selected = +b.dataset.i; render(); }
});

function detail() {
  const d = lastDays[selected], s = d.s, L = t(), [hours, temps, rhs] = d.raw;
  $("#detail").innerHTML = `
    <h3>${dayName(d.date)}: <span class="pill l${s.level}">${L.levels[s.level]}</span></h3>
    <p class="advice">${L.advice[s.level]}</p>
    <ul class="facts">
      <li><b>${L.safer}:</b> ${windows(s.safer_windows)}</li>
      <li><b>${L.hoursDanger}:</b> ${s.no_hard_work_hours}</li>
      <li><b>${L.air}:</b> ${L.max} ${s.tmax}°C, ${L.min} ${s.tmin}°C${s.tmin >= 30 ? L.hotNight : ""}</li>
      ${s.warm_night ? `<li><b>${L.wn[s.warm_night]}:</b> ${L.wnNote}</li>` : ""}
      ${s.departure != null ? `<li><b>${L.vsNormal}:</b> ${s.departure >= 0 ? "+" : ""}${s.departure}°C${s.imd ? ` · ${L.hw[s.imd]}` : ""}</li>` : ""}
      <li><b>${L.felt}:</b> ${L.upTo} ${s.max_felt}°C</li>
      <li><b>${L.wet}:</b> ${L.upTo} ${s.max_wet_bulb}°C ${L.wetNote}</li>
    </ul>
    <div class="strip" role="img" aria-label="${L.strip}">
      ${hours.map((hr, i) => {
        const ok = s.hourly_work_ok[i];
        return `<div class="cell l${s.hourly_levels[i]}${ok ? "" : " nowork"}" title="${hh(hr)} ${temps[i]}°C, ${rhs[i]}% RH: ${L.levels[s.hourly_levels[i]]}${ok ? "" : `, ${L.workNo}`}">${ok ? "" : "<b>✕</b>"}<span>${hr}</span></div>`;
      }).join("")}
    </div>
    <p class="note">${L.strip}</p>
    <p><a class="share" id="share" target="_blank" rel="noopener">${L.share}</a></p>`;
  const place = lastPlace.label === "__me" ? L.yourLoc : lastPlace.label;
  const text = L.shareText(place, dayName(d.date), L.levels[s.level], windows(s.safer_windows)) + " " + location.href;
  $("#share").href = "https://wa.me/?text=" + encodeURIComponent(text);
}

$("#search").addEventListener("submit", async e => {
  e.preventDefault();
  try {
    const places = await geocode($("#place").value.trim());
    if (places.length === 1) return await show(places[0]);
    // Many Indian town names repeat across states (Aurangabad, Raigarh...): let the person choose.
    status(t().pick);
    const box = $("#choices");
    box.innerHTML = "";
    places.forEach(p => {
      const b = document.createElement("button");
      b.type = "button"; b.className = "ghost"; b.textContent = p.label;  // textContent: API text is not HTML
      b.onclick = () => show(p).catch(err => status(err.message));
      box.appendChild(b);
    });
  } catch (err) {
    const last = savedForecast();
    if (err.message === t().netErr && last) return show(last.place).catch(e => status(e.message));
    status(err.message);
  }
});

$("#locate").addEventListener("click", () => {
  if (!navigator.geolocation) return status(t().noGeo);
  status(t().finding);
  navigator.geolocation.getCurrentPosition(
    p => show({ label: "__me", lat: +p.coords.latitude.toFixed(3), lon: +p.coords.longitude.toFixed(3) })
      .catch(err => status(err.message)),
    () => status(t().geoDenied));
});

applyLang();

// Opened from a shared link? Show that place straight away.
{
  const q = new URLSearchParams(location.search);
  const lat = parseFloat(q.get("lat")), lon = parseFloat(q.get("lon"));
  if (Number.isFinite(lat) && Number.isFinite(lon) && Math.abs(lat) <= 90 && Math.abs(lon) <= 180) {
    show({ label: (q.get("name") || "").slice(0, 80) || "__me", lat, lon }).catch(err => status(err.message));
  } else if (savedForecast()) {
    show(savedForecast().place).catch(err => status(err.message));  // returning visitor: their town at once
  }
}

if ("serviceWorker" in navigator && location.protocol === "https:") {
  navigator.serviceWorker.register("sw.js").catch(() => {});  // offline support is a bonus, never a blocker
}
