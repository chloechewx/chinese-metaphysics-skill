"""Local tropical zodiac positions, independent of the Chinese solar-time correction."""

from datetime import datetime, timedelta, timezone
from itertools import combinations, product
from math import acos, asin, atan2, cos, degrees, pi, radians, sin, tan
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


def sky_frame(utc, longitude):
    site = ephem.Observer()
    site.date = utc.replace(tzinfo=None)
    site.lon = radians(longitude)
    theta = float(site.sidereal_time())
    centuries = (ephem.julian_date(site.date) - 2451545.0) / 36525.0
    eps = radians(23.439291 - 0.0130042 * centuries)
    return theta, eps


def angles(utc, latitude, longitude):
    theta, eps = sky_frame(utc, longitude)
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


HOUSE_THEMES = (
    "First impressions and initiative",
    "Personal resources and priorities",
    "Learning and everyday conversations",
    "Home and family life",
    "Play, creativity and romance",
    "Work routines and care",
    "Partnerships and agreements",
    "Trust and shared resources",
    "Beliefs and further study",
    "Career and public responsibilities",
    "Friends and group projects",
    "Privacy and rest",
)


def house_cusps(utc, lat, lon, points, system):
    asc = points["Ascendant"]
    if system == "whole-sign":
        return [(asc // 30 * 30 + i * 30) % 360 for i in range(12)]
    if system != "placidus":
        raise ValueError("Choose placidus or whole-sign.")
    theta, eps = sky_frame(utc, lon)
    if abs(lat) >= 90 - degrees(eps):
        return None
    # Placidus divides the time a point spends above/below the horizon
    # into thirds. Solve for its right ascension east of the meridian.
    cusps = {1: asc, 10: points["Midheaven"]}
    for number in (11, 12, 2, 3):
        low, high = 0.0, pi
        for _ in range(48):
            arc = (low + high) / 2
            ra = theta + arc
            ecl = atan2(sin(ra), cos(ra) * cos(eps))
            dec = asin(sin(eps) * sin(ecl))
            day = acos(-tan(radians(lat)) * tan(dec))
            target = (
                day * (number - 10) / 3
                if number > 10
                else day + (pi - day) * (number - 1) / 3
            )
            if arc < target:
                low = arc
            else:
                high = arc
        cusps[number] = degrees(ecl) % 360
    for n, x in list(cusps.items()):
        cusps[(n + 5) % 12 + 1] = (x + 180) % 360
    return [cusps[i] for i in range(1, 13)]


def house_number(value, houses):
    # The most recent cusp in zodiacal order owns an exact boundary.
    return min(houses, key=lambda h: (value - h["longitude"]) % 360)["number"]


def overlay(placements, frame, warnings, label):
    if "houses" not in frame:
        return {}
    result = {}
    for name in BODIES:
        x = placements[name]["longitude"]
        result[name] = house_number(x, frame["houses"])
        for h in frame["houses"]:
            if abs((x - h["longitude"] + 180) % 360 - 180) < 0.1:
                warnings.append(
                    f"{label} {name} is within 0.1° of the house {h['number']} cusp. Check timing before interpreting its house."
                )
    return result


def aspects(longitudes):
    return match_aspects(combinations(longitudes.items(), 2))


def cross_aspects(left, right, limit=None):
    return match_aspects(product(left.items(), right.items()), limit)


def match_aspects(pairs, cap=None):
    hits = []
    for (a, x), (b, y) in pairs:
        separation = abs((x - y + 180) % 360 - 180)
        for name, angle, limit in ASPECTS:
            orb = abs(separation - angle)
            if orb <= limit and (cap is None or orb <= cap):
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


def chart(
    birth, zone, fold=None, latitude=None, longitude=None, house_system="placidus"
):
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
            "Ascendant, Midheaven and houses omitted. Both latitude and longitude are required."
        )
    for name, value in longitudes.items():
        if min(value % 30, 30 - value % 30) < 0.03:
            warnings.append(
                f"{name} lies near a sign boundary. Verify the birth time and ephemeris."
            )
    result = {
        "clock": instant.isoformat(),
        "zone": zone,
        "utc": utc.isoformat(),
        "latitude": latitude,
        "longitude": longitude,
        "placements": {k: placement(v) for k, v in longitudes.items()},
        "aspects": aspects(longitudes),
        "warnings": warnings,
    }
    if latitude is not None:
        cusps = house_cusps(utc, latitude, longitude, longitudes, house_system)
        if cusps is None:
            warnings.append(
                "Placidus houses unavailable at this latitude. Choose --house-system whole-sign for an alternative."
            )
        else:
            result["house_system"] = house_system
            result["houses"] = [
                {"number": i, "theme": HOUSE_THEMES[i - 1], **placement(x)}
                for i, x in enumerate(cusps, 1)
            ]
            for name, number in overlay(
                result["placements"], result, warnings, "Natal"
            ).items():
                result["placements"][name]["house"] = number
    return result


def degrees_map(points):
    return {name: p["longitude"] for name, p in points.items()}


def synastry(a, b):
    result = {
        "aspects": cross_aspects(
            degrees_map(a["placements"]), degrees_map(b["placements"])
        ),
        "warnings": [],
    }
    for key, source, frame, label in (
        ("a_in_b", a, b, "A in B"),
        ("b_in_a", b, a, "B in A"),
    ):
        if "houses" in frame:
            result[key] = overlay(
                source["placements"], frame, result["warnings"], label
            )
    return result


def transit_phase(x, target, angle, speed):
    diff = (x - target + 180) % 360 - 180
    if abs(abs(diff) - angle) < 0.01:
        return "near exact"
    if abs(speed) < 0.001:
        return "stationary"
    # Distance to the nearest of the two possible exact zodiacal positions.
    error = diff - (angle if diff >= 0 else -angle)
    return "applying" if error * speed < 0 else "separating"


def transits(natal, when, zone, fold):
    instant = local_time(when, zone, fold)
    utc = instant.astimezone(timezone.utc)
    delta = timedelta(hours=1)
    points = {}
    warnings = []
    for name in BODIES:
        x = position(name, utc)
        travel = position(name, utc + delta) - position(name, utc - delta)
        speed = ((travel + 180) % 360 - 180) * 12
        points[name] = {
            **placement(x),
            "degrees_per_day": round(speed, 6),
            "motion": "stationary"
            if abs(speed) < 0.001
            else "retrograde"
            if speed < 0
            else "direct",
        }
        if min(x % 30, 30 - x % 30) < 0.03:
            warnings.append(
                f"Transiting {name} is close to a sign boundary. Verify the time before interpreting its sign."
            )
    for name, number in overlay(points, natal, warnings, "Transiting").items():
        points[name]["house"] = number
    targets = degrees_map(natal["placements"])
    hits = cross_aspects(degrees_map(points), targets, 2)
    for hit in hits:
        a, b = hit["bodies"]
        hit["phase"] = transit_phase(
            points[a]["longitude"],
            targets[b],
            hit["exact_angle"],
            points[a]["degrees_per_day"],
        )
    return {
        "clock": instant.isoformat(),
        "utc": utc.isoformat(),
        "zone": zone,
        "placements": points,
        "aspects": hits,
        "max_orb": 2,
        "warnings": warnings,
    }
