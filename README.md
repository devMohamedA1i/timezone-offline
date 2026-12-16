# geo-timezone-offline

Lightweight coordinate-to-UTC-offset estimator (regional boxes + longitude bands) and NOAA-style solar sunrise/sunset calculator. Written in Python for geospatial geometry, spatial indexing, and routing, it runs locally and its test suite is fully testable offline.

## Problem

Without a tz database, offset estimation needs honest approximations: known single-zone regions first, longitude bands elsewhere, plus solar position math.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Estimate an offset:

```bash
geo-timezone-offline offset "28.6,77.2" --json
```

3. Sunrise/sunset:

```bash
geo-timezone-offline sun "51.5,0" --date 2026-06-21 --json
```

## Architecture

Regional boxes cover fractional/single-zone countries (India +5:30, China +8, Japan +9, Tehran +4:30, …); elsewhere offset is `round(lon/15)`. Solar times use declination + hour-angle with an equation-of-time correction; polar day/night return explicit markers.

## Usage

```python
from geo_timezone_offline import estimate_offset, sunrise_sunset

print(estimate_offset(28.6, 77.2)["offset_hours"])
```

CLI commands: `offset LAT,LON` and `sun LAT,LON [--date YYYY-MM-DD]`, each with `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
