#!/usr/bin/env python3
"""Kundali matching (Ashtakoot / Guna Milan) entry point.

Reads one JSON object from stdin:
{"boy": {"date":"YYYY-MM-DD","time":"HH:MM","tz_offset":5.5,"lat":..,"lon":..},
 "girl": {...same shape...}}
"""
import sys
import json
import swisseph as swe
from ashtakoot import full_match, legacy_match_shape


def moon_longitude(person):
    year, month, day = (int(x) for x in person["date"].split("-"))
    hour, minute = (int(x) for x in person["time"].split(":"))
    tz_offset = float(person.get("tz_offset", 5.5))
    ut_hour = hour + minute / 60.0 - tz_offset
    jd = swe.julday(year, month, day, ut_hour)
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    pos, _ = swe.calc_ut(jd, swe.MOON, swe.FLG_SIDEREAL | swe.FLG_SPEED)
    return pos[0]


def main():
    payload = json.loads(sys.stdin.read())
    boy_moon = moon_longitude(payload["boy"])
    girl_moon = moon_longitude(payload["girl"])
    result = {
        "raw": full_match(boy_moon, girl_moon),
        "legacy_ashtakoot": legacy_match_shape(boy_moon, girl_moon),
        "source": "https://github.com/softwavehub/dhaivam-ephemeris-service",
    }
    print(json.dumps(result))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"error": str(exc)}))
        sys.exit(1)
