"""Vimshottari Dasha: the 120-year nine-planet period system, keyed to Moon's
birth nakshatra. Standard classical durations (years), total = 120:
Ketu 7, Venus 20, Sun 6, Moon 10, Mars 7, Rahu 18, Jupiter 16, Saturn 19, Mercury 17.
"""
from datetime import timedelta

DASHA_ORDER = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
DASHA_YEARS = {
    "Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7,
    "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17,
}
YEAR_DAYS = 365.25636  # sidereal year, standard Vimshottari convention


def years_to_ymd(years_float):
    total_days = years_float * YEAR_DAYS
    y = int(total_days // YEAR_DAYS)
    remainder_days = total_days - y * YEAR_DAYS
    m = int(remainder_days // 30.4368)  # average month length
    d = int(round(remainder_days - m * 30.4368))
    if d >= 30:
        m += 1
        d -= 30
    if m >= 12:
        y += 1
        m -= 12
    return {"years": y, "months": m, "days": d}


def _add_years(dt, years_float):
    return dt + timedelta(days=years_float * YEAR_DAYS)


def birth_lord_and_balance(moon_longitude):
    span = 360.0 / 27.0
    nak_index = int(moon_longitude // span) % 27
    lord = DASHA_ORDER[nak_index % 9]
    elapsed_fraction = (moon_longitude % span) / span
    balance_years = (1 - elapsed_fraction) * DASHA_YEARS[lord]
    return lord, balance_years


def mahadasha_sequence(moon_longitude, birth_dt, cycles=2):
    """List of {lord, start, end, duration} covering `cycles` full 120-year
    Vimshottari cycles from birth, starting with the birth nakshatra lord's
    remaining balance."""
    lord, balance_years = birth_lord_and_balance(moon_longitude)
    sequence = []

    cursor = birth_dt
    start_index = DASHA_ORDER.index(lord)
    end = _add_years(cursor, balance_years)
    sequence.append({
        "lord": lord,
        "start": cursor.isoformat(),
        "end": end.isoformat(),
        "duration": years_to_ymd(balance_years),
    })
    cursor = end

    total_periods = 9 * cycles
    for i in range(1, total_periods):
        next_lord = DASHA_ORDER[(start_index + i) % 9]
        duration_years = DASHA_YEARS[next_lord]
        end = _add_years(cursor, duration_years)
        sequence.append({
            "lord": next_lord,
            "start": cursor.isoformat(),
            "end": end.isoformat(),
            "duration": years_to_ymd(duration_years),
        })
        cursor = end

    return sequence


def antardasha_sequence(maha_lord, maha_start_iso, maha_duration_years):
    """Sub-periods (antardasha) within one mahadasha, in Vimshottari proportion."""
    from datetime import datetime as _dt
    cursor = _dt.fromisoformat(maha_start_iso)
    start_index = DASHA_ORDER.index(maha_lord)
    sub_sequence = []
    for i in range(9):
        sub_lord = DASHA_ORDER[(start_index + i) % 9]
        duration_years = maha_duration_years * DASHA_YEARS[sub_lord] / 120.0
        end = _add_years(cursor, duration_years)
        sub_sequence.append({
            "lord": sub_lord,
            "start": cursor.isoformat(),
            "end": end.isoformat(),
            "duration": years_to_ymd(duration_years),
        })
        cursor = end
    return sub_sequence


def current_dasha_at(sequence, at_dt):
    for period in sequence:
        from datetime import datetime as _dt
        if _dt.fromisoformat(period["start"]) <= at_dt < _dt.fromisoformat(period["end"]):
            return period
    return None


def _fmt_date(iso_dt):
    from datetime import datetime as _dt
    return _dt.fromisoformat(iso_dt).strftime("%a %b %d %Y")


def legacy_dasha_shape(moon_longitude, birth_dt):
    """Shaped to match VedicAstroAPI's dashas/maha-dasha and
    dashas/antar-dasha responses (mahadasha/mahadasha_order,
    antardashas/antardasha_order), so existing Laravel/Flutter code needs
    zero changes. Covers one full 9-period Vimshottari cycle from birth,
    same as VedicAstroAPI's own output."""
    sequence = mahadasha_sequence(moon_longitude, birth_dt, cycles=1)

    mahadasha = [p["lord"] for p in sequence]
    mahadasha_order = [_fmt_date(p["end"]) for p in sequence]

    antardashas = []
    antardasha_order = []
    for p in sequence:
        duration_years = (
            p["duration"]["years"]
            + p["duration"]["months"] / 12.0
            + p["duration"]["days"] / 365.25636
        )
        subs = antardasha_sequence(p["lord"], p["start"], duration_years)
        antardashas.append([f'{p["lord"]}/{s["lord"]}' for s in subs])
        antardasha_order.append([_fmt_date(s["end"]) for s in subs])

    return {
        "maha_dasha": {
            "status": 200,
            "response": {"mahadasha": mahadasha, "mahadasha_order": mahadasha_order},
        },
        "antar_dasha": {
            "status": 200,
            "response": {"antardashas": antardashas, "antardasha_order": antardasha_order},
        },
    }
