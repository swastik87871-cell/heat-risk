"""Heat-stress maths. Pure functions, no network, so every rule is testable.

Sources for every number here are in HOW_IT_WORKS.md.
"""
import math

LEVELS = ["Low", "Caution", "High", "Danger", "Extreme"]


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
    """0..4 risk level for one hour: the worse of the felt-temperature band and
    the wet-bulb band."""
    f = felt_c(t_c, rh)
    # NWS heat-index bands, converted: 80/90/103/125 F = 26.7/32.2/39.4/51.7 C
    by_felt = 0 if f < 26.7 else 1 if f < 32.2 else 2 if f < 39.4 else 3 if f < 51.7 else 4
    tw = wet_bulb_c(t_c, rh)
    # ~31 C wet-bulb: where young healthy adults lost heat balance in lab tests
    # (Vecellio et al. 2022). Above it we always say Extreme.
    by_wet = 4 if tw >= 31 else 0
    return max(by_felt, by_wet)


def imd_flag(tmax_c):
    """IMD's absolute-temperature rule for the plains: >=45 C heat wave,
    >=47 C severe heat wave. (IMD's other rule needs the station's 30-year
    normal, which we do not have; see limits in README.)"""
    if tmax_c >= 47:
        return "Severe heat wave"
    if tmax_c >= 45:
        return "Heat wave"
    return None


def safer_windows(hours, levels, start=5, end=21, max_level=2):
    """Contiguous runs of daytime (05-21h) hours below Danger (level <= 2).
    hours: list of hour-of-day ints, levels: same length. Returns [(from, to_exclusive)]."""
    out, run = [], None
    for h, lv in zip(hours, levels):
        ok = start <= h < end and lv <= max_level
        if ok and run is None:
            run = [h, h + 1]
        elif ok:
            run[1] = h + 1
        elif run:
            out.append(tuple(run))
            run = None
    if run:
        out.append(tuple(run))
    return out


def summarize_day(hours, temps, rhs):
    """One day's worth of hourly readings -> summary dict."""
    if not (len(hours) == len(temps) == len(rhs)) or not hours:
        raise ValueError("need equal-length, non-empty hourly lists")
    levels = [hour_level(t, r) for t, r in zip(temps, rhs)]
    tmax = max(temps)
    peak = max(levels)
    imd = imd_flag(tmax)
    if imd:  # an official IMD heat wave is never shown as less than Danger
        peak = max(peak, 4 if imd.startswith("Severe") else 3)
    return {
        "tmax": round(tmax, 1),
        "tmin": round(min(temps), 1),
        "max_felt": round(max(felt_c(t, r) for t, r in zip(temps, rhs)), 1),
        "max_wet_bulb": round(max(wet_bulb_c(t, r) for t, r in zip(temps, rhs)), 1),
        "level": peak,
        "level_name": LEVELS[peak],
        "imd": imd,
        "danger_hours": sum(lv >= 3 for lv in levels),
        "safer_windows": safer_windows(hours, levels),
        "hourly_levels": levels,
    }
