"""Heat-stress maths. Pure functions, no network, so every rule is testable.

Sources for every number here are in HOW_IT_WORKS.md.
"""
import math

# Matches IMD's colour code for its experimental heat index: green, yellow, orange, red.
LEVELS = ["Low", "Caution", "Danger", "Extreme"]
DANGER = 2


def heat_index_c(t_c, rh):
    """US National Weather Service heat index (Rothfusz regression + its two
    adjustments), returned in Celsius. Input: air temp in C, relative humidity in %."""
    t = t_c * 9 / 5 + 32
    simple = 0.5 * (t + 61.0 + (t - 68.0) * 1.2 + rh * 0.094)
    if (simple + t) / 2 < 80:
        hi = simple
    else:
        hi = (-42.379 + 2.04901523 * t + 10.14333127 * rh - 0.22475541 * t * rh
              - 0.00683783 * t * t - 0.05481717 * rh * rh + 0.00122874 * t * t * rh
              + 0.00085282 * t * rh * rh - 0.00000199 * t * t * rh * rh)
        if rh < 13 and 80 <= t <= 112:
            hi -= ((13 - rh) / 4) * math.sqrt((17 - abs(t - 95)) / 17)
        elif rh > 85 and 80 <= t <= 87:
            hi += ((rh - 85) / 10) * ((87 - t) / 5)
    return (hi - 32) * 5 / 9


def wet_bulb_c(t_c, rh):
    """Stull (2011) wet-bulb estimate. Valid for RH 5-99% and -20..50 C, about +-1 C."""
    return (t_c * math.atan(0.151977 * math.sqrt(rh + 8.313659))
            + math.atan(t_c + rh) - math.atan(rh - 1.676331)
            + 0.00391838 * rh ** 1.5 * math.atan(0.023101 * rh) - 4.686035)


def felt_c(t_c, rh):
    """Temperature used for the risk level. The NWS regression was fitted for
    humid heat and can come out *below* the air temperature in India's dry
    46-48 C afternoons, which would understate danger. So never go below air temp."""
    return max(heat_index_c(t_c, rh), t_c)


def hour_level(t_c, rh):
    """0..3 risk level for one hour: the worse of the felt-temperature band and
    the wet-bulb band."""
    f = felt_c(t_c, rh)
    # IMD experimental heat-index bands (PIB, 20 Jul 2023): green <35, yellow 36-45,
    # orange 46-55, red >55 C. IMD's text leaves gaps (35-36 ...), we close them upward.
    by_felt = 0 if f <= 35 else 1 if f <= 45 else 2 if f <= 55 else 3
    tw = wet_bulb_c(t_c, rh)
    # ~31 C wet-bulb: where young healthy adults lost heat balance in lab tests
    # (Vecellio et al. 2022). Above it we always say Extreme.
    by_wet = 3 if tw >= 31 else 0
    return max(by_felt, by_wet)


def imd_flag(tmax_c, normal_c=None, hilly=False):
    """India Meteorological Department heat-wave rules (see HOW_IT_WORKS.md).

    1. Departure from normal, once Tmax >= 40 C (plains) or >= 30 C (hills):
       departure 4.5-6.4 C = heat wave, > 6.4 C = severe heat wave.
    2. Plains only, absolute: Tmax >= 45 C = heat wave, >= 47 C = severe.
    Rule 1 is skipped when no normal is known. Returns the worse result or None."""
    flag = 0
    if normal_c is not None and tmax_c >= (30 if hilly else 40):
        dep = round(tmax_c - normal_c, 1)
        flag = 2 if dep > 6.4 else 1 if dep >= 4.5 else 0
    if not hilly:
        flag = max(flag, 2 if tmax_c >= 47 else 1 if tmax_c >= 45 else 0)
    return [None, "Heat wave", "Severe heat wave"][flag]


def imd_night_flag(tmax_c, tmin_c, tmin_normal_c):
    """IMD warm-night rule: only when Tmax >= 40 C; minimum-temperature departure
    4.5-6.4 C = warm night, > 6.4 C = very warm night. None if no normal."""
    if tmin_normal_c is None or tmax_c < 40:
        return None
    dep = round(tmin_c - tmin_normal_c, 1)
    return "Very warm night" if dep > 6.4 else "Warm night" if dep >= 4.5 else None


def _doy(date):
    """'YYYY-MM-DD' -> day index 0..364 on a fixed non-leap calendar (29 Feb counts as 28 Feb)."""
    m, d = int(date[5:7]), min(int(date[8:10]), 28 if date[5:7] == "02" else 31)
    return sum([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][:m - 1]) + d - 1


def daily_normals(records, window=7):
    """Climatology from {'YYYY-MM-DD': tmax}: for each calendar day, the mean of
    every year's Tmax within +-window days. Returns a function date -> normal (or None)."""
    sums, counts = [0.0] * 365, [0] * 365
    for date, v in records.items():
        if v is not None:
            i = _doy(date)
            sums[i] += v
            counts[i] += 1

    def normal(date):
        c = _doy(date)
        idx = [(c + k) % 365 for k in range(-window, window + 1)]
        n = sum(counts[i] for i in idx)
        return round(sum(sums[i] for i in idx) / n, 2) if n else None
    return normal


# NWS "Danger" band starts at a heat index of 103 F (39.4 C): "heat cramps or heat
# exhaustion likely, heat stroke possible with prolonged exposure and/or physical activity".
# IMD's colours describe discomfort for the public; for hard physical work we use this
# stricter line, because the person is generating heat as well as absorbing it.
WORK_LIMIT_C = 39.4


def hard_work_ok(t_c, rh):
    """Is this hour below the line for heavy outdoor work (in the shade)?"""
    return felt_c(t_c, rh) < WORK_LIMIT_C and hour_level(t_c, rh) < DANGER


def safer_windows(hours, ok, start=5, end=21):
    """Contiguous runs of daytime (05-21h) hours where ok[i] is True.
    Returns [(from, to_exclusive)]."""
    out, run = [], None
    for h, good in zip(hours, ok):
        good = good and start <= h < end
        if good and run is None:
            run = [h, h + 1]
        elif good:
            run[1] = h + 1
        elif run:
            out.append(tuple(run))
            run = None
    if run:
        out.append(tuple(run))
    return out


def summarize_day(hours, temps, rhs, normal_c=None, hilly=False, tmin_normal_c=None):
    """One day's worth of hourly readings -> summary dict.
    normal_c / tmin_normal_c: long-term normal Tmax / Tmin for this place and date, if known."""
    if not (len(hours) == len(temps) == len(rhs)) or not hours:
        raise ValueError("need equal-length, non-empty hourly lists")
    levels = [hour_level(t, r) for t, r in zip(temps, rhs)]
    work_ok = [hard_work_ok(t, r) for t, r in zip(temps, rhs)]
    tmax = max(temps)
    peak = max(levels)
    imd = imd_flag(tmax, normal_c, hilly)
    if imd:  # an official IMD heat wave is never shown as less than Danger
        peak = max(peak, 3 if imd.startswith("Severe") else DANGER)
    return {
        "tmax": round(tmax, 1),
        "tmin": round(min(temps), 1),
        "max_felt": round(max(felt_c(t, r) for t, r in zip(temps, rhs)), 1),
        "max_wet_bulb": round(max(wet_bulb_c(t, r) for t, r in zip(temps, rhs)), 1),
        "level": peak,
        "level_name": LEVELS[peak],
        "imd": imd,
        "departure": None if normal_c is None else round(tmax - normal_c, 1),
        "warm_night": imd_night_flag(tmax, min(temps), tmin_normal_c),
        "danger_hours": sum(lv >= DANGER for lv in levels),
        "no_hard_work_hours": work_ok.count(False),
        "safer_windows": safer_windows(hours, work_ok),
        "hourly_levels": levels,
        "hourly_work_ok": work_ok,
    }
