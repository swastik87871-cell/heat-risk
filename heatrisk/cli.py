"""Heat Risk India: 7-day heat-stress outlook for any Indian place.

    heat-risk Nagpur          (or: python -m heatrisk Nagpur)
    heat-risk --lat 26.45 --lon 80.33
    heat-risk Nagpur --json   (machine-readable)
"""
import argparse
import json
import sys

from heatrisk.core import summarize_day
from heatrisk.sources import forecast, geocode, normals


def fmt_windows(ws):
    return ", ".join(f"{a:02d}-{b:02d}h" for a, b in ws) or "none"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("place", nargs="?", help="city/town name in India")
    ap.add_argument("--lat", type=float)
    ap.add_argument("--lon", type=float)
    ap.add_argument("--json", action="store_true", help="print machine-readable JSON instead of a table")
    a = ap.parse_args(argv)
    info = sys.stderr if a.json else sys.stdout  # keep stdout pure JSON in --json mode
    if a.place:
        try:
            p = geocode(a.place)
        except (LookupError, OSError, RuntimeError) as e:
            print(f"Could not look up {a.place!r}: {e}", file=sys.stderr)
            return 1
        title = f"{p['name']}, {p['state']}"
    elif a.lat is not None and a.lon is not None:
        p, title = {"lat": a.lat, "lon": a.lon}, f"{a.lat}, {a.lon}"
    else:
        ap.error("give a place name or --lat and --lon")
    print(f"Heat risk outlook for {title}\n", file=info)
    try:
        normal = normals(p["lat"], p["lon"])
    except Exception as e:  # still useful without normals: IMD's absolute rule applies
        print(f"(could not load normal temperatures: {e}; using IMD's 45/47 C rule only)\n", file=info)
        normal = {"tmax": lambda d: None, "tmin": lambda d: None}
    try:
        days = forecast(p["lat"], p["lon"])
    except (OSError, RuntimeError) as e:  # urllib errors (network, 429 rate limit) are OSErrors
        print(f"Could not download the forecast: {e}. Try again in a minute.", file=sys.stderr)
        return 1
    rows = {day: summarize_day(h, t, rh, normal_c=normal["tmax"](day), tmin_normal_c=normal["tmin"](day))
            for day, (h, t, rh) in days.items()}
    if a.json:
        json.dump({"place": title, "lat": p["lat"], "lon": p["lon"], "source": "Open-Meteo forecast",
                   "days": [{"date": d, **s} for d, s in rows.items()]}, sys.stdout, indent=1)
        print()
        return None
    print(f"{'date':<11}{'level':<9}{'Tmax':>6}{'Tmin':>6}{'felt':>6}{'wetbulb':>9}  "
          f"{'vs normal':>10}  {'IMD':<28}safer hours for hard work")
    for day, s in rows.items():
        dep = "-" if s["departure"] is None else f"{s['departure']:+}"
        flags = (s["imd"] or "-") + (" + " + s["warm_night"] if s["warm_night"] else "")
        print(f"{day:<11}{s['level_name']:<9}{s['tmax']:>6}{s['tmin']:>6}{s['max_felt']:>6}{s['max_wet_bulb']:>9}  "
              f"{dep:>10}  {flags:<28}{fmt_windows(s['safer_windows'])}")
    print("\nForecast data: Open-Meteo. This is guidance, not an official IMD warning.")


if __name__ == "__main__":
    sys.exit(main())
