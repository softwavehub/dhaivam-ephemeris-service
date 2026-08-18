"""Ashtakoot / Guna Milan: the classical 36-point Vedic marriage-compatibility
system. Tables cross-verified against multiple independent sources (see
project notes); two points had genuinely conflicting conventions across
sources - documented explicitly below rather than silently picked.
"""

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

# ---------------------------------------------------------------- 1. Varna
VARNA_OF_RASHI = {
    "Karka": "Brahmin", "Vrischika": "Brahmin", "Meena": "Brahmin",
    "Mesha": "Kshatriya", "Simha": "Kshatriya", "Dhanu": "Kshatriya",
    "Vrishabha": "Vaishya", "Kanya": "Vaishya", "Makara": "Vaishya",
    "Mithuna": "Shudra", "Tula": "Shudra", "Kumbha": "Shudra",
}
VARNA_RANK = {"Brahmin": 4, "Kshatriya": 3, "Vaishya": 2, "Shudra": 1}


def varna_score(groom_rashi, bride_rashi):
    g, b = VARNA_OF_RASHI[groom_rashi], VARNA_OF_RASHI[bride_rashi]
    return {"groom_varna": g, "bride_varna": b, "points": 1 if VARNA_RANK[g] >= VARNA_RANK[b] else 0, "max": 1}


# ---------------------------------------------------------------- 2. Vashya
VASHYA_OF_RASHI = {
    "Mesha": "Quadruped", "Vrishabha": "Quadruped", "Makara": "Quadruped",
    "Mithuna": "Human", "Kanya": "Human", "Tula": "Human", "Kumbha": "Human",
    "Karka": "Jalachara", "Meena": "Jalachara",
    "Simha": "Leo",
    "Vrischika": "Scorpio",
    "Dhanu": "Quadruped",  # first half classical exception omitted (degree-level nuance not modeled)
}
# Human/Jalachara cell corrected to 0.5 per a live AstroSage test case
# (Saravali-derived guess of 1 did not match; VedicAstroAPI showed 0 for the
# same pairing - the two commercial sources disagree with each other here,
# AstroSage's value used since it matched every other koota in the same test).
VASHYA_MATRIX = {  # [bride][groom]
    "Quadruped": {"Quadruped": 2, "Human": 0, "Jalachara": 0, "Leo": 0.5, "Scorpio": 0},
    "Human": {"Quadruped": 1, "Human": 2, "Jalachara": 0.5, "Leo": 0.5, "Scorpio": 1},
    "Jalachara": {"Quadruped": 0.5, "Human": 1, "Jalachara": 2, "Leo": 1, "Scorpio": 1},
    "Leo": {"Quadruped": 0, "Human": 0, "Jalachara": 0, "Leo": 2, "Scorpio": 0},
    "Scorpio": {"Quadruped": 1, "Human": 1, "Jalachara": 1, "Leo": 0, "Scorpio": 2},
}


def vashya_score(groom_rashi, bride_rashi):
    g, b = VASHYA_OF_RASHI[groom_rashi], VASHYA_OF_RASHI[bride_rashi]
    return {"groom_vashya": g, "bride_vashya": b, "points": VASHYA_MATRIX[b][g], "max": 2}


# ---------------------------------------------------------------- 3. Tara
MALEFIC_TARA_POSITIONS = {3, 5, 7}


def tara_score(groom_nak_index, bride_nak_index):
    def direction_points(from_idx, to_idx):
        count = ((to_idx - from_idx) % 27) + 1
        position = ((count - 1) % 9) + 1
        return 0 if position in MALEFIC_TARA_POSITIONS else 1.5

    groom_to_bride = direction_points(groom_nak_index, bride_nak_index)
    bride_to_groom = direction_points(bride_nak_index, groom_nak_index)
    return {"points": groom_to_bride + bride_to_groom, "max": 3}


# ---------------------------------------------------------------- 4. Yoni
YONI_OF_NAKSHATRA = {
    "Ashwini": "Horse", "Shatabhisha": "Horse",
    "Bharani": "Elephant", "Revati": "Elephant",
    "Pushya": "Sheep", "Krittika": "Sheep",
    "Rohini": "Serpent", "Mrigashira": "Serpent",
    "Mula": "Dog", "Ardra": "Dog",
    "Ashlesha": "Cat", "Punarvasu": "Cat",
    "Magha": "Rat", "Purva Phalguni": "Rat",
    "Uttara Phalguni": "Cow", "Uttara Bhadrapada": "Cow",
    "Swati": "Buffalo", "Hasta": "Buffalo",
    "Vishakha": "Tiger", "Chitra": "Tiger",
    "Jyeshtha": "Deer", "Anuradha": "Deer",
    "Purva Ashadha": "Monkey", "Shravana": "Monkey",
    "Purva Bhadrapada": "Lion", "Dhanishta": "Lion",
    "Uttara Ashadha": "Mongoose",
}
YONI_ORDER = ["Horse", "Elephant", "Sheep", "Serpent", "Dog", "Cat", "Rat", "Cow",
              "Buffalo", "Tiger", "Deer", "Monkey", "Mongoose", "Lion"]
YONI_MATRIX_ROWS = [
    [4, 2, 2, 3, 2, 2, 2, 1, 0, 1, 3, 3, 2, 1],
    [2, 4, 3, 3, 2, 2, 2, 2, 3, 1, 2, 3, 2, 0],
    [2, 3, 4, 2, 1, 2, 1, 3, 3, 1, 2, 0, 3, 1],
    [3, 3, 2, 4, 2, 1, 1, 1, 1, 2, 2, 2, 0, 2],
    [2, 2, 1, 2, 4, 2, 1, 2, 2, 1, 0, 2, 1, 1],
    [2, 2, 2, 1, 2, 4, 0, 2, 2, 1, 3, 3, 2, 1],
    [2, 2, 1, 1, 1, 0, 4, 2, 2, 2, 2, 2, 1, 2],
    [1, 2, 3, 1, 2, 2, 2, 4, 3, 0, 3, 2, 2, 1],
    [0, 3, 3, 1, 2, 2, 2, 3, 4, 1, 2, 2, 2, 1],
    [1, 1, 1, 2, 1, 1, 2, 0, 1, 4, 1, 1, 2, 1],
    [1, 2, 2, 2, 0, 3, 2, 3, 2, 1, 4, 2, 2, 1],
    [3, 3, 0, 2, 2, 3, 2, 2, 2, 1, 2, 4, 3, 2],
    [2, 2, 3, 0, 1, 2, 1, 2, 2, 2, 2, 3, 4, 2],
    [1, 0, 1, 2, 1, 1, 2, 1, 2, 1, 1, 2, 2, 4],
]
YONI_MATRIX = {bride: dict(zip(YONI_ORDER, row)) for bride, row in zip(YONI_ORDER, YONI_MATRIX_ROWS)}


def yoni_score(groom_nakshatra, bride_nakshatra):
    g, b = YONI_OF_NAKSHATRA[groom_nakshatra], YONI_OF_NAKSHATRA[bride_nakshatra]
    return {"groom_yoni": g, "bride_yoni": b, "points": YONI_MATRIX[b][g], "max": 4}


# ---------------------------------------------------------------- 5. Graha Maitri
RASHI_LORD = {
    "Mesha": "Mars", "Vrishabha": "Venus", "Mithuna": "Mercury", "Karka": "Moon",
    "Simha": "Sun", "Kanya": "Mercury", "Tula": "Venus", "Vrischika": "Mars",
    "Dhanu": "Jupiter", "Makara": "Saturn", "Kumbha": "Saturn", "Meena": "Jupiter",
}
FRIENDS = {
    "Sun": {"Moon", "Mars", "Jupiter"}, "Moon": {"Sun", "Mercury"},
    "Mars": {"Sun", "Moon", "Jupiter"}, "Mercury": {"Sun", "Venus"},
    "Jupiter": {"Sun", "Moon", "Mars"}, "Venus": {"Mercury", "Saturn"},
    "Saturn": {"Mercury", "Venus"},
}
ENEMIES = {
    "Sun": {"Venus", "Saturn"}, "Moon": set(),
    "Mars": {"Mercury"}, "Mercury": {"Moon"},
    "Jupiter": {"Mercury", "Venus"}, "Venus": {"Sun", "Moon"},
    "Saturn": {"Sun", "Moon", "Mars"},
}


def _relation(a, b):
    if b in FRIENDS[a]:
        return "friend"
    if b in ENEMIES[a]:
        return "enemy"
    return "neutral"


# Convention: half-point variant, confirmed against two independent live
# production tools (VedicAstroAPI and AstroSage both returned 0.5 for a
# neutral/enemy Moon-Saturn test case) - overrides the initial Saravali-only
# guess documented in research notes.
GRAHA_MAITRI_TABLE = {
    ("friend", "friend"): 5, ("friend", "neutral"): 4, ("neutral", "friend"): 4,
    ("neutral", "neutral"): 3, ("friend", "enemy"): 1, ("enemy", "friend"): 1,
    ("neutral", "enemy"): 0.5, ("enemy", "neutral"): 0.5, ("enemy", "enemy"): 0,
}


def graha_maitri_score(groom_rashi, bride_rashi):
    groom_lord, bride_lord = RASHI_LORD[groom_rashi], RASHI_LORD[bride_rashi]
    if groom_lord == bride_lord:
        return {"groom_lord": groom_lord, "bride_lord": bride_lord, "points": 5, "max": 5,
                "note": "same rashi lord"}
    rel_a = _relation(groom_lord, bride_lord)
    rel_b = _relation(bride_lord, groom_lord)
    points = GRAHA_MAITRI_TABLE[(rel_a, rel_b)]
    return {"groom_lord": groom_lord, "bride_lord": bride_lord, "points": points, "max": 5}


# ---------------------------------------------------------------- 6. Gana
GANA_OF_NAKSHATRA = {
    "Ashwini": "Deva", "Mrigashira": "Deva", "Punarvasu": "Deva", "Pushya": "Deva",
    "Hasta": "Deva", "Swati": "Deva", "Anuradha": "Deva", "Shravana": "Deva", "Revati": "Deva",
    "Bharani": "Manushya", "Rohini": "Manushya", "Ardra": "Manushya",
    "Purva Phalguni": "Manushya", "Uttara Phalguni": "Manushya", "Purva Ashadha": "Manushya",
    "Uttara Ashadha": "Manushya", "Purva Bhadrapada": "Manushya", "Uttara Bhadrapada": "Manushya",
    "Krittika": "Rakshasa", "Ashlesha": "Rakshasa", "Magha": "Rakshasa", "Chitra": "Rakshasa",
    "Vishakha": "Rakshasa", "Jyeshtha": "Rakshasa", "Mula": "Rakshasa",
    "Dhanishta": "Rakshasa", "Shatabhisha": "Rakshasa",
}

# Convention: Deva-Manushya (either direction) confirmed as full 6 points
# against a live AstroSage test case, overriding the initial asymmetric
# Saravali-derived guess (which gave 5 for Manushya-bride/Deva-groom).
# Rakshasa-involving cells are unconfirmed by direct evidence - kept as the
# asymmetric Saravali values pending further comparison.
GANA_MATRIX = {  # [bride][groom]
    "Deva": {"Deva": 6, "Manushya": 6, "Rakshasa": 0},
    "Manushya": {"Deva": 6, "Manushya": 6, "Rakshasa": 0},
    "Rakshasa": {"Deva": 1, "Manushya": 0, "Rakshasa": 6},
}


def gana_score(groom_nakshatra, bride_nakshatra):
    g, b = GANA_OF_NAKSHATRA[groom_nakshatra], GANA_OF_NAKSHATRA[bride_nakshatra]
    return {"groom_gana": g, "bride_gana": b, "points": GANA_MATRIX[b][g], "max": 6}


# ---------------------------------------------------------------- 7. Bhakoot
BHAKOOT_DOSHA_DISTANCES = {2, 5, 6, 8, 9, 12}


def bhakoot_score(groom_rashi_index, bride_rashi_index):
    dist_forward = ((groom_rashi_index - bride_rashi_index) % 12) + 1
    dist_backward = ((bride_rashi_index - groom_rashi_index) % 12) + 1
    dosha = dist_forward in BHAKOOT_DOSHA_DISTANCES or dist_backward in BHAKOOT_DOSHA_DISTANCES
    return {"points": 0 if dosha else 7, "max": 7, "dosha": dosha}


# ---------------------------------------------------------------- 8. Nadi
NADI_OF_NAKSHATRA = {
    "Ashwini": "Adi", "Ardra": "Adi", "Punarvasu": "Adi", "Uttara Phalguni": "Adi",
    "Hasta": "Adi", "Jyeshtha": "Adi", "Mula": "Adi", "Shatabhisha": "Adi",
    "Purva Bhadrapada": "Adi",
    "Bharani": "Madhya", "Mrigashira": "Madhya", "Pushya": "Madhya",
    "Purva Phalguni": "Madhya", "Chitra": "Madhya", "Anuradha": "Madhya",
    "Purva Ashadha": "Madhya", "Dhanishta": "Madhya", "Uttara Bhadrapada": "Madhya",
    "Krittika": "Antya", "Rohini": "Antya", "Ashlesha": "Antya", "Magha": "Antya",
    "Swati": "Antya", "Vishakha": "Antya", "Uttara Ashadha": "Antya",
    "Shravana": "Antya", "Revati": "Antya",
}


def nadi_score(groom_nakshatra, bride_nakshatra):
    g, b = NADI_OF_NAKSHATRA[groom_nakshatra], NADI_OF_NAKSHATRA[bride_nakshatra]
    same = g == b
    return {"groom_nadi": g, "bride_nadi": b, "points": 0 if same else 8, "max": 8, "dosha": same}


RASHI_ENGLISH = {
    "Mesha": "aries", "Vrishabha": "taurus", "Mithuna": "gemini", "Karka": "cancer",
    "Simha": "leo", "Kanya": "virgo", "Tula": "libra", "Vrischika": "scorpio",
    "Dhanu": "sagittarius", "Makara": "capricorn", "Kumbha": "aquarius", "Meena": "pisces",
}

# Short, generic per-koota topic labels (not chart-specific predictive text -
# same universal labels every source uses, e.g. "Nadi -> Health").
KOOTA_DESCRIPTIONS = {
    "varna": "Work", "vashya": "Dominance", "tara": "Destiny", "yoni": "Mentality",
    "graha_maitri": "Compatibility", "gana": "Guna Level", "bhakoot": "Love", "nadi": "Health",
}


def legacy_match_shape(groom_moon_lon, bride_moon_lon):
    """Shaped to match VedicAstroAPI's matching/ashtakoot response, so
    existing Laravel/Blade code needs zero changes."""
    m = full_match(groom_moon_lon, bride_moon_lon)
    k = m["kootas"]

    groom_rashi = RASHIS[int(groom_moon_lon // 30) % 12]
    bride_rashi = RASHIS[int(bride_moon_lon // 30) % 12]

    response = {
        "varna": {
            "boy_varna": k["varna"]["groom_varna"], "girl_varna": k["varna"]["bride_varna"],
            "varna": k["varna"]["points"], "full_score": k["varna"]["max"],
            "name": "Varna", "description": KOOTA_DESCRIPTIONS["varna"],
        },
        "vasya": {
            "boy_vasya": k["vashya"]["groom_vashya"], "girl_vasya": k["vashya"]["bride_vashya"],
            "boy_rasi": groom_rashi, "girl_rasi": bride_rashi,
            "vasya": k["vashya"]["points"], "full_score": k["vashya"]["max"],
            "name": "Vasya", "description": KOOTA_DESCRIPTIONS["vashya"],
        },
        "tara": {
            "tara": k["tara"]["points"], "full_score": k["tara"]["max"],
            "name": "Tara", "description": KOOTA_DESCRIPTIONS["tara"],
        },
        "yoni": {
            "boy_yoni": k["yoni"]["groom_yoni"], "girl_yoni": k["yoni"]["bride_yoni"],
            "yoni": k["yoni"]["points"], "full_score": k["yoni"]["max"],
            "name": "Yoni", "description": KOOTA_DESCRIPTIONS["yoni"],
        },
        "grahamaitri": {
            "boy_lord": k["graha_maitri"]["groom_lord"], "girl_lord": k["graha_maitri"]["bride_lord"],
            "grahamaitri": k["graha_maitri"]["points"], "full_score": k["graha_maitri"]["max"],
            "name": "Rasi AdhiPathi", "description": KOOTA_DESCRIPTIONS["graha_maitri"],
        },
        "gana": {
            "boy_gana": k["gana"]["groom_gana"], "girl_gana": k["gana"]["bride_gana"],
            "gana": k["gana"]["points"], "full_score": k["gana"]["max"],
            "name": "Gana", "description": KOOTA_DESCRIPTIONS["gana"],
        },
        "bhakoot": {
            "boy_rasi_name": RASHI_ENGLISH[groom_rashi], "girl_rasi_name": RASHI_ENGLISH[bride_rashi],
            "bhakoot": k["bhakoot"]["points"], "full_score": k["bhakoot"]["max"],
            "name": "Rasi", "description": KOOTA_DESCRIPTIONS["bhakoot"],
        },
        "nadi": {
            "boy_nadi": k["nadi"]["groom_nadi"], "girl_nadi": k["nadi"]["bride_nadi"],
            "nadi": k["nadi"]["points"], "full_score": k["nadi"]["max"],
            "name": "Nadi", "description": KOOTA_DESCRIPTIONS["nadi"],
        },
        "score": m["total_points"],
        "bot_response": f"Your score as per ashtakoot match is {m['total_points']} out of 36",
    }
    return {"status": 200, "response": response}


def full_match(groom_moon_lon, bride_moon_lon):
    groom_rashi = RASHIS[int(groom_moon_lon // 30) % 12]
    bride_rashi = RASHIS[int(bride_moon_lon // 30) % 12]
    groom_rashi_idx = int(groom_moon_lon // 30) % 12
    bride_rashi_idx = int(bride_moon_lon // 30) % 12

    span = 360.0 / 27.0
    groom_nak_idx = int(groom_moon_lon // span) % 27
    bride_nak_idx = int(bride_moon_lon // span) % 27
    groom_nakshatra = NAKSHATRAS[groom_nak_idx]
    bride_nakshatra = NAKSHATRAS[bride_nak_idx]

    kootas = {
        "varna": varna_score(groom_rashi, bride_rashi),
        "vashya": vashya_score(groom_rashi, bride_rashi),
        "tara": tara_score(groom_nak_idx, bride_nak_idx),
        "yoni": yoni_score(groom_nakshatra, bride_nakshatra),
        "graha_maitri": graha_maitri_score(groom_rashi, bride_rashi),
        "gana": gana_score(groom_nakshatra, bride_nakshatra),
        "bhakoot": bhakoot_score(groom_rashi_idx, bride_rashi_idx),
        "nadi": nadi_score(groom_nakshatra, bride_nakshatra),
    }
    total_points = sum(k["points"] for k in kootas.values())
    total_max = sum(k["max"] for k in kootas.values())

    return {
        "kootas": kootas,
        "total_points": total_points,
        "total_max": total_max,
        "conventions_used": {
            "graha_maitri": "Half-point convention (5/4/3/1/0.5/0), confirmed against live "
                             "VedicAstroAPI and AstroSage test cases",
            "gana": "Deva-Manushya = full 6 points (either direction), confirmed against a live "
                    "AstroSage test case; Rakshasa-involving cells remain provisional (asymmetric, unconfirmed)",
            "vashya": "Human/Jalachara = 0.5, confirmed against a live AstroSage test case "
                      "(VedicAstroAPI disagreed with 0 for the same pairing)",
            "bhakoot": "Confirmed correct (0/dosha for a 6-8 relationship) against a live AstroSage "
                       "test case; VedicAstroAPI gave a conflicting result (7/no dosha) for the same pairing",
        },
    }
