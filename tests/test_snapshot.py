import datetime as dt

import pytest

from scripts.snapshot import build


def fake_forecast(peak):  # synthetic test input, not weather
    time = [f"2025-05-0{d}T{h:02d}:00" for d in (1, 2, 3, 4) for h in range(24)]
    temp = [30 + (peak - 30) * (10 <= int(t[11:13]) <= 16) for t in time]
    return {"hourly": {"time": time, "temperature_2m": temp, "relative_humidity_2m": [20] * len(time)}}


def test_snapshot_sorts_hottest_first_and_keeps_3_days():
    cities = [{"name": "Mild", "state": "A", "lat": 1, "lon": 1}, {"name": "Hot", "state": "B", "lat": 2, "lon": 2}]
    snap = build([fake_forecast(33), fake_forecast(47)], cities, now=dt.datetime(2025, 5, 1, tzinfo=dt.timezone.utc))
    assert [c["name"] for c in snap["cities"]] == ["Hot", "Mild"]
    hot = snap["cities"][0]
    assert len(hot["days"]) == 3 and hot["days"][0]["imd"] == "Severe heat wave" and hot["days"][0]["level"] == 3
    assert snap["generated_utc"] == "2025-05-01T00:00Z"


def test_snapshot_needs_one_response_per_city():
    with pytest.raises(ValueError):
        build([fake_forecast(33)], [{"name": "A", "state": "", "lat": 0, "lon": 0}] * 2)


def test_snapshot_ties_broken_by_number_of_hot_days():
    cities = [{"name": "A", "state": "S", "lat": 0, "lon": 0}, {"name": "B", "state": "S", "lat": 0, "lon": 0}]
    one_hot = fake_forecast(40)
    many_hot = fake_forecast(40)
    # A: only the first day is hot; B: all days hot. Same peak, so B must come first.
    n = len(one_hot["hourly"]["temperature_2m"])
    one_hot["hourly"]["temperature_2m"] = one_hot["hourly"]["temperature_2m"][:24] + [20] * (n - 24)
    snap = build([one_hot, many_hot], cities=cities)
    assert [c["name"] for c in snap["cities"]] == ["B", "A"]
