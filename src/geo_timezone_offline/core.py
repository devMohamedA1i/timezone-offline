"""Offline coordinate-to-UTC-offset estimation and solar sunrise/sunset."""

from __future__ import annotations

import math
from datetime import time

# Notable single-zone / fractional entities as (min_lat, min_lon, max_lat, max_lon, offset)
REGIONS = [
    (18.0, 73.0, 37.0, 97.0, 5.5, "Asia/Kolkata"),
    (18.0, 78.0, 54.0, 135.0, 8.0, "Asia/Shanghai"),
    (24.0, 67.0, 43.0, 75.0, 5.0, "Asia/Karachi"),
    (25.0, 44.0, 42.0, 63.0, 4.5, "Asia/Tehran"),
    (31.0, 129.0, 46.0, 146.0, 9.0, "Asia/Tokyo"),
    (33.0, 129.0, 39.0, 142.0, 9.0, "Asia/Seoul"),
    (-39.0, 113.0, -10.0, 154.0, 10.0, "Australia/Sydney"),
    (-46.0, 166.0, -34.0, 179.0, 12.0, "Pacific/Auckland"),
    (49.0, -125.0, 72.0, -60.0, -5.0, "America/Toronto"),
    (39.0, -125.0, 49.0, -66.0, -6.0, "America/Chicago"),
    (25.0, -125.0, 39.0, -66.0, -7.0, "America/Denver"),
    (32.0, -125.0, 42.0, -114.0, -8.0, "America/Los_Angeles"),
    (35.0, -10.0, 70.0, 40.0, 1.0, "Europe/London"),
    (36.0, -10.0, 70.0, 45.0, 1.0, "Europe/Paris"),
    (36.0, 10.0, 47.0, 30.0, 2.0, "Europe/Athens"),
    (-35.0, 17.0, -12.0, 36.0, 2.0, "Africa/Johannesburg"),
    (-5.0, -80.0, 12.0, -35.0, -3.0, "America/Sao_Paulo"),
]


def estimate_offset(lat, lon):
    lat, lon = float(lat), float(lon)
    for min_lat, min_lon, max_lat, max_lon, offset, name in REGIONS:
        if min_lat <= lat <= max_lat and min_lon <= lon <= max_lon:
            return {"offset_hours": offset, "zone_hint": name, "method": "regional-box"}
    offset = round(lon / 15)
    offset = max(-12, min(14, offset))
    return {
        "offset_hours": float(offset),
        "zone_hint": f"Etc/GMT{offset:+d}" if offset else "Etc/UTC",
        "method": "longitude-band",
    }


def solar_declination(day_of_year):
    return -23.44 * math.cos(math.radians(360 / 365 * (day_of_year + 10)))


def sunrise_sunset(lat, lon, day, offset_hours=None):
    """NOAA-style sunrise/sunset approximation (solar noon based)."""
    if offset_hours is None:
        offset_hours = estimate_offset(lat, lon)["offset_hours"]
    decl = solar_declination(day.timetuple().tm_yday)
    lat_rad, decl_rad = math.radians(lat), math.radians(decl)
    cos_hour = -math.tan(lat_rad) * math.tan(decl_rad)
    if cos_hour < -1:
        return {
            "polar": "day",
            "sunrise": None,
            "sunset": None,
            "day_length_hours": 24.0,
            "solar_noon": None,
        }
    if cos_hour > 1:
        return {
            "polar": "night",
            "sunrise": None,
            "sunset": None,
            "day_length_hours": 0.0,
            "solar_noon": None,
        }
    hour_angle_deg = math.degrees(math.acos(cos_hour))
    day_length = 2 * hour_angle_deg / 15
    # equation of time approximation (minutes)
    b = 2 * math.pi * (day.timetuple().tm_yday - 81) / 364
    eot = 9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)
    solar_noon_utc_min = 720 - 4 * float(lon) - eot
    sunrise_utc_min = solar_noon_utc_min - hour_angle_deg * 4
    sunset_utc_min = solar_noon_utc_min + hour_angle_deg * 4

    def to_local(minutes_utc):
        total = (minutes_utc + offset_hours * 60) % 1440
        return time(int(total // 60), int(total % 60))

    return {
        "polar": None,
        "sunrise": to_local(sunrise_utc_min).strftime("%H:%M"),
        "sunset": to_local(sunset_utc_min).strftime("%H:%M"),
        "solar_noon": to_local(solar_noon_utc_min).strftime("%H:%M"),
        "day_length_hours": round(day_length, 3),
        "declination_deg": round(decl, 3),
        "offset_hours": offset_hours,
    }


def local_time_at(lat, lon, utc_dt):
    estimate = estimate_offset(lat, lon)
    offset = estimate["offset_hours"]
    local = utc_dt + __import__("datetime").timedelta(hours=float(offset))
    return {**estimate, "local_time": local.isoformat()}
