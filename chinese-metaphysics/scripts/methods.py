"""Chart calculations for combined readings and comparisons between schools."""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import RLock
from unittest.mock import patch
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import cast_bazi as bz
from cast_qimen import _import_qimen

CLIMATE = json.loads(
    (Path(__file__).resolve().parents[1] / "references/climate.json").read_text(
        encoding="utf-8"
    )
)
CST = timezone(timedelta(hours=8))
BOARD_LOCK = RLock()


def local_time(value, zone, fold=None):
    try:
        tz = ZoneInfo(zone)
    except ZoneInfoNotFoundError:
        raise ValueError(
            f"Unknown time zone {zone}. Use an IANA name such as Asia/Singapore."
        )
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


def corrected(dt, longitude):
    clock = dt.replace(tzinfo=None)
    if longitude is None:
        return clock
    if not -180 <= longitude <= 180:
        raise ValueError("Longitude must be between -180 and 180.")
    meridian = dt.utcoffset().total_seconds() / 240
    # Across the date line choose the nearest equivalent meridian.
    delta = (longitude - meridian + 180) % 360 - 180
    return bz.solar_time_correction(clock, delta, 0)[0]


def strength(ec, pillars, hidden, mode):
    dm = pillars[2][0]
    elem = bz.STEM_ELEMENT[dm]
    resource = next(e for e in bz.GEN if bz.GEN[e] == elem)
    support = [resource, elem]
    drain = [
        bz.GEN[elem],
        bz.CTRL[elem],
        next(e for e in bz.CTRL if bz.CTRL[e] == elem),
    ]
    state = bz.season_state(elem, pillars[1][1])
    votes = {
        "season_得令": state in ("旺", "相"),
        "root_得地": any(bz.STEM_ELEMENT[s] == elem for hs in hidden for s in hs),
        "stems_得势": sum(bz.STEM_ELEMENT[pillars[i][0]] in support for i in (0, 1, 3))
        >= 2,
    }
    label, pct, detail = bz.strength_analysis(ec)
    weighted = (
        "borderline" if label.startswith("BORDERLINE") else label.split()[-1].lower()
    )
    majority = "strong" if sum(votes.values()) >= 2 else "weak"
    verdict = weighted if mode == "weighted" else majority
    cell = CLIMATE[dm + "|" + pillars[1][1]]
    climate = cell["general"]
    visible = [pillars[i][0] for i in (0, 1, 3)]
    candidates = [
        {
            "stem": s,
            "element": bz.STEM_ELEMENT[s],
            "position": "visible"
            if s in visible
            else "hidden"
            if any(s in hs for hs in hidden)
            else "absent",
        }
        for s in climate
    ]
    balance = drain if verdict == "strong" else support if verdict == "weak" else []
    overlap = [s for s in climate if bz.STEM_ELEMENT[s] in balance]
    return dict(
        selected=mode,
        verdict=verdict,
        weighted=weighted,
        support_pct=round(pct, 2),
        weights=detail,
        season=state,
        votes=votes,
        majority=majority,
        scenarios={"if_strong": drain, "if_weak": support},
        balance_elements=balance,
        climate_stems=candidates,
        climate_reference=cell,
        useful_stem_candidate=overlap[0]
        if len(overlap) == 1
        and weighted == majority
        and cell["status"] == "supported_with_conditions"
        else None,
    )


def natal(instant, longitude, gender, focus, mode):
    clock = instant.replace(tzinfo=None)
    dt = corrected(instant, longitude)
    ec = bz.cast(dt)
    pillars = [ec.getYear(), ec.getMonth(), ec.getDay(), ec.getTime()]
    raw = bz.cast(clock)
    clock_pillars = [raw.getYear(), raw.getMonth(), raw.getDay(), raw.getTime()]
    hidden = [
        ec.getYearHideGan(),
        ec.getMonthHideGan(),
        ec.getDayHideGan(),
        ec.getTimeHideGan(),
    ]
    dm = ec.getDayGan()
    stars = [bz.ten_god(dm, p[0]) if i != 2 else "日主" for i, p in enumerate(pillars)]
    checks = []
    if clock_pillars != pillars:
        checks.append(
            "Clock and solar time produce different pillars. Compare the clock variant."
        )
    if dt.hour == 23:
        checks.append(
            "Late Zi hour. BaZi keeps the civil day until midnight. Zi Wei may advance it."
        )
    absolute = bz.cast(instant.astimezone(CST).replace(tzinfo=None))
    if pillars[:2] != [absolute.getYear(), absolute.getMonth()]:
        checks.append(
            "Solar-term boundary. UTC+8 instant gives year/month "
            + absolute.getYear()
            + " "
            + absolute.getMonth()
            + ". Treat the local chart as provisional."
        )
    yun = ec.getYun(int(gender == "male"))
    cycles = [
        {"years": [d.getStartYear(), d.getEndYear()], "pillar": d.getGanZhi()}
        for d in yun.getDaYun(13)[1:]
    ]
    year = (
        bz.Solar.fromYmdHms(focus.year, focus.month, focus.day, 12, 0, 0)
        .getLunar()
        .getYearInGanZhiExact()
    )
    interactions = bz.branch_interactions([p[1] for p in pillars])
    month_main = hidden[1][0]
    pattern = bz.ten_god(dm, month_main)
    return dict(
        clock=instant.isoformat(),
        chart_time=dt.isoformat(timespec="seconds"),
        longitude=longitude,
        pillars=pillars,
        clock_pillars=clock_pillars,
        day_master=dm,
        element=bz.STEM_ELEMENT[dm],
        void=ec.getDayXunKong(),
        ten_gods=stars,
        hidden_stems=hidden,
        hidden_gods=[[bz.ten_god(dm, s) for s in hs] for hs in hidden],
        month_main=month_main,
        month_theme=pattern,
        interactions=interactions,
        shensha=bz.shensha(pillars),
        strength=strength(ec, pillars, hidden, mode),
        luck=cycles,
        first_luck=yun.getStartSolar().toYmd(),
        annual=year,
        annual_god=bz.ten_god(dm, year[0]),
        warnings=checks,
    )


def ziwei(dt, gender, focus):
    from cast_ziwei import Astro, hour_to_index

    chart = Astro().by_solar(
        f"{dt.year}-{dt.month}-{dt.day}",
        hour_to_index(dt),
        "女" if gender == "female" else "男",
    )
    flow = chart.horoscope(focus.isoformat(), 6)
    palaces = []
    locations = {}
    for p in chart.palaces:
        stars = list(p.major_stars) + list(p.minor_stars)
        locations.update({s.name: p.name for s in stars})
        palaces.append(
            dict(
                name=p.name,
                pillar=p.heavenly_stem + p.earthly_branch,
                body=p.is_body_palace,
                major=[s.name for s in p.major_stars],
                minor=[s.name for s in p.minor_stars],
                brightness={
                    s.name: s.brightness for s in p.major_stars if s.brightness
                },
                transformations={s.name: s.mutagen for s in stars if s.mutagen},
                decade=p.decadal.range,
                decade_name=flow.decadal.palace_names[p.index],
                annual_name=flow.yearly.palace_names[p.index],
            )
        )

    def overlay(layer):
        return {
            k: {"star": s, "natal_palace": locations.get(s)}
            for k, s in zip("禄权科忌", layer.mutagen)
        }

    return dict(
        lunar=chart.lunar_date,
        bureau=chart.five_elements_class,
        life_lord=chart.soul,
        body_lord=chart.body,
        palaces=palaces,
        decade=overlay(flow.decadal),
        annual=overlay(flow.yearly),
    )


def maoshan(instant, config):
    local = instant.astimezone(CST).replace(tzinfo=None)
    lunar = bz.Solar.fromYmdHms(*local.timetuple()[:6]).getLunar()
    term = lunar.getPrevJieQi()
    start = datetime.fromisoformat(term.getSolar().toYmdHms())
    index = min(2, (local - start).days // 5)
    name = term.getName().translate(str.maketrans("惊蛰谷满种处", "驚蟄穀滿種處"))
    yang = (config.jieqi_name.index(name) - config.jieqi_name.index("冬至")) % 24 < 12
    ju = (
        ("陽遁" if yang else "陰遁")
        + config.jieqicode_jq(name)[index]
        + "局"
        + "上中下"[index]
        + "元"
    )
    return name, ju, start.replace(tzinfo=CST).isoformat()


def boards(instant, longitude, method):
    dt = corrected(instant, longitude)
    methods = ["chaibu", "zhirun", "maoshan"] if method == "all" else [method]
    result = {}
    # kinqimen calls its module-level ju selector throughout board construction.
    # Restrict the custom selector to one synchronous cast and restore on exit.
    with BOARD_LOCK:
        Qimen = _import_qimen()
        import config

        for key in methods:
            q = Qimen(*dt.timetuple()[:5])
            if key == "maoshan":
                term, ju, start = maoshan(instant, config)
                with patch.object(config, "qimen_ju_name_chaibu", lambda *args: ju):
                    board = q.pan(1)
                board.update({"排盤方式": "茅山", "節氣": term, "term_start": start})
            else:
                board = q.pan(1 if key == "chaibu" else 2)
            result[key] = {
                k: board[k]
                for k in (
                    "排盤方式",
                    "節氣",
                    "干支",
                    "排局",
                    "值符值使",
                    "旬空",
                    "門",
                    "星",
                    "神",
                    "天盤",
                    "地盤",
                    "馬星",
                )
            }
            if key == "maoshan":
                result[key]["term_start"] = start
    return dict(
        clock=instant.isoformat(),
        chart_time=dt.isoformat(timespec="seconds"),
        longitude=longitude,
        boards=result,
        different_ju=len({v["排局"] for v in result.values()}) > 1,
    )
