"""CLI for geo-timezone-offline."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date

from . import __version__
from .core import estimate_offset, sunrise_sunset


def build_parser():
    p = argparse.ArgumentParser(
        prog="geo-timezone-offline", description="Offline timezone offset and solar times."
    )
    sub = p.add_subparsers(dest="command", required=True)
    off = sub.add_parser("offset", help="estimate UTC offset for lat,lon")
    off.add_argument("point")
    sun = sub.add_parser("sun", help="sunrise/sunset for lat,lon on a date")
    sun.add_argument("point")
    sun.add_argument("--date", default="2026-06-21")
    for cmd in (off, sun):
        cmd.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def _point(text):
    lat, _, lon = str(text).partition(",")
    return float(lat), float(lon)


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        lat, lon = _point(args.point)
        if args.command == "offset":
            result = estimate_offset(lat, lon)
        else:
            day = date.fromisoformat(args.date)
            result = sunrise_sunset(lat, lon, day)
        print(json.dumps(result, indent=2) if args.json else result)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
