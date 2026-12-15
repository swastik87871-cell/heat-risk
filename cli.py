"""Heat Risk India: 7-day heat-stress outlook for any Indian place.

    python cli.py Nagpur
    python cli.py --lat 26.45 --lon 80.33
"""
import argparse
import sys

from heatrisk.core import summarize_day
from heatrisk.sources import forecast, geocode


def fmt_windows(ws):
    return ", ".join(f"{a:02d}-{b:02d}h" for a, b in ws) or "none"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("place", nargs="?", help="city/town name in India")
    ap.add_argument("--lat", type=float)
    ap.add_argument("--lon", type=float)
    a = ap.parse_args(argv)
    if a.place:
        p = geocode(a.place)
        title = f"{p['name']}, {p['state']}"
    elif a.lat is not None and a.lon is not None:
        p, title = {"lat": a.lat, "lon": a.lon}, f"{a.lat}, {a.lon}"
    else:
        ap.error("give a place name or --lat and --lon")
    print(f"Heat risk outlook for {title}\n")
    print(f"{'date':<11}{'level':<9}{'Tmax':>6}{'Tmin':>6}{'felt':>6}{'wetbulb':>9}  {'IMD':<17}safer outdoor hours")
    for day, (h, t, rh) in forecast(p["lat"], p["lon"]).items():
        s = summarize_day(h, t, rh)
        print(f"{day:<11}{s['level_name']:<9}{s['tmax']:>6}{s['tmin']:>6}{s['max_felt']:>6}{s['max_wet_bulb']:>9}  "
              f"{s['imd'] or '-':<17}{fmt_windows(s['safer_windows'])}")
    print("\nForecast data: Open-Meteo. This is guidance, not an official IMD warning.")


if __name__ == "__main__":
    sys.exit(main())
