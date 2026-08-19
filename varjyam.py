"""Varjyam (inauspicious nakshatra-based muhurta window).

Ref: Panchangam Calculations, Karanam Ramakumar - via PyJHora
(https://pypi.org/project/PyJHora/, AGPL-3.0-or-later), a tested open-source
implementation, rather than reimplementing the classical ghatika table by
hand. Uses PyJHora's own Julian day / Place / ayanamsa conventions
internally (explicitly forced to Lahiri to stay consistent with the rest
of this engine) rather than mixing in our own swisseph-UT jd construction.
"""
import contextlib
import io

# PyJHora's submodule __init__.py files print debug lines
# ("panchanga <path> added to system path [...]") on import, which would
# otherwise corrupt this service's stdout (it's read by index.php as raw
# JSON). Swallow stdout for the duration of the import only.
with contextlib.redirect_stdout(io.StringIO()):
    from jhora.panchanga import drik
    from jhora import utils


def varjyam_of(year, month, day, hour, minute, tz_offset, lat, lon):
    drik.set_ayanamsa_mode('LAHIRI')
    jd = utils.julian_day_number((year, month, day), (hour, minute, 0))
    place = drik.Place('', lat, lon, tz_offset)
    result = drik.varjyam(jd, place)

    windows = []
    if len(result) == 4:
        # Mula (Moolam) nakshatra has two separate Varjya windows.
        windows.append({"start": utils.to_dms(result[0]), "end": utils.to_dms(result[1])})
        windows.append({"start": utils.to_dms(result[2]), "end": utils.to_dms(result[3])})
    else:
        windows.append({"start": utils.to_dms(result[0]), "end": utils.to_dms(result[1])})
    return windows


if __name__ == "__main__":
    import json
    # Self-test: today's date, Hyderabad coordinates.
    print(json.dumps(varjyam_of(2026, 8, 19, 12, 0, 5.5, 17.4062, 78.4691)))
