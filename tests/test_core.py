import json
import pathlib

import pytest

from heatrisk.core import (felt_c, heat_index_c, hour_level, imd_flag, safer_windows,
                           summarize_day, wet_bulb_c)
from heatrisk.sources import group_by_day, parse_nasa_power, parse_open_meteo

F2C = lambda f: (f - 32) * 5 / 9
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
    assert hour_level(48, 10) == 3


def test_humid_heat_above_31_wet_bulb_is_extreme():
    assert wet_bulb_c(36, 75) >= 31
    assert hour_level(36, 75) == 4


@pytest.mark.parametrize("tmax, flag", [(44.9, None), (45, "Heat wave"), (47, "Severe heat wave")])
def test_imd_absolute_rule(tmax, flag):
    assert imd_flag(tmax) == flag


def test_safer_windows_skip_night_and_danger():
    hours = list(range(24))
    levels = [0] * 9 + [3] * 9 + [2] * 6  # danger 09-18
    assert safer_windows(hours, levels) == [(5, 9), (18, 21)]


def test_imd_day_is_at_least_danger():
    s = summarize_day([12], [45.2], [5])
    assert s["imd"] == "Heat wave" and s["level"] >= 3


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


# --- shared vectors (the JS engine is tested against the same file) --------------
@pytest.mark.parametrize("c", VEC["hours"])
def test_vectors_hourly(c):
    assert heat_index_c(c["t"], c["rh"]) == pytest.approx(c["hi"], abs=1e-3)
    assert wet_bulb_c(c["t"], c["rh"]) == pytest.approx(c["tw"], abs=1e-3)
    assert hour_level(c["t"], c["rh"]) == c["level"]


def test_vectors_day():
    d = VEC["day"]
    s = summarize_day(d["hours"], d["temps"], d["rhs"])
    exp = d["expect"]
    assert s["level"] == exp["level"] and s["imd"] == exp["imd"]
    assert s["danger_hours"] == exp["danger_hours"] and s["hourly_levels"] == exp["hourly_levels"]
    assert [list(w) for w in s["safer_windows"]] == exp["safer_windows"]
