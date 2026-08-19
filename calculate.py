#!/usr/bin/env python3
"""Vedic (sidereal, Lahiri ayanamsa) birth-chart calculator built on Swiss Ephemeris.

Reads one JSON object from stdin: {"date":"YYYY-MM-DD","time":"HH:MM","tz_offset":5.5,"lat":..,"lon":..}
Writes one JSON object to stdout with raw planetary longitudes plus derived
rashi/nakshatra/pada for each body, and the sidereal ascendant.
"""
import sys
import json
from datetime import datetime
import swisseph as swe
from panchang import panchang_of
from dasha import mahadasha_sequence, antardasha_sequence, birth_lord_and_balance, years_to_ymd, current_dasha_at, legacy_dasha_shape
from doshas import all_doshas, legacy_dosha_shape
from varjyam import varjyam_of
import legacy_adapter

RASHIS = [
    "Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya",
    "Tula", "Vrischika", "Dhanu", "Makara", "Kumbha", "Meena",
]

NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati",
]

PLANETS = {
    "sun": swe.SUN, "moon": swe.MOON, "mercury": swe.MERCURY, "venus": swe.VENUS,
    "mars": swe.MARS, "jupiter": swe.JUPITER, "saturn": swe.SATURN,
    "rahu": swe.MEAN_NODE,
}


def rashi_of(longitude):
    return RASHIS[int(longitude // 30) % 12]


def nakshatra_of(longitude):
    span = 360.0 / 27.0  # 13d20m
    index = int(longitude // span) % 27
    pada = int((longitude % span) // (span / 4)) + 1
    return NAKSHATRAS[index], pada


def main():
    raw = sys.stdin.read()
    payload = json.loads(raw)

    year, month, day = (int(x) for x in payload["date"].split("-"))
    hour, minute = (int(x) for x in payload["time"].split(":"))
    tz_offset = float(payload.get("tz_offset", 5.5))
    lat = float(payload["lat"])
    lon = float(payload["lon"])

    ut_hour = hour + minute / 60.0 - tz_offset
    jd = swe.julday(year, month, day, ut_hour)

    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    ayanamsa = swe.get_ayanamsa_ut(jd)

    bodies = {}
    for name, code in PLANETS.items():
        pos, _ = swe.calc_ut(jd, code, swe.FLG_SIDEREAL | swe.FLG_SPEED)
        longitude = pos[0]
        nak, pada = nakshatra_of(longitude)
        bodies[name] = {
            "longitude": round(longitude, 6),
            "retrograde": pos[3] < 0,
            "rashi": rashi_of(longitude),
            "nakshatra": nak,
            "pada": pada,
        }

    # Ketu is always exactly opposite Rahu
    rahu_lon = bodies["rahu"]["longitude"]
    ketu_lon = (rahu_lon + 180.0) % 360.0
    nak, pada = nakshatra_of(ketu_lon)
    bodies["ketu"] = {
        "longitude": round(ketu_lon, 6),
        "retrograde": True,
        "rashi": rashi_of(ketu_lon),
        "nakshatra": nak,
        "pada": pada,
    }

    cusps, ascmc = swe.houses_ex(jd, lat, lon, b"P", swe.FLG_SIDEREAL)
    asc_lon = ascmc[0]
    nak, pada = nakshatra_of(asc_lon)
    ascendant = {
        "longitude": round(asc_lon, 6),
        "rashi": rashi_of(asc_lon),
        "nakshatra": nak,
        "pada": pada,
    }

    birth_dt = datetime(year, month, day, hour, minute)
    panchang = panchang_of(bodies["sun"]["longitude"], bodies["moon"]["longitude"], birth_dt.weekday())

    try:
        panchang["varjyam"] = varjyam_of(year, month, day, hour, minute, tz_offset, lat, lon)
    except Exception:
        panchang["varjyam"] = None

    birth_lord, balance_years = birth_lord_and_balance(bodies["moon"]["longitude"])
    maha_sequence = mahadasha_sequence(bodies["moon"]["longitude"], birth_dt, cycles=2)
    current_maha = maha_sequence[0]
    current_antardashas = antardasha_sequence(
        current_maha["lord"], current_maha["start"],
        current_maha["duration"]["years"]
        + current_maha["duration"]["months"] / 12.0
        + current_maha["duration"]["days"] / 365.25636,
    )

    current_period = current_dasha_at(maha_sequence, datetime.utcnow()) or current_maha

    result = {
        "julian_day": jd,
        "ayanamsa_lahiri": round(ayanamsa, 6),
        "ascendant": ascendant,
        "planets": bodies,
        "house_cusps": [round(c, 6) for c in cusps[1:13]],
        "panchang": panchang,
        "doshas": all_doshas(bodies, asc_lon),
        "dasha": {
            "birth_balance": {
                "lord": birth_lord,
                "duration": years_to_ymd(balance_years),
            },
            "mahadasha_sequence": maha_sequence,
            "current_mahadasha_antardashas": current_antardashas,
        },
        "legacy_dasha": legacy_dasha_shape(bodies["moon"]["longitude"], birth_dt),
        "legacy_doshas": legacy_dosha_shape(bodies, asc_lon),
        "legacy_planet_details": legacy_adapter.build(
            bodies, ascendant, asc_lon, birth_dt, jd, ayanamsa, panchang,
            lat, lon, tz_offset, birth_lord, current_period["lord"],
        ),
    }
    print(json.dumps(result))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - single top-level error boundary for a CLI tool
        print(json.dumps({"error": str(exc)}))
        sys.exit(1)
