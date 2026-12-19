"""House, relationship, timing and interpretation checks on public or synthetic data."""

import shlex
import unittest

from report import render
from test_western import run
from western import BODIES, chart, cross_aspects, house_number, transit_phase

A = [
    "--western-only",
    "--birth",
    "1960-05-10 02:00",
    "--zone",
    "Europe/Dublin",
    "--latitude",
    "53.333333",
    "--longitude",
    "-6.25",
]
B = [
    "--partner-birth",
    "1975-06-04 09:09",
    "--partner-zone",
    "America/Los_Angeles",
    "--partner-latitude",
    "34.052222",
    "--partner-longitude",
    "-118.242778",
]
T = ["--transit", "1975-06-04 16:09", "--transit-zone", "UTC"]


class Overlays(unittest.TestCase):
    def test_published_cusps(self):
        # Cafe Astrology Personality Profile and Life Path reports. Each prints
        # six cusps. The remaining six are opposite by construction.
        w = run(*A, *B)["western"]
        for c, expected in [
            (w, [(292, 48), (353, 55), (34, 59), (58, 49), (76, 20), (92, 38)]),
            (
                w["partner"],
                [(118, 53), (140, 50), (166, 36), (197, 52), (233, 15), (268, 1)],
            ),
        ]:
            self.assertEqual(c["house_system"], "placidus")
            first = [d + m / 60 for d, m in expected]
            self.assertEqual(len(c["houses"]), 12)
            for h, x in zip(
                c["houses"], first + [(x + 180) % 360 for x in first], strict=True
            ):
                self.assertAlmostEqual(h["longitude"], x, delta=0.03)
            self.assertEqual(len({h["theme"] for h in c["houses"]}), 12)
        self.assertEqual(w["placements"]["Sun"]["house"], 3)
        self.assertEqual(w["partner"]["placements"]["Venus"]["house"], 12)

    def test_whole_sign_and_wrap(self):
        w = run(*A, "--house-system", "whole-sign")["western"]
        self.assertEqual(
            [h["longitude"] for h in w["houses"]],
            [(270 + i * 30) % 360 for i in range(12)],
        )
        self.assertEqual(w["placements"]["Sun"]["house"], 5)
        self.assertEqual(w["placements"]["Midheaven"]["sign"], "Scorpio")
        for i, h in enumerate(w["houses"]):
            self.assertEqual(house_number(h["longitude"], w["houses"]), i + 1)
            self.assertEqual(house_number(h["longitude"] - 0.001, w["houses"]), i or 12)

    def test_polar(self):
        w = chart("2000-01-01 12:00", "UTC", latitude=70, longitude=20)
        self.assertNotIn("houses", w)
        self.assertIn("whole-sign", str(w["warnings"]))
        self.assertEqual(
            len(
                chart(
                    "2000-01-01 12:00",
                    "UTC",
                    latitude=70,
                    longitude=20,
                    house_system="whole-sign",
                )["houses"]
            ),
            12,
        )

    def test_overlay_direction_and_orbs(self):
        w = run(*A, *B)["western"]
        s = w["synastry"]
        self.assertEqual(s["a_in_b"]["Sun"], 10)
        self.assertEqual(s["b_in_a"]["Sun"], 4)
        self.assertEqual(len(s["a_in_b"]), 10)
        self.assertEqual(len(s["b_in_a"]), 10)
        # A Jupiter 273, B Pluto 186°31
        hit = next(h for h in s["aspects"] if h["bodies"] == ["Jupiter", "Pluto"])
        self.assertEqual(hit["aspect"], "square")
        self.assertAlmostEqual(hit["orb"], 3 + 31 / 60, delta=0.05)
        self.assertEqual(cross_aspects({"Sun": 359}, {"Sun": 1})[0]["orb"], 2)
        self.assertFalse(cross_aspects({"Sun": 359}, {"Sun": 1.01}, 2))
        self.assertEqual(
            len(cross_aspects({"Sun": 0, "Moon": 90}, {"Sun": 0, "Moon": 90})), 4
        )

    def test_missing_coordinates(self):
        w = run(*A, *B[:4], *T)["western"]
        self.assertNotIn("a_in_b", w["synastry"])
        self.assertEqual(len(w["synastry"]["b_in_a"]), 10)
        self.assertFalse(
            any(a["bodies"][1] == "Ascendant" for a in w["synastry"]["aspects"])
        )
        w = run(*A[:5], *B[:4], *T)["western"]
        self.assertNotIn("houses", w)
        self.assertNotIn("b_in_a", w["synastry"])
        self.assertNotIn("house", w["transits"]["placements"]["Sun"])
        self.assertTrue(w["transits"]["aspects"])

    def test_transit_matches_published_sky(self):
        w = run(*A, *B, *T)["western"]
        t = w["transits"]
        self.assertEqual(t["utc"], w["partner"]["utc"])
        self.assertEqual(list(t["placements"]), BODIES)
        for name, (deg, minute) in zip(
            BODIES,
            [
                (73, 25),
                (13, 5),
                (82, 20),
                (118, 9),
                (10, 42),
                (17, 25),
                (107, 23),
                (208, 48),
                (250, 20),
                (186, 31),
            ],
            strict=True,
        ):
            pt = t["placements"][name]
            self.assertAlmostEqual(pt["longitude"], deg + minute / 60, delta=0.03)
            self.assertEqual(pt["house"], w["synastry"]["b_in_a"][name])
        self.assertTrue(all(a["orb"] <= 2 for a in t["aspects"]))
        for h in t["aspects"]:
            target = w["placements"][h["bodies"][1]]["longitude"]
            body = t["placements"][h["bodies"][0]]
            self.assertAlmostEqual(
                abs(
                    abs((body["longitude"] - target + 180) % 360 - 180)
                    - h["exact_angle"]
                ),
                h["orb"],
                delta=0.001,
            )
        self.assertEqual(
            run(
                *A, "--transit", "1975-06-05 00:09", "--transit-zone", "Asia/Singapore"
            )["western"]["transits"]["utc"],
            "1975-06-04T16:39:00+00:00",
        )

    def test_worked_reading(self):
        w = run(
            *shlex.split(
                '--western-only --birth "1990-05-15 14:30" --zone Asia/Singapore --latitude 1.29 --longitude 103.85 --partner-birth "1992-09-08 08:10" --partner-zone Europe/London --partner-latitude 51.51 --partner-longitude -0.13 --transit "2026-12-19 12:00" --transit-zone Asia/Singapore --topic relationships'
            )
        )["western"]
        self.assertEqual(w["house_reflection"]["house"], 7)
        self.assertEqual(w["placements"]["Venus"]["sign"], "Aries")
        s = w["synastry"]
        self.assertEqual((s["a_in_b"]["Venus"], s["b_in_a"]["Venus"]), (7, 1))
        for section, x, y, aspect, orb, phase in [
            (s, "Jupiter", "Mercury", "sextile", 0.02, None),
            (s, "Jupiter", "Venus", "square", 0.14, None),
            (w["transits"], "Mars", "Mercury", "trine", 0.48, "applying"),
            (w["transits"], "Mercury", "Mars", "square", 1.52, "separating"),
        ]:
            contact = next(h for h in section["aspects"] if h["bodies"] == [x, y])
            self.assertEqual(contact["aspect"], aspect)
            self.assertAlmostEqual(contact["orb"], orb, delta=0.01)
            self.assertEqual(contact.get("phase"), phase)
        self.assertEqual(w["transits"]["placements"]["Mars"]["house"], 12)
        self.assertEqual(w["transits"]["placements"]["Jupiter"]["motion"], "retrograde")

    def test_cusp_warning_and_no_invented_reading(self):
        from western_reading import reflections

        w = chart("2000-03-10 12:00", "UTC", latitude=1, longitude=104)
        self.assertTrue(
            any("Jupiter" in msg and "house 8" in msg for msg in w["warnings"])
        )
        self.assertEqual(reflections({"aspects": []}), [])
        outer = cross_aspects({"Pluto": 80}, {"Neptune": 80})
        self.assertTrue(outer)
        self.assertEqual(reflections({"aspects": outer}), [])
        self.assertEqual(reflections({"aspects": outer}, transit=True), [])

    def test_motion(self):
        self.assertEqual(transit_phase(359, 0, 0, 1), "applying")
        self.assertEqual(transit_phase(359, 0, 0, -1), "separating")
        self.assertEqual(transit_phase(181, 0, 180, -1), "applying")
        self.assertEqual(transit_phase(181, 0, 180, 1), "separating")
        self.assertEqual(transit_phase(60, 0, 60, 1), "near exact")
        self.assertEqual(transit_phase(59, 0, 60, 0), "stationary")

    def test_invalid_and_repeated_times(self):
        for args in [
            A + ["--partner-zone", "UTC"],
            A + ["--transit-fold", "0"],
            A + B[:2],
            A + ["--transit", "2026-12-01"],
            A + ["--partner-birth", "1990-10-05", "--partner-zone", "UTC"],
            A[:5] + ["--house-system", "placidus"],
            ["--birth", "1990-01-01", "--western-only", *T],
            A[1:] + T,
        ]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                run(*args)
        for flag in ["partner-birth", "transit"]:
            prefix = flag.split("-")[0]
            args = [
                *A,
                "--" + flag,
                "2024-11-03 01:30",
                "--" + prefix + "-zone",
                "America/New_York",
            ]
            with self.assertRaises(ValueError):
                run(*args)
            key = "partner" if prefix == "partner" else "transits"
            times = [
                run(*args, "--" + prefix + "-fold", str(i))["western"][key]["utc"]
                for i in (0, 1)
            ]
            self.assertEqual(
                times, ["2024-11-03T05:30:00+00:00", "2024-11-03T06:30:00+00:00"]
            )

    def test_explanations_trace_back_to_the_chart(self):
        d = run(*A, *B, *T)
        html = render(d)
        w = d["western"]
        for c in (w, w["partner"]):
            note = c["house_reflection"]
            n = c["placements"][note["body"]]["house"]
            self.assertEqual(note["house"], n)
            self.assertIn(c["houses"][n - 1]["theme"].lower(), note["reading"])
        for section, left, right in [
            (w["synastry"], "A", "B"),
            (w["transits"], "Transiting", "Natal"),
        ]:
            self.assertTrue(section["reflections"])
            for r in section["reflections"]:
                hit = section["aspects"][r["aspect_index"]]
                a, b = hit["bodies"]
                for token in (
                    left + " " + a,
                    right + " " + b,
                    hit["aspect"],
                    f"{hit['orb']:.3f}°",
                ):
                    self.assertIn(token, r["evidence"])
                self.assertIn(r["evidence"], html)
                self.assertTrue(r["question"].endswith("?"))
                self.assertIn(r["question"], html)
                if "phase" in hit:
                    self.assertIn(hit["phase"], r["evidence"])
                    n = section["placements"][a]["house"]
                    self.assertIn(f"natal house {n}", r["evidence"])
                    self.assertIn(w["houses"][n - 1]["theme"].lower(), r["reading"])
                elif a in BODIES:
                    n = section["a_in_b"][a]
                    self.assertIn(f"B’s house {n}", r["evidence"])
                    self.assertIn(
                        w["partner"]["houses"][n - 1]["theme"].lower(), r["reading"]
                    )
        for h in w["houses"]:
            self.assertIn(h["theme"], html)
        self.assertIn("A in B", html)
        self.assertIn("B in A", html)


if __name__ == "__main__":
    unittest.main(verbosity=2)
