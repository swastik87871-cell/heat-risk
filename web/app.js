const E = window.HeatEngine;
const $ = s => document.querySelector(s);

const ADVICE = [
  "Normal conditions. Usual care.",
  "Tiredness is possible with long exposure. Drink water regularly.",
  "Heat exhaustion is possible with long exposure or hard work. Take shade breaks and drink water every 15-20 minutes, even if not thirsty.",
  "Heat cramps and exhaustion are likely, heatstroke is possible. Avoid hard outdoor work in the red hours. Stay out of direct sun around 12-3 pm.",
  "Heatstroke is likely with exposure. Stay in the coolest place you can. Check on elderly neighbours, children and sick people twice a day.",
];

const legend = $("#legend");
E.LEVELS.forEach((name, i) => {
  legend.insertAdjacentHTML("beforeend", `<dt><span class="pill l${i}">${name}</span></dt><dd>${ADVICE[i]}</dd>`);
});

const status = msg => { $("#status").textContent = msg; };
const hh = h => String(h).padStart(2, "0") + ":00";
const windows = ws => ws.length ? ws.map(([a, b]) => `${hh(a)}-${hh(b)}`).join(", ") : "none in daytime";
const dayName = d => new Date(d + "T12:00").toLocaleDateString("en-IN", { weekday: "short", day: "numeric", month: "short" });

async function getJSON(url) {
  const r = await fetch(url);
  const j = await r.json();
  if (!r.ok || j.error) throw new Error(j.reason || `HTTP ${r.status}`);
  return j;
}

async function geocode(name) {
  const j = await getJSON(`https://geocoding-api.open-meteo.com/v1/search?count=1&country_code=IN&name=${encodeURIComponent(name)}`);
  if (!j.results || !j.results.length) throw new Error(`Could not find "${name}" in India.`);
  const p = j.results[0];
  return { label: [p.name, p.admin1].filter(Boolean).join(", "), lat: p.latitude, lon: p.longitude };
}

// Normal Tmax for IMD's departure rule, from ERA5 reanalysis 2011-2020 via Open-Meteo.
// shortcut: 10 years, not IMD's 30, to stay inside Open-Meteo's free per-minute limit
// (long requests count as many calls). Cached per ~25 km cell so it is fetched once.
async function normalsFor(lat, lon) {
  const key = `normals:${(Math.round(lat * 4) / 4).toFixed(2)},${(Math.round(lon * 4) / 4).toFixed(2)}`;
  let recs = null;
  try { recs = JSON.parse(localStorage.getItem(key)); } catch (_) {}
  if (!recs) {
    const j = await getJSON(`https://archive-api.open-meteo.com/v1/archive?latitude=${lat}&longitude=${lon}` +
      "&start_date=2011-01-01&end_date=2020-12-31&daily=temperature_2m_max&timezone=auto");
    recs = Object.fromEntries(j.daily.time.map((t, i) => [t, j.daily.temperature_2m_max[i]]));
    try { localStorage.setItem(key, JSON.stringify(recs)); } catch (_) {}
  }
  return E.dailyNormals(recs);
}

async function show(place) {
  status("Loading forecast...");
  const j = await getJSON(`https://api.open-meteo.com/v1/forecast?latitude=${place.lat}&longitude=${place.lon}` +
    "&hourly=temperature_2m,relative_humidity_2m&forecast_days=7&timezone=auto");
  const hilly = j.elevation >= 1000;  // rough stand-in for IMD's "hilly regions"
  let normal = () => null, normalsNote = "";
  try {
    status("Loading the normal temperatures for this place (first time only)...");
    normal = await normalsFor(place.lat, place.lon);
  } catch (err) {
    normalsNote = "Could not load normal temperatures, so only IMD's absolute 45°C/47°C rule is used.";
  }
  const h = j.hourly;
  const days = [...E.groupByDay(h.time, h.temperature_2m, h.relative_humidity_2m)]
    .filter(([, v]) => v[0].length >= 20)  // skip a part-day at the edge of the forecast
    .map(([d, v]) => ({ date: d, raw: v, s: E.summarizeDay(...v, normal(d), hilly) }));

  $("#where").textContent = place.label;
  $("#days").innerHTML = days.map((d, i) => `
    <button class="day l${d.s.level}" data-i="${i}" aria-label="${dayName(d.date)}: ${d.s.level_name}">
      <span class="dn">${dayName(d.date)}</span>
      <span class="lv">${d.s.level_name}</span>
      <span class="tt">${d.s.tmax}° / ${d.s.tmin}°</span>
      <span class="dh">${d.s.danger_hours ? `${d.s.danger_hours} h at Danger+` : "no Danger hours"}</span>
      ${d.s.imd ? `<span class="imd">${d.s.imd}</span>` : ""}
    </button>`).join("");
  $("#days").onclick = e => { const b = e.target.closest(".day"); if (b) detail(days[+b.dataset.i]); };
  $("#result").hidden = false;
  detail(days[0]);
  status(normalsNote);
}

function detail(d) {
  const s = d.s, [hours, temps, rhs] = d.raw;
  document.querySelectorAll(".day").forEach(b => b.classList.toggle("sel", b.querySelector(".dn").textContent === dayName(d.date)));
  $("#detail").innerHTML = `
    <h3>${dayName(d.date)}: <span class="pill l${s.level}">${s.level_name}</span></h3>
    <p class="advice">${ADVICE[s.level]}</p>
    <ul class="facts">
      <li><b>Safer hours outdoors (05-21h, below Danger):</b> ${windows(s.safer_windows)}</li>
      <li><b>Hours at Danger or worse:</b> ${s.danger_hours}</li>
      <li><b>Air temperature:</b> max ${s.tmax}°C, min ${s.tmin}°C${s.tmin >= 30 ? " (hot night: the body gets little chance to recover)" : ""}</li>
      ${s.departure != null ? `<li><b>Compared with normal for this date:</b> ${s.departure >= 0 ? "+" : ""}${s.departure}°C${s.imd ? ` (IMD rule: ${s.imd})` : ""}</li>` : ""}
      <li><b>Feels like (heat index):</b> up to ${s.max_felt}°C</li>
      <li><b>Wet-bulb temperature:</b> up to ${s.max_wet_bulb}°C (sweat stops cooling you well as this nears 31°C)</li>
    </ul>
    <div class="strip" role="img" aria-label="Hourly risk levels">
      ${hours.map((hr, i) => `<div class="cell l${s.hourly_levels[i]}" title="${hh(hr)} ${temps[i]}°C, ${rhs[i]}% RH: ${E.LEVELS[s.hourly_levels[i]]}"><span>${hr}</span></div>`).join("")}
    </div>
    <p class="note">Each box is one hour (local time). Hover or long-press for details.</p>`;
}

$("#search").addEventListener("submit", async e => {
  e.preventDefault();
  try { await show(await geocode($("#place").value.trim())); } catch (err) { status(err.message); }
});

$("#locate").addEventListener("click", () => {
  if (!navigator.geolocation) return status("Location is not available in this browser.");
  status("Finding your location...");
  navigator.geolocation.getCurrentPosition(
    p => show({ label: "Your location", lat: +p.coords.latitude.toFixed(3), lon: +p.coords.longitude.toFixed(3) })
      .catch(err => status(err.message)),
    () => status("Location permission was denied. Type a town name instead."));
});
