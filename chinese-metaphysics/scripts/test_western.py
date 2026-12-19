"""Tropical zodiac checks against published Cafe Astrology sample positions."""

import unittest

import read
from report import render
from western import aspects, placement


def run(*args):
    return read.cast(read.parser().parse_args(args))


class Western(unittest.TestCase):
    def test_dublin_profile(self):
        # https://cafeastrology.com/samplepersonalityprofile.html
        data = run(
            "--western-only",
            "--birth",
            "1960-05-10 02:00",
            "--zone",
            "Europe/Dublin",
            "--latitude",
            "53.333333",
            "--longitude",
            "-6.25",
        )
        self.assertNotIn("bazi", data)
        w = data["western"]
        self.assertEqual(w["utc"], "1960-05-10T01:00:00+00:00")
        for body, deg, minute in [
            ("Sun", 49, 23),
            ("Moon", 212, 57),
            ("Mercury", 40, 32),
            ("Venus", 37, 38),
            ("Mars", 359, 2),
            ("Jupiter", 273, 0),
            ("Saturn", 288, 18),
            ("Uranus", 137, 2),
            ("Neptune", 217, 27),
            ("Pluto", 153, 36),
            ("Ascendant", 292, 48),
            ("Midheaven", 238, 49),
        ]:
            with self.subTest(body=body):
                self.assertAlmostEqual(
                    w["placements"][body]["longitude"], deg + minute / 60, delta=0.03
                )
        self.assertIn("Capricorn", render(data))
        self.assertTrue(
            any(
                a["bodies"] == ["Mercury", "Venus"] and a["aspect"] == "conjunction"
                for a in w["aspects"]
            )
        )

    def test_los_angeles_life_path(self):
        # https://cafeastrology.com/samplelifepathreport.html
        w = run(
            "--western-only",
            "--birth",
            "1975-06-04 09:09",
            "--zone",
            "America/Los_Angeles",
            "--latitude",
            "34.052222",
            "--longitude",
            "-118.242778",
        )["western"]
        for name, deg, minute in [
            ("Sun", 73, 25),
            ("Moon", 13, 5),
            ("Ascendant", 118, 53),
            ("Midheaven", 17, 52),
        ]:
            self.assertAlmostEqual(
                w["placements"][name]["longitude"], deg + minute / 60, delta=0.03
            )
        self.assertEqual(w["placements"]["Ascendant"]["sign"], "Cancer")

    def test_unknown_time(self):
        d = run("--western-only", "--birth", "2024-03-20", "--zone", "UTC")
        self.assertEqual(d["western"]["possible_signs"]["Sun"], ["Pisces", "Aries"])
        self.assertNotIn("placements", d["western"])
        self.assertIn("Pisces", render(d))
        self.assertEqual(
            run("--western-only", "--birth", "1990-05-15")["western"]["possible_signs"],
            {"Sun": ["Taurus"]},
        )

    def test_birth_instant_not_solar_clock(self):
        args = ["--birth", "2000-05-05 23:20", "--zone", "Asia/Singapore"]
        d = run(
            *args,
            "--western",
            "--gender",
            "female",
            "--longitude",
            "103.85",
            "--latitude",
            "1.29",
            "--as-of",
            "2026-06-09",
        )
        w = run(*args, "--western-only")["western"]
        self.assertNotIn("Ascendant", w["placements"])
        self.assertNotIn("house", w["placements"]["Moon"])
        timed = run(
            *args, "--western-only", "--longitude", "103.85", "--latitude", "1.29"
        )["western"]
        self.assertEqual(d["western"], timed)
        self.assertEqual(
            timed["placements"]["Moon"], {**w["placements"]["Moon"], "house": 5}
        )
        self.assertEqual(d["western"]["utc"], "2000-05-05T15:20:00+00:00")
        self.assertTrue(d["bazi"]["chart_time"].startswith("2000-05-05T22:18"))
        self.assertIn("Taurus", render(d))
        self.assertIn("ziwei", d)

    def test_zodiac_and_aspects(self):
        self.assertEqual(len({placement(i * 30)["sign"] for i in range(12)}), 12)
        self.assertEqual(placement(360)["sign"], "Aries")
        self.assertEqual(placement(-1)["sign"], "Pisces")
        self.assertEqual(aspects({"Sun": 359, "Moon": 1})[0]["orb"], 2)
        self.assertEqual(aspects({"Sun": 20, "Moon": 201})[0]["aspect"], "opposition")
        self.assertFalse(aspects({"Sun": 20, "Moon": 50}))

    def test_invalid_input(self):
        for args in (
            ["--birth", "2024-03-10 02:30", "--zone", "America/New_York"],
            [
                "--birth",
                "1990-05-15 12:30",
                "--zone",
                "UTC",
                "--latitude",
                "91",
                "--longitude",
                "0",
            ],
            ["--birth", "1990-05-15 12:30", "--zone", "UTC", "--latitude", "1"],
            ["--birth", "1990-05-15 12:30"],
            ["--birth", "2011-12-30", "--zone", "Pacific/Apia"],
            ["--question-time", "2026-01-01 12:00", "--zone", "UTC"],
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                run("--western-only", *args)


if __name__ == "__main__":
    unittest.main(verbosity=2)
