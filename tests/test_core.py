import json
import pathlib

import pytest

from heatrisk.core import (
    daily_normals,
    felt_c,
    hard_work_ok,
    heat_index_c,
    hour_level,
    imd_flag,
    imd_night_flag,
    safer_windows,
    summarize_day,
    wet_bulb_c,
)
from heatrisk.sources import group_by_day, parse_nasa_power, parse_open_meteo


def F2C(f):
    return (f - 32) * 5 / 9


VEC = json.loads((pathlib.Path(__file__).parent / "vectors.json").read_text())


# --- correctness against published reference values -------------------------
@pytest.mark.parametrize("t_f, rh, expected_f", [
    (90, 60, 100),   # NWS heat index chart
    (100, 50, 118),  # NWS heat index chart
    (96, 40, 101),   # NWS heat index chart
])
def test_heat_index_matches_nws_chart(t_f, rh, expected_f):
    got_f = heat_index_c(F2C(t_f), rh) * 9 / 5 + 32
    assert abs(got_f - expected_f) <= 1.5


def test_wet_bulb_matches_stull_paper_example():
    assert wet_bulb_c(20, 50) == pytest.approx(13.7, abs=0.05)  # Stull 2011, worked example


# --- our own rules ------------------------------------------------------------
def test_dry_heat_is_never_felt_below_air_temperature():
    assert heat_index_c(48, 10) < 48  # the regression under-reads dry heat...
    assert felt_c(48, 10) == 48       # ...so we floor it at air temperature
    assert hour_level(48, 10) == 2       # 46-55 C felt = IMD orange


def test_humid_heat_above_31_wet_bulb_is_extreme():
    assert wet_bulb_c(36, 75) >= 31
    assert hour_level(36, 75) == 3


@pytest.mark.parametrize("tmax, flag", [(44.9, None), (45, "Heat wave"), (47, "Severe heat wave")])
def test_imd_absolute_rule(tmax, flag):
    assert imd_flag(tmax) == flag


@pytest.mark.parametrize("tmax, normal, flag", [
    (44.0, 39.6, None),                # departure 4.4: not yet
    (44.0, 39.5, "Heat wave"),         # departure 4.5
    (44.0, 37.6, "Heat wave"),         # departure 6.4
    (44.0, 37.5, "Severe heat wave"),  # departure 6.5
    (39.9, 30.0, None),                # plains need Tmax >= 40 first
])
def test_imd_departure_rule(tmax, normal, flag):
    assert imd_flag(tmax, normal) == flag


def test_imd_hills_use_30_and_skip_absolute_rule():
    assert imd_flag(32, 26, hilly=True) == "Heat wave"
    assert imd_flag(46, None, hilly=True) is None


def test_daily_normals_window_and_leap_day():
    recs = {"2001-05-01": 40.0, "2002-05-03": 42.0, "2003-05-20": 50.0, "2004-02-29": 30.0, "2005-02-28": 32.0}
    n = daily_normals(recs, window=2)
    assert n("2024-05-02") == 41.0        # 1 May and 3 May, not 20 May
    assert n("2024-02-29") == 31.0        # leap day folds onto 28 Feb
    assert n("2024-09-01") is None        # no data near that date
    assert daily_normals({"2001-12-31": 10.0}, window=1)("2024-01-01") == 10.0  # wraps the year


def test_safer_windows_skip_night_and_unsafe_hours():
    hours = list(range(24))
    ok = [True] * 9 + [False] * 9 + [True] * 6  # unsafe 09-18
    assert safer_windows(hours, ok) == [(5, 9), (18, 21)]


def test_hard_work_line_is_stricter_than_the_day_colour():
    # 44 C dry: IMD colour is only yellow (Caution), but too hot for heavy work
    assert hour_level(44, 10) == 1
    assert not hard_work_ok(44, 10)
    assert hard_work_ok(33, 30)


@pytest.mark.parametrize("felt_c_value, level", [(35, 0), (35.1, 1), (45, 1), (45.1, 2), (55, 2), (55.1, 3)])
def test_imd_heat_index_bands(felt_c_value, level):
    # dry air (RH 5%): felt = air temperature, so this checks the band edges directly;
    # wet-bulb stays far below 31 C here
    assert felt_c(felt_c_value, 5) == felt_c_value
    assert hour_level(felt_c_value, 5) == level


def test_imd_day_is_at_least_danger():
    s = summarize_day([12], [45.2], [5])
    assert s["imd"] == "Heat wave" and s["level"] >= 2


def test_summarize_rejects_bad_input():
    with pytest.raises(ValueError):
        summarize_day([1, 2], [30], [50])


# --- parsing real API shapes ----------------------------------------------------
def test_group_by_day_skips_missing_values():
    d = group_by_day(["2025-05-01T00:00", "2025-05-01T01:00", "2025-05-02T00:00"], [30, None, 31], [50, 50, 40])
    assert list(d) == ["2025-05-01", "2025-05-02"] and d["2025-05-01"] == ([0], [30], [50])


def test_parse_open_meteo_shape():
    data = {"hourly": {"time": ["2025-05-01T13:00"], "temperature_2m": [41.0], "relative_humidity_2m": [20]}}
    assert parse_open_meteo(data)["2025-05-01"] == ([13], [41.0], [20])


def test_parse_nasa_power_shape_and_fill_value():
    data = {"header": {"fill_value": -999},
            "properties": {"parameter": {"T2M": {"2024052813": 48.5, "2024052814": -999},
                                         "RH2M": {"2024052813": 9.0, "2024052814": 9.0}}}}
    assert parse_nasa_power(data)["2024-05-28"] == ([13], [48.5], [9.0])


# --- shared vectors (the website's engine.js is tested against the same file) ----
@pytest.mark.parametrize("c", VEC["hours"])
def test_vectors_hourly(c):
    assert heat_index_c(c["t"], c["rh"]) == pytest.approx(c["hi"], abs=1e-3)
    assert wet_bulb_c(c["t"], c["rh"]) == pytest.approx(c["tw"], abs=1e-3)
    assert hour_level(c["t"], c["rh"]) == c["level"]


@pytest.mark.parametrize("c", VEC["imd"])
def test_vectors_imd(c):
    assert imd_flag(c["tmax"], c["normal"], c["hilly"]) == c["flag"]


def test_vectors_normals():
    n = daily_normals(VEC["normals"]["records"], VEC["normals"]["window"])
    for date, want in VEC["normals"]["expect"].items():
        assert n(date) == want


def test_vectors_day():
    d = VEC["day"]
    s = summarize_day(d["hours"], d["temps"], d["rhs"], normal_c=d["normal"], tmin_normal_c=d["tmin_normal"])
    assert s["warm_night"] == d["expect"]["warm_night"]
    assert s["departure"] == d["expect"]["departure"]
    exp = d["expect"]
    assert s["level"] == exp["level"] and s["imd"] == exp["imd"]
    assert s["danger_hours"] == exp["danger_hours"] and s["hourly_levels"] == exp["hourly_levels"]
    assert s["hourly_work_ok"] == exp["hourly_work_ok"] and s["no_hard_work_hours"] == exp["no_hard_work_hours"]
    assert [list(w) for w in s["safer_windows"]] == exp["safer_windows"]


def test_geocode_drops_places_outside_india(monkeypatch):
    from heatrisk import sources
    fake = {"results": [{"name": "Aurangabad", "admin1": "Punjab", "latitude": 33, "longitude": 72, "country_code": "PK"},
                        {"name": "Aurangabad", "admin1": "Bihar", "latitude": 24.7, "longitude": 84.4, "country_code": "IN"}]}
    seen = {}
    monkeypatch.setattr(sources, "_get_json", lambda url, timeout=30: seen.setdefault("url", url) and fake)
    assert sources.geocode("Aurangabad")["state"] == "Bihar"
    assert "countryCode=IN" in seen["url"]


@pytest.mark.parametrize("tmax, tmin, normal, flag", [
    (41, 30.0, 25.6, None),               # departure 4.4
    (41, 30.0, 25.5, "Warm night"),       # 4.5
    (41, 32.0, 25.6, "Warm night"),       # 6.4
    (41, 32.0, 25.5, "Very warm night"),  # 6.5
    (39.9, 35.0, 20.0, None),             # IMD only counts it when the day reached 40 C
    (45, 35.0, None, None),               # no normal, no verdict
])
def test_imd_warm_night_rule(tmax, tmin, normal, flag):
    assert imd_night_flag(tmax, tmin, normal) == flag
