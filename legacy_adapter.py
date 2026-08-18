"""Builds a response shaped exactly like VedicAstroAPI's `planet-details`
endpoint, so existing Laravel/Flutter code that already parses that shape
needs zero changes. Only fields we can compute with real confidence are
filled in; fields with no verified source (Ghataka Chakra, lucky-* trivia)
are intentionally left null/empty rather than guessed.
"""
from hora import day_lord_of, sunrise_sunset_and_hora

ZODIAC_LORDS = {
    "Mesha": "Mars", "Vrishabha": "Venus", "Mithuna": "Mercury", "Karka": "Moon",
    "Simha": "Sun", "Kanya": "Mercury", "Tula": "Venus", "Vrischika": "Mars",
    "Dhanu": "Jupiter", "Makara": "Saturn", "Kumbha": "Saturn", "Meena": "Jupiter",
}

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

NAKSHATRA_LORDS_CYCLE = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]

FULL_NAMES = ["Ascendant", "Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
PLANET_KEYS = [None, "sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"]


def _house_of(longitude, asc_lon):
    return int(((longitude - asc_lon) % 360.0) // 30.0) + 1


def _nakshatra_progress_percent(longitude):
    span = 360.0 / 27.0
    return round(((longitude % span) / span) * 100.0, 4)


def _body_entry(longitude, asc_lon):
    rashi_index = int(longitude // 30) % 12
    span = 360.0 / 27.0
    nak_index = int(longitude // span) % 27
    pada = int((longitude % span) // (span / 4)) + 1
    rashi = RASHIS[rashi_index]
    nakshatra = NAKSHATRAS[nak_index]
    return {
        "progress_in_percentage": _nakshatra_progress_percent(longitude),
        "rasi_no": rashi_index + 1,
        "zodiac": rashi,
        "house": _house_of(longitude, asc_lon),
        "nakshatra": nakshatra,
        "nakshatra_lord": NAKSHATRA_LORDS_CYCLE[nak_index % 9],
        "nakshatra_pada": pada,
        "nakshatra_no": nak_index + 1,
        "zodiac_lord": ZODIAC_LORDS[rashi],
        "local_degree": round(longitude % 30.0, 6),
        "global_degree": round(longitude, 6),
    }


def build(bodies, ascendant, asc_lon, birth_dt, jd, ayanamsa, panchang, lat, lon, tz_offset,
          birth_dasa_lord, current_dasa_lord):
    response = {}

    asc_entry = _body_entry(asc_lon, asc_lon)
    asc_entry["full_name"] = "Ascendant"
    response["0"] = asc_entry

    for i in range(1, 10):
        key = PLANET_KEYS[i]
        entry = _body_entry(bodies[key]["longitude"], asc_lon)
        entry["full_name"] = FULL_NAMES[i]
        entry["is_combust"] = False  # combustion requires Sun-proximity rules not yet implemented
        entry["retro"] = bodies[key]["retrograde"]
        response[str(i)] = entry

    response["birth_dasa"] = birth_dasa_lord
    response["current_dasa"] = current_dasa_lord
    response["birth_dasa_time"] = None
    response["current_dasa_time"] = None

    # No verified source for these decorative associations - left empty
    # rather than guessed, per explicit instruction not to fabricate data.
    response["lucky_gem"] = []
    response["lucky_num"] = []
    response["lucky_colors"] = []
    response["lucky_letters"] = []
    response["lucky_name_start"] = []

    response["rasi"] = ascendant["rashi"]
    response["nakshatra"] = bodies["moon"]["nakshatra"]
    response["nakshatra_pada"] = bodies["moon"]["pada"]

    sun_hora = sunrise_sunset_and_hora(jd, birth_dt, lat, lon, tz_offset)
    response["panchang"] = {
        "ayanamsa": round(ayanamsa, 6),
        "ayanamsa_name": "Lahiri",
        "day_of_birth": panchang["vaara"],
        "day_lord": day_lord_of(birth_dt.weekday()),
        "hora_lord": sun_hora["hora_lord"],
        "sunrise_at_birth": sun_hora["sunrise_at_birth"],
        "sunset_at_birth": sun_hora["sunset_at_birth"],
        "karana": panchang["karana"]["name"],
        "yoga": panchang["yoga"]["name"],
        "tithi": panchang["tithi"]["name"],
    }

    # Ghataka Chakra: not implemented - no verified complete reference table
    # for all 12 signs was found. Left null rather than guessed.
    response["ghatka_chakra"] = None

    return {"status": 200, "response": response}
