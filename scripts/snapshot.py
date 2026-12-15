"""Build web/today.json: a 3-day heat outlook for ~50 Indian cities in one API call.

Runs in GitHub Actions on a daily schedule before the site deploys, so the website can
show "Across India" without every visitor calling the API 50 times.

    python -m scripts.snapshot
"""
import datetime as dt
import json
import pathlib
import urllib.parse

from heatrisk.core import summarize_day
from heatrisk.sources import _get_json, parse_open_meteo

ROOT = pathlib.Path(__file__).resolve().parent.parent
CITIES = json.loads((ROOT / "scripts" / "cities.json").read_text())
DAYS = 3


def build(responses, cities=CITIES, now=None):
    """responses: Open-Meteo forecast JSON, one per city (same order). Returns the snapshot dict."""
    out = []
    for city, data in zip(cities, responses, strict=True):
        days = [(d, summarize_day(*v)) for d, v in parse_open_meteo(data).items() if len(v[0]) >= 20][:DAYS]
        out.append({**city, "days": [
            {"date": d, "level": s["level"], "tmax": s["tmax"], "no_hard_work_hours": s["no_hard_work_hours"],
             "imd": s["imd"]} for d, s in days]})
    # Hottest risk first: peak level over the 3 days, then hours too hot for hard work, then how many hot days.
    def peak(c, k):
        return max((d[k] for d in c["days"]), default=0)
    out.sort(key=lambda c: (-peak(c, "level"), -peak(c, "no_hard_work_hours"), -sum(d["level"] for d in c["days"]),
                            c["name"]))
    now = now or dt.datetime.now(dt.timezone.utc)
    return {"generated_utc": now.strftime("%Y-%m-%dT%H:%MZ"), "source": "Open-Meteo forecast",
            "note": "IMD absolute 45/47 C rule only (no normals in the daily snapshot)", "cities": out}


def fetch():
    q = urllib.parse.urlencode({
        "latitude": ",".join(str(c["lat"]) for c in CITIES), "longitude": ",".join(str(c["lon"]) for c in CITIES),
        "hourly": "temperature_2m,relative_humidity_2m", "forecast_days": DAYS + 1, "timezone": "Asia/Kolkata",
    })
    data = _get_json(f"https://api.open-meteo.com/v1/forecast?{q}", timeout=120)
    return data if isinstance(data, list) else [data]  # the API returns a list for several locations


if __name__ == "__main__":
    snap = build(fetch())
    (ROOT / "web" / "today.json").write_text(json.dumps(snap, ensure_ascii=False))
    print(f"wrote {len(snap['cities'])} cities")
