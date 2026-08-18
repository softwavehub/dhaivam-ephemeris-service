# Dhaivam Ephemeris Service

A small HTTP service that computes Vedic (sidereal, Lahiri ayanamsa) planetary
positions, rashi, and nakshatra from a birth date/time/location, using
[Swiss Ephemeris](https://www.astro.com/swisseph/) via
[pyswisseph](https://pypi.org/project/pyswisseph/).

This service contains only generic astronomical/astrological calculation
logic. It has no connection to any specific application's users, business
data, or private logic.

## Why this is a separate, open-source service

Swiss Ephemeris is dual-licensed by Astrodienst: a paid Professional License
for closed-source use, or free use under AGPL-3.0, which requires that any
program linking against it — including this one — make its source available
to anyone who interacts with it over a network. This repository is that
disclosure. See [LICENSE](./LICENSE).

## API

`POST /` with a JSON body:

```json
{
  "date": "1990-05-15",
  "time": "14:30",
  "tz_offset": 5.5,
  "lat": 28.6139,
  "lon": 77.2090
}
```

Returns planetary longitudes, rashi, nakshatra, pada, retrograde status for
Sun/Moon/Mercury/Venus/Mars/Jupiter/Saturn/Rahu/Ketu, the sidereal ascendant,
and house cusps (Placidus).

## Running it

Requires Python 3.9+ and `pip install -r requirements.txt`. `index.php`
shells out to `calculate.py` per request via `proc_open` — no persistent
Python server needed, which makes it deployable on shared PHP hosting.
Adjust the `PYTHON_BIN` constant in `index.php` to your Python binary path.

`calculate.py` can also be run standalone:

```bash
echo '{"date":"1990-05-15","time":"14:30","tz_offset":5.5,"lat":28.6139,"lon":77.2090}' | python3 calculate.py
```

## License

AGPL-3.0-or-later. See [LICENSE](./LICENSE).
