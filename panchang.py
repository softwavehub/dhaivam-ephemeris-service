"""Panchang: tithi, yoga, karana, vaara — derived from Sun/Moon sidereal longitude."""

TITHI_NAMES = [
    "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami", "Shashti",
    "Saptami", "Ashtami", "Navami", "Dashami", "Ekadashi", "Dwadashi",
    "Trayodashi", "Chaturdashi",
]

YOGAS = [
    "Vishkambha", "Priti", "Ayushman", "Saubhagya", "Shobhana", "Atiganda",
    "Sukarma", "Dhriti", "Shoola", "Ganda", "Vriddhi", "Dhruva",
    "Vyaghata", "Harshana", "Vajra", "Siddhi", "Vyatipata", "Variyana",
    "Parigha", "Shiva", "Siddha", "Sadhya", "Shubha", "Shukla",
    "Brahma", "Indra", "Vaidhriti",
]

KARANAS_MOVABLE = ["Bava", "Balava", "Kaulava", "Taitila", "Gara", "Vanija", "Vishti"]
KARANAS_FIXED = ["Shakuni", "Chatushpada", "Naga", "Kimstughna"]

VAARAS = ["Somavara", "Mangalavara", "Budhavara", "Guruvara", "Shukravara", "Shanivara", "Ravivara"]


def tithi_of(sun_lon, moon_lon):
    diff = (moon_lon - sun_lon) % 360.0
    index = int(diff // 12.0)  # 0..29
    paksha = "Shukla" if index < 15 else "Krishna"
    if index == 14:
        name = "Purnima"
    elif index == 29:
        name = "Amavasya"
    else:
        name = TITHI_NAMES[index % 15]
    return {"name": name, "paksha": paksha, "index": index + 1}


def yoga_of(sun_lon, moon_lon):
    total = (sun_lon + moon_lon) % 360.0
    span = 360.0 / 27.0
    index = int(total // span) % 27
    return {"name": YOGAS[index], "index": index + 1}


def karana_of(sun_lon, moon_lon):
    diff = (moon_lon - sun_lon) % 360.0
    index = int(diff // 6.0)  # 0..59
    if index == 0:
        name = "Kimstughna"
    elif 1 <= index <= 56:
        name = KARANAS_MOVABLE[(index - 1) % 7]
    else:
        name = KARANAS_FIXED[index - 57]  # 57,58,59 -> Shakuni, Chatushpada, Naga
    return {"name": name, "index": index + 1}


def vaara_of(python_weekday):
    # Python's date.weekday(): Monday=0 ... Sunday=6
    return VAARAS[python_weekday]


def panchang_of(sun_lon, moon_lon, python_weekday):
    return {
        "tithi": tithi_of(sun_lon, moon_lon),
        "yoga": yoga_of(sun_lon, moon_lon),
        "karana": karana_of(sun_lon, moon_lon),
        "vaara": vaara_of(python_weekday),
    }
