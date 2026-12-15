"""Fetching real weather data. Standard library only (no API keys needed).

- Open-Meteo: geocoding + 7-day hourly forecast (https://open-meteo.com)
- NASA POWER: hourly history since 2001, used to check the rules on past heat waves
  (https://power.larc.nasa.gov)
"""
import json
import urllib.parse
import urllib.request
from collections import OrderedDict

from heatrisk.core import daily_normals

UA = {"User-Agent": "heat-risk-india/1.0 (portfolio project)"}


def _get_json(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.load(r)
    if isinstance(data, dict) and data.get("error"):
        raise RuntimeError(f"API error: {data.get('reason')}")
    return data


def geocode(name, country="IN"):
    q = urllib.parse.urlencode({"name": name, "count": 5, "countryCode": country})
    res = [r for r in _get_json(f"https://geocoding-api.open-meteo.com/v1/search?{q}").get("results") or []
           if r.get("country_code") == country]  # the API's filter param is easy to get wrong; check
    if not res:
        raise LookupError(f"place not found: {name!r}")
    p = res[0]
    return {"name": p["name"], "state": p.get("admin1", ""), "lat": p["latitude"], "lon": p["longitude"]}


def group_by_day(times, temps, rhs):
    """['2025-05-28T14:00', ...] + values -> OrderedDict date -> (hours, temps, rhs).
    Hours with a missing value (None) are skipped."""
    days = OrderedDict()
    for ts, t, rh in zip(times, temps, rhs):
        if t is None or rh is None:
            continue
        d, hhmm = ts.split("T")
        h, ts_, rs = days.setdefault(d, ([], [], []))
        h.append(int(hhmm[:2]))
        ts_.append(t)
        rs.append(rh)
    return days


def parse_open_meteo(data):
    hr = data["hourly"]
    return group_by_day(hr["time"], hr["temperature_2m"], hr["relative_humidity_2m"])


def forecast(lat, lon, days=7):
    q = urllib.parse.urlencode({
        "latitude": lat, "longitude": lon, "forecast_days": days,
        "hourly": "temperature_2m,relative_humidity_2m", "timezone": "auto",
    })
    return parse_open_meteo(_get_json(f"https://api.open-meteo.com/v1/forecast?{q}"))


def parse_nasa_power(data):
    p = data["properties"]["parameter"]
    keys = sorted(p["T2M"])  # 'YYYYMMDDHH'
    fill = data.get("header", {}).get("fill_value", -999)
    times = [f"{k[:4]}-{k[4:6]}-{k[6:8]}T{k[8:10]}:00" for k in keys]

    def clean(v):
        return None if v == fill else v
    return group_by_day(times, [clean(p["T2M"][k]) for k in keys], [clean(p["RH2M"][k]) for k in keys])


def history(lat, lon, start, end):
    """start/end 'YYYYMMDD'. Local solar time, hourly. Reanalysis (MERRA-2), ~50 km grid."""
    q = urllib.parse.urlencode({
        "parameters": "T2M,RH2M", "community": "RE", "latitude": lat, "longitude": lon,
        "start": start, "end": end, "format": "JSON", "time-standard": "LST",
    })
    return parse_nasa_power(_get_json(f"https://power.larc.nasa.gov/api/temporal/hourly/point?{q}", timeout=120))


def normals(lat, lon):
    """Normal Tmax and Tmin functions {"tmax": date -> C, "tmin": date -> C} from ERA5
    2011-2020 via Open-Meteo's archive.
    shortcut: 10 years instead of IMD's 30, to stay within the free rate limit."""
    q = urllib.parse.urlencode({"latitude": lat, "longitude": lon, "start_date": "2011-01-01",
                                "end_date": "2020-12-31", "daily": "temperature_2m_max,temperature_2m_min",
                                "timezone": "auto"})
    d = _get_json(f"https://archive-api.open-meteo.com/v1/archive?{q}", timeout=60)["daily"]
    return {k: daily_normals(dict(zip(d["time"], d[f"temperature_2m_{k[1:]}"]))) for k in ("tmax", "tmin")}
