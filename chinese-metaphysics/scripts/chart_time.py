"""Resolve civil time consistently for all chart types."""

from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def local_time(value, zone, fold=None):
    try:
        tz = ZoneInfo(zone)
    except ZoneInfoNotFoundError:
        raise ValueError(
            f"Unknown time zone {zone}. Use an IANA name such as Asia/Singapore."
        ) from None
    naive = datetime.strptime(value, "%Y-%m-%d %H:%M")
    choices = [naive.replace(tzinfo=tz, fold=i) for i in (0, 1)]
    valid = [
        c
        for c in choices
        if c.astimezone(timezone.utc).astimezone(tz).replace(tzinfo=None) == naive
    ]
    if not valid:
        raise ValueError(
            f"{value} does not exist in {zone} because the clocks moved forward."
        )
    if valid[0].utcoffset() != valid[-1].utcoffset() and fold is None:
        raise ValueError(
            f"{value} occurs twice in {zone}. Choose fold 0 (first) or 1 (second)."
        )
    return choices[fold or 0]
