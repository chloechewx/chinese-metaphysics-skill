"""Local tropical zodiac positions, independent of the Chinese solar-time correction."""

from datetime import datetime, timedelta, timezone
from itertools import combinations
from math import atan2, cos, degrees, radians, sin, tan
from zoneinfo import ZoneInfo

import ephem
from chart_time import local_time

SIGNS = [
    "Aries",
    "Taurus",
    "Gemini",
    "Cancer",
    "Leo",
    "Virgo",
    "Libra",
    "Scorpio",
    "Sagittarius",
    "Capricorn",
    "Aquarius",
    "Pisces",
]
BODIES = [
    "Sun",
    "Moon",
    "Mercury",
    "Venus",
    "Mars",
    "Jupiter",
    "Saturn",
    "Uranus",
    "Neptune",
    "Pluto",
]
# Degree and maximum orb for the five major aspects. See references/western.md.
ASPECTS = (
    ("conjunction", 0, 7),
    ("sextile", 60, 4),
    ("square", 90, 5),
    ("trine", 120, 5),
    ("opposition", 180, 5),
)


def placement(longitude):
    longitude %= 360
    index = int(longitude // 30)
    return {
        "sign": SIGNS[index],
        "degree_in_sign": round(longitude % 30, 5),
        "longitude": round(longitude, 5),
        "element": ("Fire", "Earth", "Air", "Water")[index % 4],
        "modality": ("Cardinal", "Fixed", "Mutable")[index % 3],
    }


def position(name, utc):
    when = ephem.Date(utc.replace(tzinfo=None))
    body = getattr(ephem, name)(when)
    # Use apparent geocentric coordinates and the equinox of the birth date.
    equatorial = ephem.Equatorial(body.g_ra, body.g_dec, epoch=when)
    return degrees(ephem.Ecliptic(equatorial, epoch=when).lon) % 360


def angles(utc, latitude, longitude):
    site = ephem.Observer()
    site.date = utc.replace(tzinfo=None)
    site.lon = radians(longitude)
    theta = float(site.sidereal_time())
    centuries = (ephem.julian_date(site.date) - 2451545.0) / 36525.0
    eps = radians(23.439291 - 0.0130042 * centuries)
    # Intersection of the ecliptic plane with the horizon, choosing the eastern point.
    asc = atan2(cos(theta), -sin(theta) * cos(eps) - tan(radians(latitude)) * sin(eps))
    east = -sin(theta) * cos(asc) + cos(theta) * cos(eps) * sin(asc)
    if abs(east) < 1e-9:
        raise ValueError("The Ascendant is indeterminate at this latitude and time.")
    mc = atan2(sin(theta), cos(theta) * cos(eps))
    return {
        "Ascendant": (degrees(asc) + (180 if east < 0 else 0)) % 360,
        "Midheaven": degrees(mc) % 360,
    }


def aspects(longitudes):
    hits = []
    for (a, x), (b, y) in combinations(longitudes.items(), 2):
        separation = abs((x - y + 180) % 360 - 180)
        for name, angle, limit in ASPECTS:
            orb = abs(separation - angle)
            if orb <= limit:
                hits.append(
                    {
                        "bodies": [a, b],
                        "aspect": name,
                        "orb": round(orb, 3),
                        "exact_angle": angle,
                    }
                )
                break
    return sorted(hits, key=lambda x: x["orb"])


def date_only(day, zone):
    start = datetime.strptime(day, "%Y-%m-%d")
    tomorrow = start + timedelta(days=1)
    if zone:
        tz = ZoneInfo(zone)
        # Midnight may be skipped or repeated. fold=0 gives the first instant
        # of the day in both cases, including a forward jump at midnight.
        first = start.replace(tzinfo=tz).astimezone(timezone.utc)
        end = tomorrow.replace(tzinfo=tz).astimezone(timezone.utc)
        if first >= end or first.astimezone(tz).date() != start.date():
            raise ValueError(f"{day} was skipped in {zone}.")
        names = ["Sun", "Moon"]
    else:
        first = (start - timedelta(hours=14)).replace(tzinfo=timezone.utc)
        end = (tomorrow + timedelta(hours=12)).replace(tzinfo=timezone.utc)
        names = ["Sun"]
    possible = {}
    for name in names:
        # Sun and Moon move forward less than one sign in this interval.
        signs = [
            placement(position(name, t))["sign"]
            for t in (first, end - timedelta(seconds=1))
        ]
        possible[name] = list(dict.fromkeys(signs))
    return {
        "date": day,
        "zone": zone,
        "possible_signs": possible,
        "warnings": [
            (
                "Birth time unknown. A list of two signs means the placement is unresolved. "
                "No angles, exact degrees or aspects are inferred."
            )
        ],
    }


def chart(birth, zone, fold=None, latitude=None, longitude=None):
    if " " not in birth:
        if any(v is not None for v in (fold, latitude, longitude)):
            raise ValueError("For a date-only reading omit coordinates and fold.")
        return date_only(birth, zone)
    if not zone:
        raise ValueError("A timed birth requires --zone, e.g. Asia/Singapore.")
    if longitude is not None and not -180 <= longitude <= 180:
        raise ValueError("Longitude must be between -180 and 180.")
    if latitude is not None and (not -90 < latitude < 90 or longitude is None):
        raise ValueError(
            "For the Ascendant provide --longitude and --latitude strictly between the poles."
        )
    instant = local_time(birth, zone, fold)
    utc = instant.astimezone(timezone.utc)
    longitudes = {name: position(name, utc) for name in BODIES}
    warnings = []
    if latitude is not None:
        longitudes.update(angles(utc, latitude, longitude))
    else:
        warnings.append(
            "Ascendant and Midheaven omitted. Both latitude and longitude are required."
        )
    for name, value in longitudes.items():
        if min(value % 30, 30 - value % 30) < 0.03:
            warnings.append(
                f"{name} lies near a sign boundary. Verify the birth time and ephemeris."
            )
    return {
        "clock": instant.isoformat(),
        "zone": zone,
        "utc": utc.isoformat(),
        "latitude": latitude,
        "longitude": longitude,
        "placements": {k: placement(v) for k, v in longitudes.items()},
        "aspects": aspects(longitudes),
        "warnings": warnings,
    }
