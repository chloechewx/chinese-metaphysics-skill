"""Cast local charts. The host assistant interprets the resulting evidence."""

import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from chart_time import local_time

TOPICS = {
    "general": ("命宫", None, None),
    "career": ("官禄", ("正官", "七杀", "正印", "偏印"), "開"),
    "wealth": ("财帛", ("正财", "偏财"), "生"),
    "relationships": ("夫妻", None, "合"),
    "study": ("父母", ("正印", "偏印", "食神", "伤官"), "景"),
}


def cross_check(data, topic):
    target, gods, gate = TOPICS[topic]
    evidence = {}
    if "bazi" in data:
        b = data["bazi"]
        matches = []
        for i, name in enumerate(("year", "month", "day", "hour")):
            visible = [(b["pillars"][i][0], b["ten_gods"][i])]
            hidden = zip(b["hidden_stems"][i], b["hidden_gods"][i], strict=False)
            for layer, pairs in (("visible", visible), ("hidden", hidden)):
                for stem, god in pairs:
                    if god != "日主" and (not gods or god in gods):
                        matches.append(
                            dict(pillar=name, layer=layer, stem=stem, god=god)
                        )
        evidence["bazi"] = {
            "day_branch": b["pillars"][2][1],
            "annual_god": b["annual_god"],
            "relevant_gods": matches,
        }
    if "ziwei" in data:
        from cast_bazi import BRANCHES

        z = data["ziwei"]
        palaces = z["palaces"]
        main = next(p for p in palaces if p["name"] == target)
        pos = BRANCHES.index(main["pillar"][1])
        by_branch = {p["pillar"][1]: p for p in palaces}
        group = [by_branch[BRANCHES[(pos + n) % 12]] for n in (0, 4, 8, 6)]
        evidence["ziwei"] = {
            "focus": target,
            "group": [p["name"] for p in group],
            "focus_stars": main["major"],
            "opposite_if_empty": group[-1]["major"] if not main["major"] else [],
            "activations": [
                {"period": layer, "type": key, **v}
                for layer in ("annual", "decade")
                for key, v in z[layer].items()
                if v["natal_palace"] == target
            ],
        }
    if "qimen" in data:
        evidence["qimen"] = {}
        for k, v in data["qimen"]["boards"].items():
            layer = "神" if topic == "relationships" else "門"
            lead = v["值符值使"]["值使門宮"][0]
            symbol = gate or lead
            palace = next((p for p, g in v[layer].items() if g == symbol), None)
            evidence["qimen"][k] = {
                "layer": layer,
                "symbol": symbol,
                "palace": palace,
                "lead_gate": lead,
            }
    return evidence


def partial(day, zone):
    from cast_bazi import cast as cast_bazi

    # Sample both ends and all double hours. Report any year/month changes instead of choosing noon.
    start = datetime.strptime(day, "%Y-%m-%d")
    possible = []
    for h, minute in [(h, 0) for h in range(24)] + [(23, 59)]:
        t = start.replace(hour=h, minute=minute)
        ec = cast_bazi(t)
        row = [ec.getYear(), ec.getMonth(), ec.getDay()]
        if row not in possible:
            possible.append(row)
    return {
        "date": day,
        "zone": zone,
        "possible_clock_pillars": possible,
        "limits": "Time unknown. Civil date only. Solar correction, hour, strength, luck start and Zi Wei are omitted.",
    }


def western_chart(args):
    from western import chart, synastry, transits
    from western_reading import house_reflection, reflections

    if not args.partner_birth and any(
        v is not None
        for v in (
            args.partner_zone,
            args.partner_fold,
            args.partner_latitude,
            args.partner_longitude,
        )
    ):
        raise ValueError("Partner options require --partner-birth.")
    if not args.transit and (
        args.transit_zone is not None or args.transit_fold is not None
    ):
        raise ValueError("Transit options require --transit.")
    if args.house_system and args.latitude is None and args.partner_latitude is None:
        raise ValueError("A house system requires birth latitude and longitude.")
    if (args.partner_birth or args.transit) and " " not in args.birth:
        raise ValueError(
            "Synastry and transits need a timed --birth and --zone. Use date-only readings separately for unknown times."
        )
    system = args.house_system or "placidus"
    w = chart(
        args.birth, args.zone, args.birth_fold, args.latitude, args.longitude, system
    )
    house_reflection(w, args.topic)
    if args.partner_birth:
        if " " not in args.partner_birth or not args.partner_zone:
            raise ValueError(
                "Synastry requires a timed --partner-birth and --partner-zone."
            )
        if (args.partner_latitude is None) != (args.partner_longitude is None):
            raise ValueError(
                "Provide both --partner-latitude and --partner-longitude or omit both."
            )
        partner = chart(
            args.partner_birth,
            args.partner_zone,
            args.partner_fold,
            args.partner_latitude,
            args.partner_longitude,
            system,
        )
        house_reflection(partner, args.topic)
        w["partner"] = partner
        w["synastry"] = synastry(w, partner)
        w["synastry"]["reflections"] = reflections(w["synastry"])
    if args.transit:
        if " " not in args.transit:
            raise ValueError("Use --transit 'YYYY-MM-DD HH:MM' for a specific instant.")
        w["transits"] = transits(
            w, args.transit, args.transit_zone or args.zone, args.transit_fold
        )
        w["transits"]["reflections"] = reflections(w["transits"], transit=True)
    return w


def cast(args):
    data = {"topic": args.topic}
    if args.western or args.western_only:
        if not args.birth:
            raise ValueError("Western zodiac readings require --birth.")
        if args.western_only and any(
            x is not None
            for x in (
                args.question_time,
                args.question_zone,
                args.question_fold,
                args.question_longitude,
                args.as_of,
            )
        ):
            raise ValueError(
                "Use --western to combine a Western chart with Chinese timing options."
            )
        data["western"] = western_chart(args)
        if args.western_only:
            return data
    elif any(
        v is not None
        for k, v in vars(args).items()
        if k.startswith(("partner_", "transit")) or k in ("latitude", "house_system")
    ):
        raise ValueError("Use --western or --western-only for Western chart options.")

    import methods as m

    if not args.birth and not args.question_time:
        raise ValueError("Provide --birth or --question-time.")
    if not args.birth and (
        args.gender
        or args.longitude is not None
        or args.as_of
        or args.birth_fold is not None
    ):
        raise ValueError(
            "Birth options require --birth. Use --question-longitude for Qi Men."
        )
    if not args.question_time and (
        args.question_zone
        or args.question_longitude is not None
        or args.question_fold is not None
    ):
        raise ValueError("Question options require --question-time.")
    if args.birth:
        if not args.zone:
            raise ValueError("Provide --zone for the birth location.")
        zone = ZoneInfo(args.zone)
        if " " not in args.birth:
            if args.longitude is not None or args.as_of or args.birth_fold is not None:
                raise ValueError(
                    "For an unknown birth time, supply the date and zone only."
                )
            data["partial_bazi"] = partial(args.birth, args.zone)
        else:
            if not args.gender:
                raise ValueError(
                    "Full birth charts require --gender female or male for traditional cycle direction."
                )
            t = local_time(args.birth, args.zone, args.birth_fold)
            focus = (
                date.fromisoformat(args.as_of)
                if args.as_of
                else datetime.now(zone).date()
            )
            if focus < t.date():
                raise ValueError("The analysis date precedes the birth date.")
            data.update(zone=args.zone, gender=args.gender, as_of=focus.isoformat())
            data["bazi"] = m.natal(t, args.longitude, args.gender, focus, args.strength)
            data["ziwei"] = m.ziwei(m.corrected(t, args.longitude), args.gender, focus)
    if args.question_time:
        zone_name = args.question_zone or args.zone
        if not zone_name:
            raise ValueError("Provide --question-zone or --zone.")
        qt = local_time(args.question_time, zone_name, args.question_fold)
        data["question_zone"] = zone_name
        data["qimen"] = m.boards(qt, args.question_longitude, args.method)
    data["comparison"] = cross_check(data, args.topic)
    return data


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--birth", help="Local YYYY-MM-DD HH:MM or date only when time is unknown"
    )
    western = p.add_mutually_exclusive_group()
    western.add_argument(
        "--western",
        action="store_true",
        help="Include a tropical Western chart with the Chinese reading",
    )
    western.add_argument(
        "--western-only",
        action="store_true",
        help="Tropical zodiac only, without a gender requirement",
    )
    p.add_argument(
        "--latitude",
        type=float,
        help="Birth latitude (+north) for Ascendant and Midheaven",
    )
    p.add_argument(
        "--house-system",
        choices=("placidus", "whole-sign"),
        help="Houses for timed charts with coordinates (default Placidus)",
    )
    p.add_argument(
        "--partner-birth", help="Second person's local YYYY-MM-DD HH:MM for synastry"
    )
    p.add_argument("--partner-zone", help="Second person's IANA birth zone")
    p.add_argument(
        "--partner-latitude", type=float, help="Second person's latitude (+north)"
    )
    p.add_argument(
        "--partner-longitude", type=float, help="Second person's longitude (+east)"
    )
    p.add_argument("--partner-fold", type=int, choices=(0, 1))
    p.add_argument(
        "--transit", help="Local YYYY-MM-DD HH:MM for transits to the first natal chart"
    )
    p.add_argument("--transit-zone", help="Transit IANA time zone, defaults to --zone")
    p.add_argument("--transit-fold", type=int, choices=(0, 1))
    p.add_argument("--zone", help="Birth IANA zone, e.g. Asia/Singapore")
    p.add_argument("--birth-fold", type=int, choices=(0, 1))
    p.add_argument(
        "--longitude",
        type=float,
        help="Birth longitude (+east) for Western angles and Chinese solar correction",
    )
    p.add_argument("--gender", choices=("female", "male"))
    p.add_argument("--as-of", help="Date for annual and decade overlays, YYYY-MM-DD")
    p.add_argument("--strength", choices=("weighted", "majority"), default="weighted")
    p.add_argument("--question-time", help="Question time in local YYYY-MM-DD HH:MM")
    p.add_argument("--question-zone", help="IANA zone of question, defaults to --zone")
    p.add_argument("--question-fold", type=int, choices=(0, 1))
    p.add_argument(
        "--question-longitude",
        type=float,
        help="Enable separate solar correction for the question",
    )
    p.add_argument(
        "--method", choices=("all", "chaibu", "zhirun", "maoshan"), default="all"
    )
    p.add_argument("--topic", choices=list(TOPICS), default="general")
    p.add_argument("--html", type=Path, help="Optional standalone report file")
    p.add_argument("--json", type=Path, help="Save JSON to this path instead of stdout")
    return p


def main():
    p = parser()
    args = p.parse_args()
    try:
        if args.html and args.json and args.html.resolve() == args.json.resolve():
            raise ValueError("Choose distinct paths for the two reports.")
        data = cast(args)
        output = json.dumps(data, ensure_ascii=False, indent=2)
        if args.html:
            from report import render

            args.html.write_text(render(data), encoding="utf-8")
        if args.json:
            args.json.write_text(output + "\n", encoding="utf-8")
        else:
            print(output)
    except (ValueError, ZoneInfoNotFoundError, OSError, OverflowError) as e:
        p.error(str(e))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
