"""Offline, printable report. All strings rendered as text. No network requests."""

from html import escape

STYLE = """
*{box-sizing:border-box}body{margin:0;background:#f7f5ed;color:#163d37;font:16px/1.55 system-ui,'Microsoft YaHei',sans-serif}
main{max-width:840px;margin:auto;padding:36px 5% 60px}h1,h2{font:normal clamp(31px,5vw,44px)/1.18 Georgia,serif;letter-spacing:-.025em;margin:16px 0}
h2{font-size:28px}header,section{padding:16px 0 26px;border-bottom:1px solid #bfc9bd}header{border-top:4px solid}
small,.muted{color:#516960;font-size:14px}label{font:600 12px system-ui;letter-spacing:.13em;text-transform:uppercase;color:#8c442d}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:18px 0}article{background:#e2ebe1;border-radius:5px;padding:12px;text-align:center}
article b{display:block;font:normal 32px Georgia,'SimSun',serif;margin:6px 0}article:nth-child(3){background:#174a41;color:white}
aside{padding:14px 18px;background:#f2e7d7;border-left:3px solid #a94d30;margin:16px 0}summary{font-weight:600;cursor:pointer;padding:11px 0}
table{overflow-wrap:anywhere;width:100%;border-collapse:collapse;font-size:14px;text-align:left}td,th{padding:9px 5px;border-bottom:1px solid #ccd3c9}
details{border-top:1px solid #c7d0c6;margin-top:12px}p{margin:10px 0}footer{padding-top:18px;font-size:13px;color:#516960}
.nine{display:grid;grid-template-columns:repeat(3,1fr);gap:4px}.nine div{background:#e2ebe1;padding:10px;text-align:center}.nine .focus{background:#174a41;color:white}
.nine strong{display:block;font-size:18px}.nine span{font-size:13px}button{font:inherit;color:inherit;background:none;border:1px solid #829589;border-radius:30px;padding:6px 14px;cursor:pointer;float:right}
@media(max-width:550px){main{padding:20px 14px}article{padding:9px 3px;font-size:13px}article b{font-size:26px}td,th{font-size:12px;padding:7px 2px}.nine div{padding:8px 2px}.nine strong{font-size:15px}button{font-size:12px}}
@media print{body{background:white}button{display:none}section,.nine,article,tr{break-inside:avoid}main{padding:0}details>*{display:block!important}}
"""
NAMES = dict(
    zip("木火土金水", ["Wood", "Fire", "Earth", "Metal", "Water"], strict=False)
)
PALACES = {
    "命宫": "Life",
    "兄弟": "Siblings",
    "夫妻": "Partnership",
    "子女": "Children",
    "财帛": "Wealth",
    "疾厄": "Health",
    "迁移": "Travel",
    "仆役": "Associates",
    "官禄": "Career",
    "田宅": "Property",
    "福德": "Inner life",
    "父母": "Parents",
}
DIRECTIONS = {
    "巽": "SE",
    "離": "S",
    "坤": "SW",
    "震": "E",
    "中": "Centre",
    "兌": "W",
    "艮": "NE",
    "坎": "N",
    "乾": "NW",
}
STARS = dict(
    zip(
        "紫微 天机 太阳 武曲 天同 廉贞 天府 太阴 贪狼 巨门 天相 天梁 七杀 破军".split(),
        [
            "leadership",
            "planning",
            "visibility and service",
            "execution",
            "ease",
            "conviction",
            "stewardship",
            "quiet preparation",
            "versatility",
            "speaking and scrutiny",
            "mediation",
            "guidance",
            "decisive action",
            "reinvention",
        ],
        strict=False,
    )
)


def table(headers, rows):
    def row(cells, tag):
        return (
            "<tr>"
            + "".join(f"<{tag}>{escape(str(c))}</{tag}>" for c in cells)
            + "</tr>"
        )

    return (
        "<table><thead>"
        + row(headers, "th")
        + "</thead><tbody>"
        + "".join(row(r, "td") for r in rows)
        + "</tbody></table>"
    )


def reflection(note):
    return (
        "<p><b>"
        + escape(note["evidence"])
        + "</b><br>"
        + escape(note["reading"])
        + " "
        + escape(note["question"])
        + "</p>"
    )


def warnings(section):
    return "".join("<aside>" + escape(msg) + "</aside>" for msg in section["warnings"])


def house_section(w):
    if "houses" not in w:
        return ""
    rows = [
        (h["number"], h["theme"], f"{h['degree_in_sign']:.3f}° {h['sign']}")
        for h in w["houses"]
    ]
    return (
        "<h3>"
        + escape(w["house_system"].replace("-", " ").title())
        + " houses</h3>"
        + reflection(w["house_reflection"])
        + "<details><summary>All twelve houses and their starting points</summary>"
        + table(["House", "Area of life", "Cusp"], rows)
        + "</details>"
    )


def contacts(section, transit=False):
    text = "<p>Orb measures how far the angle is from exact. A smaller number means a closer match.</p>"
    text += "".join(reflection(r) for r in section["reflections"])
    if not section["aspects"]:
        return text + "<p>No major aspects within the selected limits.</p>"
    headers = ["Moving", "Natal A"] if transit else ["Person A", "Person B"]
    headers += ["Aspect", "Orb"]
    if transit:
        headers.append("Phase")
    rows = []
    for hit in section["aspects"]:
        row = [*hit["bodies"], hit["aspect"], f"{hit['orb']:.3f}°"]
        if transit:
            row.append(hit["phase"])
        rows.append(row)
    return (
        text
        + "<details><summary>All contacts · closest first</summary>"
        + table(headers, rows)
        + "</details>"
    )


def synastry_section(w):
    s = w["synastry"]
    text = (
        "<section><label>Relationship synastry</label><h2>How the charts interact</h2>"
        "<p>These are questions to explore together. No single contact determines compatibility.</p>"
    ) + contacts(s)
    for key, label, frame in (
        ("a_in_b", "A in B", w["partner"]),
        ("b_in_a", "B in A", w),
    ):
        if key in s:
            rows = [
                (name, n, frame["houses"][n - 1]["theme"]) for name, n in s[key].items()
            ]
            text += (
                f"<details><summary>{label} · {label[0]}’s planets in {label[-1]}’s houses</summary>"
                + table(["Planet", "House", "Area of life"], rows)
                + "</details>"
            )
    return text + warnings(s) + "</section>"


def transit_section(t):
    text = (
        "<section><label>Planetary transits · first birth chart</label><h2>"
        + escape(t["clock"].replace("T", " "))
        + " · "
        + escape(t["zone"])
        + "</h2>"
        "<p>This snapshot uses a 2° limit. Applying means the angle is getting closer to exact. Separating means it is moving away. A planet can change direction before an exact contact.</p>"
    )
    rows = [
        (
            name,
            f"{p['degree_in_sign']:.3f}° {p['sign']}",
            p["motion"],
            p.get("house", "—"),
        )
        for name, p in t["placements"].items()
    ]
    return (
        text
        + contacts(t, True)
        + table(["Planet", "Position", "Motion", "Natal house"], rows)
        + warnings(t)
        + "</section>"
    )


def western_section(w, person=""):
    title = "<section><label>Western zodiac · Tropical" + person + "</label>"
    if "possible_signs" in w:
        names = w["possible_signs"]
        title += "<h2>" + " or ".join(names["Sun"]) + " Sun</h2>"
        title += (
            "<p>"
            + escape(w["date"])
            + " · "
            + escape(w["zone"] or "Time zone unknown")
            + "</p>"
        )
        if "Moon" in names:
            title += (
                "<p>Possible Moon placement · " + " or ".join(names["Moon"]) + "</p>"
            )
    else:
        points = w["placements"]
        big_three = ["Sun", "Moon", "Ascendant"]
        title += (
            "<h2>"
            + " · ".join(
                points[k]["sign"] + " " + ("rising" if k == "Ascendant" else k)
                for k in big_three
                if k in points
            )
            + "</h2>"
        )
        title += "<p>" + escape(w["clock"]) + " · " + escape(w["zone"]) + "</p>"
        title += table(
            ["Point", "Sign", "Degree", "Element", "Mode", "House"],
            [
                (
                    name,
                    p["sign"],
                    f"{p['degree_in_sign']:.3f}°",
                    p["element"],
                    p["modality"],
                    p.get("house", "—"),
                )
                for name, p in points.items()
            ],
        )
        title += house_section(w)
        if w["aspects"]:
            title += (
                "<details><summary>Major aspects · closest first</summary>"
                + table(
                    ["Points", "Aspect", "Orb"],
                    [
                        (" / ".join(a["bodies"]), a["aspect"], f"{a['orb']:.2f}°")
                        for a in w["aspects"]
                    ],
                )
                + "</details>"
            )
    return (
        title
        + "".join("<aside>" + escape(msg) + "</aside>" for msg in w["warnings"])
        + "</section>"
    )


def render(data):
    label = (
        "Western Zodiac"
        if "western" in data and "bazi" not in data and "partial_bazi" not in data
        else "Chinese Metaphysics"
    )
    out = [
        '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
        f"<title>{label}</title><style>" + STYLE + "</style><main>",
        f'<header><button onclick="window.print()">Print / PDF</button><label>{label}</label>',
        "<h1>" + escape(data["topic"].capitalize()) + " reading</h1>",
    ]
    if "bazi" in data:
        b = data["bazi"]
        out.append(
            f"<p>{b['clock'][:16].replace('T', ' ')} · {escape(data['zone'])} · {data['gender']}</p>"
        )
        out.append(f"<small>Annual and decade overlays for {data['as_of']}</small>")
    out.append("</header>")
    if "partial_bazi" in data:
        p = data["partial_bazi"]
        out.append(
            "<section><h2>Three pillars · "
            + p["date"]
            + "</h2>"
            + table(["Year", "Month", "Day"], p["possible_clock_pillars"])
            + "<p>"
            + p["limits"]
            + "</p></section>"
        )
    if "bazi" in data:
        s = b["strength"]
        z = data["ziwei"]
        c = data["comparison"]["ziwei"]
        method = "Solar time" if b["longitude"] is not None else "Clock time"
        out.append(
            f"<section><label>BaZi · 八字</label><h2>{b['day_master']} · {NAMES[b['element']]} Day Master</h2>"
        )
        out.append(
            f'<small>{method} · {b["chart_time"].replace("T", " ")} · {b["void"]} void branches</small><div class="grid">'
        )
        for i, (name, pillar) in enumerate(
            zip(("Year", "Month", "Day", "Hour"), b["pillars"], strict=False)
        ):
            out.append(
                f"<article>{name}<b>{pillar[0]}<br>{pillar[1]}</b>{b['ten_gods'][i]}</article>"
            )
        out.append("</div>")
        if b["warnings"]:
            out.append(
                "<aside>"
                + " ".join(b["warnings"])
                + " Clock pillars · "
                + " ".join(b["clock_pillars"])
                + "</aside>"
            )
        out.append(
            f"<p>The weighted method gives <b>{s['weighted']}</b> ({s['support_pct']}% support). The three checks give <b>{s['majority']}</b>. The selected method is {s['selected']}.</p>"
        )
        climate = ", ".join(
            x["stem"] + " " + NAMES[x["element"]] + " (" + x["position"] + ")"
            for x in s["climate_stems"]
        )
        out.append(
            f"<p>Seasonal reference · {climate}. Month theme · {b['month_theme']}.</p>"
        )
        out.append(
            "<details><summary>Seasonal conditions · 调候</summary><p>"
            + escape(s["climate_reference"]["note"])
            + "</p></details>"
        )
        if s["useful_stem_candidate"]:
            out.append(
                "<p>Shared candidate for 用神 · "
                + s["useful_stem_candidate"]
                + ". This is a starting point for interpretation.</p>"
            )
        else:
            out.append("<p>The checks leave the choice of useful stem open.</p>")
        out.append(
            "<details><summary>Inspect the strength calculation and luck cycles</summary><p>"
            + " · ".join(s["weights"])
            + "</p>"
        )
        out.append(
            "<p>First cycle begins "
            + b["first_luck"]
            + ". Annual pillar · "
            + b["annual"]
            + " "
            + b["annual_god"]
            + "</p>"
        )
        out.append(
            table(
                ["Calendar years", "Luck pillar"],
                [
                    (str(x["years"][0]) + "–" + str(x["years"][1]), x["pillar"])
                    for x in b["luck"]
                ],
            )
            + "</details></section>"
        )
        out.append(
            "<section><label>Zi Wei Dou Shu · 紫微斗数</label><h2>"
            + PALACES[c["focus"]]
            + " palace · "
            + c["focus"]
            + "</h2>"
        )
        focus = c["focus_stars"] or c["opposite_if_empty"]
        out.append(
            "<p>"
            + ("Major stars" if c["focus_stars"] else "Read from the opposite palace")
            + " · "
            + ", ".join(
                star + " (" + STARS.get(star, "see chart") + ")" for star in focus
            )
            + ".</p>"
        )
        out.append(
            "<p>Read alongside "
            + ", ".join(PALACES[n] for n in c["group"][1:])
            + ".</p>"
        )
        for x in c["activations"]:
            out.append(
                f"<p>{x['period'].capitalize()} overlay · {x['star']}化{x['type']} in {x['natal_palace']}</p>"
            )
        out.append(
            "<details><summary>All 12 palaces and their major stars</summary>"
            + table(
                ["Palace", "Pillar", "Stars", "Ages", "Annual palace"],
                [
                    (
                        PALACES.get(p["name"], p["name"]) + " " + p["name"],
                        p["pillar"],
                        " ".join(p["major"]) or "—",
                        "–".join(map(str, p["decade"])),
                        p["annual_name"],
                    )
                    for p in z["palaces"]
                ],
            )
            + "</details></section>"
        )
    if "western" in data:
        w = data["western"]
        out.append(western_section(w, " · Person A" if "partner" in w else ""))
        if "partner" in w:
            out.append(western_section(w["partner"], " · Person B"))
            out.append(synastry_section(w))
        if "transits" in w:
            out.append(transit_section(w["transits"]))
    if "qimen" in data:
        q = data["qimen"]
        out.append(
            "<section><label>Qi Men Dun Jia · 奇门遁甲</label><h2>Question timing</h2><p>"
            + q["clock"][:16].replace("T", " ")
            + " · "
            + escape(data["question_zone"])
            + "</p>"
        )
        out.append(
            "<small>Board time · " + q["chart_time"].replace("T", " ") + "</small>"
        )
        if q["different_ju"]:
            out.append(
                "<aside>The methods produce different boards for this moment. A timing conclusion depends on the school you choose.</aside>"
            )
        for key, v in q["boards"].items():
            ref = data["comparison"]["qimen"][key]
            lead = v["值符值使"]
            out.append(
                "<details><summary>"
                + v["排盤方式"]
                + " · "
                + v["排局"]
                + " · 天"
                + lead["值符星宮"][0]
                + " / "
                + lead["值使門宮"][0]
                + "門</summary>"
            )
            out.append(
                "<p>Highlighted palace · "
                + (ref["palace"] or "—")
                + " for "
                + ref["symbol"]
                + ref["layer"]
                + '. South is at the top.</p><div class="nine">'
            )
            for palace, direction in DIRECTIONS.items():
                cl = ' class="focus"' if palace == ref["palace"] else ""
                out.append(
                    f"<div{cl}><span>{direction} · {palace}</span><strong>"
                    + " ".join(v[k].get(palace, "–") for k in ("神", "星", "門"))
                    + "</strong><span>"
                    + " / ".join(
                        "".join(v[k].get(palace, "–")) for k in ("天盤", "地盤")
                    )
                    + "</span></div>"
                )
            out.append("</div></details>")
        out.append("</section>")
    out.append(
        "<script>let closed=[];window.addEventListener('beforeprint',()=>{"
        "closed=Array.from(document.querySelectorAll('details:not([open])'));"
        "closed.forEach(el=>el.open=true)});"
        "window.addEventListener('afterprint',()=>closed.forEach(el=>el.open=false))</script>"
        "<footer>Independent local calculation · Traditional interpretations are for reflection. They do not establish what will happen. This file includes personal chart data.</footer></main></html>"
    )
    return "".join(out)
