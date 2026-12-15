// Browser port of heatrisk/core.py. Same rules; tests/vectors.json keeps them in step.
(function (root) {
  const LEVELS = ["Low", "Caution", "High", "Danger", "Extreme"];

  function heatIndexC(tC, rh) {
    const t = tC * 9 / 5 + 32;
    const simple = 0.5 * (t + 61.0 + (t - 68.0) * 1.2 + rh * 0.094);
    let hi;
    if ((simple + t) / 2 < 80) hi = simple;
    else {
      hi = -42.379 + 2.04901523 * t + 10.14333127 * rh - 0.22475541 * t * rh
        - 0.00683783 * t * t - 0.05481717 * rh * rh + 0.00122874 * t * t * rh
        + 0.00085282 * t * rh * rh - 0.00000199 * t * t * rh * rh;
      if (rh < 13 && t >= 80 && t <= 112) hi -= ((13 - rh) / 4) * Math.sqrt((17 - Math.abs(t - 95)) / 17);
      else if (rh > 85 && t >= 80 && t <= 87) hi += ((rh - 85) / 10) * ((87 - t) / 5);
    }
    return (hi - 32) * 5 / 9;
  }

  function wetBulbC(t, rh) {
    return t * Math.atan(0.151977 * Math.sqrt(rh + 8.313659))
      + Math.atan(t + rh) - Math.atan(rh - 1.676331)
      + 0.00391838 * Math.pow(rh, 1.5) * Math.atan(0.023101 * rh) - 4.686035;
  }

  const feltC = (t, rh) => Math.max(heatIndexC(t, rh), t);

  function hourLevel(t, rh) {
    const f = feltC(t, rh);
    const byFelt = f < 26.7 ? 0 : f < 32.2 ? 1 : f < 39.4 ? 2 : f < 51.7 ? 3 : 4;
    const byWet = wetBulbC(t, rh) >= 31 ? 4 : 0;
    return Math.max(byFelt, byWet);
  }

  function imdFlag(tmax, normal = null, hilly = false) {
    let flag = 0;
    if (normal != null && tmax >= (hilly ? 30 : 40)) {
      const dep = Math.round((tmax - normal) * 10) / 10;
      flag = dep > 6.4 ? 2 : dep >= 4.5 ? 1 : 0;
    }
    if (!hilly) flag = Math.max(flag, tmax >= 47 ? 2 : tmax >= 45 ? 1 : 0);
    return [null, "Heat wave", "Severe heat wave"][flag];
  }

  const MONTH_DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  function doy(date) {
    const m = +date.slice(5, 7), d = Math.min(+date.slice(8, 10), m === 2 ? 28 : 31);
    return MONTH_DAYS.slice(0, m - 1).reduce((a, b) => a + b, 0) + d - 1;
  }

  function dailyNormals(records, window = 7) {
    const sums = new Array(365).fill(0), counts = new Array(365).fill(0);
    for (const [date, v] of Object.entries(records)) {
      if (v == null) continue;
      const i = doy(date); sums[i] += v; counts[i] += 1;
    }
    return date => {
      const c = doy(date); let s = 0, n = 0;
      for (let k = -window; k <= window; k++) { const i = ((c + k) % 365 + 365) % 365; s += sums[i]; n += counts[i]; }
      return n ? Math.round(s / n * 100) / 100 : null;
    };
  }

  function saferWindows(hours, levels, start = 5, end = 21, maxLevel = 2) {
    const out = []; let run = null;
    hours.forEach((h, i) => {
      const ok = h >= start && h < end && levels[i] <= maxLevel;
      if (ok && !run) run = [h, h + 1];
      else if (ok) run[1] = h + 1;
      else if (run) { out.push(run); run = null; }
    });
    if (run) out.push(run);
    return out;
  }

  const r1 = x => Math.round(x * 10) / 10;

  function summarizeDay(hours, temps, rhs, normal = null, hilly = false) {
    if (!hours.length || hours.length !== temps.length || temps.length !== rhs.length)
      throw new Error("need equal-length, non-empty hourly lists");
    const levels = temps.map((t, i) => hourLevel(t, rhs[i]));
    const tmax = Math.max(...temps);
    let peak = Math.max(...levels);
    const imd = imdFlag(tmax, normal, hilly);
    if (imd) peak = Math.max(peak, imd.startsWith("Severe") ? 4 : 3);
    return {
      tmax: r1(tmax), tmin: r1(Math.min(...temps)),
      max_felt: r1(Math.max(...temps.map((t, i) => feltC(t, rhs[i])))),
      max_wet_bulb: r1(Math.max(...temps.map((t, i) => wetBulbC(t, rhs[i])))),
      level: peak, level_name: LEVELS[peak], imd,
      departure: normal == null ? null : r1(tmax - normal),
      danger_hours: levels.filter(l => l >= 3).length,
      safer_windows: saferWindows(hours, levels),
      hourly_levels: levels,
    };
  }

  function groupByDay(times, temps, rhs) {
    const days = new Map();
    times.forEach((ts, i) => {
      if (temps[i] == null || rhs[i] == null) return;
      const [d, hhmm] = ts.split("T");
      if (!days.has(d)) days.set(d, [[], [], []]);
      const v = days.get(d);
      v[0].push(parseInt(hhmm.slice(0, 2), 10)); v[1].push(temps[i]); v[2].push(rhs[i]);
    });
    return days;
  }

  const api = { LEVELS, heatIndexC, wetBulbC, feltC, hourLevel, imdFlag, dailyNormals, saferWindows, summarizeDay, groupByDay };
  if (typeof module !== "undefined") module.exports = api; else root.HeatEngine = api;
})(this);
