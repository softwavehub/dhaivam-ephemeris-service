"""Dosha checks derived from planetary house positions relative to the ascendant.

Only rules with unambiguous, widely-agreed classical definitions are implemented
with full confidence (Mangal, Kaal Sarp). Pitra Dosha varies by tradition; the
version here is the most commonly cited simplified rule and is explicitly
labeled as such rather than presented as definitive.
"""

MANGAL_HOUSES = {1, 2, 4, 7, 8, 12}


def house_of(planet_lon, asc_lon):
    return int(((planet_lon - asc_lon) % 360.0) // 30.0) + 1


def mangal_dosha(planets, asc_lon):
    mars_house_from_lagna = house_of(planets["mars"]["longitude"], asc_lon)
    mars_house_from_moon = house_of(planets["mars"]["longitude"], planets["moon"]["longitude"])
    from_lagna = mars_house_from_lagna in MANGAL_HOUSES
    from_moon = mars_house_from_moon in MANGAL_HOUSES
    return {
        "present": from_lagna or from_moon,
        "present_from_lagna": from_lagna,
        "present_from_moon": from_moon,
        "mars_house_from_lagna": mars_house_from_lagna,
        "mars_house_from_moon": mars_house_from_moon,
        "basis": "Mars in houses 1, 2, 4, 7, 8, or 12 from the ascendant (Lagna) or from the Moon.",
    }


def kaal_sarp_dosha(planets, rahu_lon, ketu_lon):
    classical = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn"]

    def forward_span(lon):
        return (lon - rahu_lon) % 360.0

    ketu_span = forward_span(ketu_lon)  # always 180
    spans = [forward_span(planets[p]["longitude"]) for p in classical]
    all_between_rahu_ketu = all(s < ketu_span for s in spans)
    all_between_ketu_rahu = all(s > ketu_span for s in spans)
    present = all_between_rahu_ketu or all_between_ketu_rahu

    return {
        "present": present,
        "basis": "All seven classical planets fall on one side of the Rahu-Ketu axis.",
    }


def pitra_dosha_simplified(planets, asc_lon):
    """Commonly cited simplified rule: Sun conjunct/aspected by Rahu or Ketu
    (same sign), or Rahu/Ketu occupying the 9th house from the ascendant.
    Pitra Dosha rules vary meaningfully across traditions/texts — treat this
    as an approximation, not a definitive classical ruling."""
    sun_sign = int(planets["sun"]["longitude"] // 30)
    rahu_sign = int(planets["rahu"]["longitude"] // 30)
    ketu_sign = int(planets["ketu"]["longitude"] // 30)
    sun_conjunct_node = sun_sign in (rahu_sign, ketu_sign)

    rahu_house = house_of(planets["rahu"]["longitude"], asc_lon)
    ketu_house = house_of(planets["ketu"]["longitude"], asc_lon)
    node_in_9th = 9 in (rahu_house, ketu_house)

    return {
        "present": sun_conjunct_node or node_in_9th,
        "sun_conjunct_rahu_or_ketu": sun_conjunct_node,
        "rahu_or_ketu_in_9th_house": node_in_9th,
        "basis": "Simplified heuristic (Sun conjunct Rahu/Ketu, or a node in the 9th house). "
                 "Pitra Dosha definitions vary by tradition — treat as approximate, not definitive.",
        "confidence": "approximate",
    }


def all_doshas(planets, asc_lon):
    return {
        "mangal_dosha": mangal_dosha(planets, asc_lon),
        "kaal_sarp_dosha": kaal_sarp_dosha(planets, planets["rahu"]["longitude"], planets["ketu"]["longitude"]),
        "pitra_dosha": pitra_dosha_simplified(planets, asc_lon),
    }


def legacy_dosha_shape(planets, asc_lon):
    """Shaped to match VedicAstroAPI's dosha/mangal-dosh and
    dosha/kaalsarp-dosh responses, so existing Laravel/Flutter code needs
    zero changes. Score percentages, cancellation analysis, and remedy text
    are not implemented (no verified source) and are left null/empty rather
    than fabricated - see pitra_dosha_simplified's confidence note."""
    mangal = mangal_dosha(planets, asc_lon)
    kaalsarp = kaal_sarp_dosha(planets, planets["rahu"]["longitude"], planets["ketu"]["longitude"])
    pitra = pitra_dosha_simplified(planets, asc_lon)

    return {
        "mangal_dosh": {
            "status": 200,
            "response": {
                "is_dosha_present": mangal["present"],
                "is_dosha_present_mars_from_lagna": mangal["present_from_lagna"],
                "is_dosha_present_mars_from_moon": mangal["present_from_moon"],
                "bot_response": "Mangal Dosha is present." if mangal["present"] else "No Mangal Dosha.",
                "score": None,
                "cancellation": None,
            },
        },
        "kaalsarp_dosh": {
            "status": 200,
            "response": {
                "is_dosha_present": kaalsarp["present"],
                "bot_response": "Kaal Sarp Dosha is present." if kaalsarp["present"] else "You do not have Kaal-Sarp dosha",
                "remedies": [],
            },
        },
        "pitra_dosh": {
            "status": 200,
            "response": {
                "is_dosha_present": pitra["present"],
                "bot_response": "Pitra Dosha may be present (approximate check)." if pitra["present"] else "No Pitra Dosha detected (approximate check).",
                "confidence": "approximate",
                "remedies": [],
            },
        },
    }
