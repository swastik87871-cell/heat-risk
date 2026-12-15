from heatrisk import cli


def test_cli_prints_a_row_per_day(monkeypatch, capsys):
    hours = list(range(24))
    day = (hours, [30 + (12 if 10 <= h <= 16 else 0) for h in hours], [30] * 24)  # synthetic input
    monkeypatch.setattr(cli, "geocode", lambda name: {"name": "Testpur", "state": "X", "lat": 1, "lon": 2})
    monkeypatch.setattr(cli, "normals", lambda lat, lon: {"tmax": lambda d: 37.0, "tmin": lambda d: 24.0})
    monkeypatch.setattr(cli, "forecast", lambda lat, lon: {"2025-05-01": day, "2025-05-02": day})
    assert cli.main(["Testpur"]) is None
    out = capsys.readouterr().out
    assert "Testpur, X" in out and out.count("2025-05-0") == 2 and "+5.0" in out and "Heat wave + Warm night" in out


def test_cli_reports_network_failure(monkeypatch, capsys):
    def boom(*a):
        raise OSError("HTTP Error 429")
    monkeypatch.setattr(cli, "normals", boom)
    monkeypatch.setattr(cli, "forecast", boom)
    assert cli.main(["--lat", "1", "--lon", "2"]) == 1
    assert "429" in capsys.readouterr().err


def test_cli_json_output_is_clean_json(monkeypatch, capsys):
    import json
    hours = list(range(24))
    day = (hours, [30 + (12 if 10 <= h <= 16 else 0) for h in hours], [30] * 24)  # synthetic input
    monkeypatch.setattr(cli, "normals", lambda lat, lon: {"tmax": lambda d: 37.0, "tmin": lambda d: 24.0})
    monkeypatch.setattr(cli, "forecast", lambda lat, lon: {"2025-05-01": day})
    assert cli.main(["--lat", "1", "--lon", "2", "--json"]) is None
    out = json.loads(capsys.readouterr().out)
    assert out["days"][0]["date"] == "2025-05-01" and out["days"][0]["imd"] == "Heat wave"
