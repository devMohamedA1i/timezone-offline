import json
from datetime import date

from geo_timezone_offline import estimate_offset, sunrise_sunset
from geo_timezone_offline.cli import main


def test_regional_offsets():
    assert estimate_offset(28.6, 77.2)["offset_hours"] == 5.5  # Delhi
    assert estimate_offset(31.2, 121.5)["offset_hours"] == 8.0  # Shanghai
    assert estimate_offset(0, 0)["method"] == "longitude-band"
    assert estimate_offset(51.5, -0.12)["offset_hours"] in (0.0, 1.0)


def test_summer_day_longer_than_winter():
    summer = sunrise_sunset(51.5, 0, date(2026, 6, 21))
    winter = sunrise_sunset(51.5, 0, date(2026, 12, 21))
    assert summer["day_length_hours"] > winter["day_length_hours"] + 4
    assert summer["sunrise"] < summer["sunset"]


def test_cli(capsys):
    assert main(["offset", "28.6,77.2", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["offset_hours"] == 5.5
