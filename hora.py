"""Sunrise/sunset and the classical 'hora' (planetary hour) system.

Day is split sunrise->sunset into 12 equal day-horas, and sunset->next-sunrise
into 12 equal night-horas. Hora lords cycle through the fixed Chaldean order
(Saturn, Jupiter, Mars, Sun, Venus, Mercury, Moon), starting with that
weekday's own ruling planet as the first hora of the day.
"""
from datetime import datetime, timedelta
import swisseph as swe

DAY_LORDS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]  # Sunday=0 ... Saturday=6
CHALDEAN_ORDER = ["Saturn", "Jupiter", "Mars", "Sun", "Venus", "Mercury", "Moon"]


def day_lord_of(python_weekday):
    # Python: Monday=0..Sunday=6 -> convert to Sunday=0..Saturday=6
    sunday_indexed = (python_weekday + 1) % 7
    return DAY_LORDS[sunday_indexed]


def _jd_to_datetime(jd_ut):
    y, m, d, h = swe.revjul(jd_ut)
    hour = int(h)
    minute_float = (h - hour) * 60
    minute = int(minute_float)
    second = (minute_float - minute) * 60
    return datetime(y, m, d, hour, minute, int(second))


def _rise_or_set(jd_start, lat, lon, event):
    flag = swe.CALC_RISE if event == "rise" else swe.CALC_SET
    _, tret = swe.rise_trans(jd_start, swe.SUN, flag, (lon, lat, 0.0))
    return tret[0]


def sunrise_sunset_and_hora(jd_ut, birth_dt, lat, lon, tz_offset):
    """Returns sunrise/sunset (local ISO strings) bracketing the birth
    moment, plus the hora lord at birth."""
    jd_midnight = swe.julday(birth_dt.year, birth_dt.month, birth_dt.day, 0.0) - tz_offset / 24.0

    sunrise_today = _rise_or_set(jd_midnight, lat, lon, "rise")
    sunset_today = _rise_or_set(sunrise_today, lat, lon, "set")

    if jd_ut < sunrise_today:
        sunset_prev = _rise_or_set(jd_midnight - 1.5, lat, lon, "set")
        sunrise_prev = _rise_or_set(jd_midnight - 1.5, lat, lon, "rise")
        window_start, window_end, is_day = sunset_prev, sunrise_today, False
        day_lord_ref_weekday = (birth_dt.weekday() - 1) % 7  # previous calendar day
    elif jd_ut < sunset_today:
        window_start, window_end, is_day = sunrise_today, sunset_today, True
        day_lord_ref_weekday = birth_dt.weekday()
    else:
        sunrise_next = _rise_or_set(sunset_today, lat, lon, "rise")
        window_start, window_end, is_day = sunset_today, sunrise_next, False
        day_lord_ref_weekday = birth_dt.weekday()

    hora_length = (window_end - window_start) / 12.0
    hora_index_in_window = min(11, int((jd_ut - window_start) / hora_length))
    overall_hora_index = hora_index_in_window if is_day else 12 + hora_index_in_window

    day_lord = day_lord_of(day_lord_ref_weekday)
    start_pos = CHALDEAN_ORDER.index(day_lord)
    hora_lord = CHALDEAN_ORDER[(start_pos + overall_hora_index) % 7]

    def to_local_iso(jd):
        return (_jd_to_datetime(jd) + timedelta(hours=tz_offset)).isoformat()

    return {
        "sunrise_at_birth": to_local_iso(sunrise_today),
        "sunset_at_birth": to_local_iso(sunset_today),
        "hora_lord": hora_lord,
    }
