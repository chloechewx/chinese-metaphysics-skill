"""Behavioral checks for the independent reading layer."""

import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path

import methods as m
import read
from report import render

SG = "Asia/Singapore"
HERE = Path(__file__).resolve().parent


def run(*args):
    return read.cast(read.parser().parse_args(args))


class Readings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.full = run(
            "--birth",
            "2000-05-05 23:20",
            "--zone",
            SG,
            "--longitude",
            "103.85",
            "--gender",
            "female",
            "--as-of",
            "2026-06-09",
            "--topic",
            "career",
            "--question-time",
            "2026-06-09 10:20",
        )

    def test_solar_variant(self):
        b = self.full["bazi"]
        self.assertEqual(b["pillars"], ["庚辰", "辛巳", "癸亥", "癸亥"])
        self.assertEqual(b["clock_pillars"][-1], "甲子")
        self.assertTrue(b["warnings"])

    def test_strength_ambiguity(self):
        s = self.full["bazi"]["strength"]
        self.assertEqual((s["weighted"], s["majority"]), ("borderline", "strong"))
        self.assertEqual(s["climate_stems"][0]["stem"], "辛")
        self.assertIsNone(s["useful_stem_candidate"])

    def test_hidden_career_signals(self):
        d = run(
            "--birth",
            "1990-05-15 14:30",
            "--zone",
            SG,
            "--longitude",
            "103.85",
            "--gender",
            "female",
            "--as-of",
            "2026-06-09",
            "--topic",
            "career",
        )
        signals = d["comparison"]["bazi"]["relevant_gods"]
        self.assertEqual({s["layer"] for s in signals}, {"hidden"})
        self.assertTrue({"正官", "七杀"} <= {s["god"] for s in signals})

    def test_palaces(self):
        z = self.full["ziwei"]
        self.assertEqual(sum(len(p["major"]) for p in z["palaces"]), 14)
        self.assertEqual(
            {p["name"]: p["major"] for p in z["palaces"] if p["name"] == "命宫"},
            {"命宫": ["巨门"]},
        )
        self.assertEqual(z["decade"]["禄"], {"star": "太阳", "natal_palace": "官禄"})
        self.assertEqual(z["annual"]["忌"]["star"], "廉贞")
        self.assertEqual(
            self.full["comparison"]["ziwei"]["group"], ["官禄", "财帛", "命宫", "夫妻"]
        )
        for key in read.TOPICS:
            self.assertEqual(len(read.cross_check(self.full, key)["ziwei"]["group"]), 4)

    def test_question_methods(self):
        q = self.full["qimen"]
        self.assertTrue(q["different_ju"])
        self.assertEqual(q["boards"]["chaibu"]["排局"], "陽遁三局中元")
        board = q["boards"]["maoshan"]
        self.assertEqual(board["排局"], "陽遁六局上元")
        self.assertEqual(board["值符值使"]["值使門宮"], ["開", "坤"])
        self.assertEqual(board["值符值使"]["值符星宮"], ["心", "兌"])
        self.assertEqual(len(board["地盤"]), 9)
        self.assertEqual(
            board["門"],
            dict(zip("坎坤震巽乾兌艮離", "傷開景死生休杜驚")),
        )
        for x in read.cross_check(self.full, "relationships")["qimen"].values():
            self.assertIsNotNone(x["palace"])
        # Verify that a subsequent cast still uses the original library method.
        t = m.local_time("2026-06-09 10:20", SG)
        self.assertEqual(
            m.boards(t, None, "chaibu")["boards"]["chaibu"], q["boards"]["chaibu"]
        )

    def test_second_question(self):
        data = run(
            "--question-time",
            "2026-06-12 10:20",
            "--question-zone",
            SG,
            "--method",
            "maoshan",
        )
        self.assertNotIn("bazi", data)
        self.assertEqual(data["qimen"]["boards"]["maoshan"]["排局"], "陽遁三局中元")
        self.assertIn("陽遁三局", render(data))

    def test_solar_term_progression(self):
        m._import_qimen()
        import config

        t = datetime(2026, 6, 5, 23, 48, 21, tzinfo=m.CST)
        for hours, ju in (
            (0, "六"),
            (119, "六"),
            (120, "三"),
            (239, "三"),
            (240, "九"),
        ):
            self.assertEqual(m.maoshan(t + timedelta(hours=hours), config)[1][2], ju)
        self.assertEqual(
            m.maoshan(datetime(2026, 7, 10, tzinfo=m.CST), config)[1][0], "陰"
        )

    def test_historical_and_midnight(self):
        self.assertEqual(
            m.local_time("1980-05-05 12:00", SG).utcoffset(),
            timedelta(hours=7, minutes=30),
        )
        self.assertEqual(
            m.corrected(m.local_time("2000-05-05 00:15", SG), 103.85).date(),
            date(2000, 5, 4),
        )

    def test_dst_gap_and_fold(self):
        with self.assertRaises(ValueError):
            m.local_time("2025-03-09 02:30", "America/New_York")
        with self.assertRaises(ValueError):
            m.local_time("2025-11-02 01:30", "America/New_York")
        a, b = [m.local_time("2025-11-02 01:30", "America/New_York", i) for i in (0, 1)]
        self.assertEqual(m.corrected(b, -74) - m.corrected(a, -74), timedelta(hours=1))

    def test_unknown_birth_time(self):
        d = run("--birth", "2026-02-04", "--zone", SG)
        self.assertEqual(len(d["partial_bazi"]["possible_clock_pillars"]), 2)
        self.assertNotIn("ziwei", d)
        self.assertNotIn("bazi", d)
        self.assertIn("Three pillars", render(d))

    def test_input_errors(self):
        for args in (
            [],
            ["--birth", "2000-01-01 10:20", "--zone", SG],
            ["--birth", "2000-02-31", "--zone", SG],
            ["--birth", "2000-01-01", "--zone", SG, "--longitude", "103.85"],
            ["--question-time", "2026-06-09 10:20"],
        ):
            with self.assertRaises(ValueError):
                run(*args)

    def test_climate_grid(self):
        self.assertEqual(
            set(m.CLIMATE), {a + "|" + b for a in m.bz.STEMS for b in m.bz.BRANCHES}
        )
        for c in m.CLIMATE.values():
            self.assertTrue(c["general"] and c["note"])
            self.assertTrue(set(c["general"] + c["conditional"]) <= set(m.bz.STEMS))

    def test_sample_dates(self):
        # Structural coverage only. No external ground truth is implied.
        for i in range(240):
            dt = datetime(1950, 1, 1) + timedelta(days=115 * i, hours=i % 24)
            ec = m.bz.cast(dt)
            row = [ec.getYear(), ec.getMonth(), ec.getDay(), ec.getTime()]
            hidden = [
                ec.getYearHideGan(),
                ec.getMonthHideGan(),
                ec.getDayHideGan(),
                ec.getTimeHideGan(),
            ]
            s = m.strength(ec, row, hidden, "majority")
            self.assertEqual(s["verdict"], s["majority"])
            self.assertTrue(0 <= s["support_pct"] <= 100)
            if s["useful_stem_candidate"]:
                self.assertEqual(s["majority"], s["weighted"])
                self.assertIn(
                    m.bz.STEM_ELEMENT[s["useful_stem_candidate"]], s["balance_elements"]
                )

    def test_report_and_cli(self):
        html = render(self.full)
        self.assertIn("陽遁六局", html)
        self.assertIn("太阳", html)
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run(
                [
                    sys.executable,
                    str(HERE / "read.py"),
                    "--zone",
                    SG,
                    "--birth",
                    "1990-05-15",
                    "--json",
                    "chart.json",
                    "--html",
                    "chart.html",
                ],
                cwd=folder,
                check=True,
            )
            self.assertTrue(
                json.loads((Path(folder) / "chart.json").read_text(encoding="utf8"))[
                    "partial_bazi"
                ]
            )
            self.assertTrue((Path(folder) / "chart.html").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
