---
name: chinese-metaphysics
description: Cast and explain BaZi (八字), Zi Wei Dou Shu (紫微斗数), Qi Men Dun Jia (奇门遁甲) and Western tropical zodiac charts. Use for Four Pillars, Day Master strength, useful gods (用神), luck cycles, Purple Star readings, Chinese zodiac compatibility, annual overlays, auspicious date selection (择日), and checking charts from other sources. Also use for English zodiac or star signs, Sun and Moon signs, Ascendant or rising sign, the Big Three, planetary placements, natal aspects, astrological houses, relationship synastry, planetary transits or a joint Chinese and Western reading.
license: MIT
metadata:
  version: "1.4.0"
---

# Chinese Metaphysics and Western Zodiac

Casting is deterministic and runs in code. Interpretation is classical and runs through the reference files. Never compute pillars, star placements, or shensha mentally — solar-term boundaries and hour conversions are exactly where mental arithmetic fails silently.

## Scripts Reference

| Task | Script | Key flag |
|------|--------|----------|
| Western zodiac on its own or alongside Chinese charts | `scripts/read.py` | `--western-only` or `--western` |
| Combined chart, school comparison or printable report | `scripts/read.py` | `--birth`, `--question-time` or both |
| BaZi chart + luck pillars | `scripts/cast_bazi.py` | `--year YYYY` for annual overlay |
| Zi Wei Dou Shu chart | `scripts/cast_ziwei.py` | `--time-index 0..12` for a known two-hour period |
| Qi Men Dun Jia divination | `scripts/cast_qimen.py` | use question time, not birth time |
| Date selection almanac (择日) | `scripts/cast_zeri.py` | `--natal 亥,亥,辰,巳` cross-refs the natal chart; `--hours` for 時辰 detail |
| Chinese branch compatibility | `scripts/check_compat.py` | always use this; never reason from one branch |
| Verify all engines (post-change) | `scripts/run_tests.py` | reference charts, 择日 almanac and combined readings |

## Setup

Run from the directory containing this file. Use a Python 3.10 virtual environment
and install the dependencies with `python -m pip install -r requirements.txt`.
The pinned Qi Men libraries can require build tools on newer Python versions.

## Western zodiac

Read [the Western interpretation guide](references/western.md) for English sign meanings and examples. Use the tropical Sun sign for “English zodiac” or “star sign”. If “zodiac” alone is ambiguous, clarify whether the user means a Chinese animal or a Western sign. A Western-only calculation needs just `ephem` and `tzdata`, with no gender or Chinese calendar dependencies.

~~~bash
python scripts/read.py --western-only --birth 1990-05-15
python scripts/read.py --western-only --birth "1990-05-15 14:30" --zone Asia/Singapore --latitude 1.29 --longitude 103.85
~~~

- A date alone gives a Sun sign or alternatives. Add the birth zone for possible Moon signs. If a placement changes during the day, report the uncertainty.
- For timed charts use the birth zone and original recorded time. Coordinates are in degrees north and east, with negative values south or west. Supply both for the rising sign, Midheaven and houses. Never apply solar-time correction to the Western birth moment.
- For joint readings add `--western` and the birth coordinates to the normal birth command. Use `--western-only` to omit the Chinese charts. Leave both flags out for Chinese-only questions.
- Explain the placements in ordinary language. For houses, Western compatibility or timing, read [houses, synastry and transits](references/western-overlays.md). Name the evidence, give a plausible everyday example and invite the user to check it. Treat generated reflections as prompts. Read all warnings before interpreting.
- Use `--html PATH` or `--json PATH` only on request. Never submit personal information to a third-party calculator.

### Houses, synastry and transits

~~~bash
python scripts/read.py --western-only --birth "1990-05-15 14:30" --zone Asia/Singapore --latitude 1.29 --longitude 103.85 --partner-birth "1992-09-08 08:10" --partner-zone Europe/London --partner-latitude 51.51 --partner-longitude -0.13 --transit "2026-12-19 12:00" --transit-zone Asia/Singapore --topic relationships
~~~

- Timed births with coordinates include twelve Placidus houses by default. Use `--house-system whole-sign` when requested. Check the system and any uncertain cusps. Omit houses without reliable coordinates and time.
- For synastry add the partner's local time and own zone. Coordinates enable overlays into that person's houses. Keep A and B distinct. Without either time, run separate date-only readings. Do not invent noon or a match score.
- For a transit snapshot supply `--transit` with the time and `--transit-zone` (defaults to the birth zone). The target is always A. Use `--partner-fold` or `--transit-fold` to resolve repeated local hours. Chinese `--as-of` and Qi Men times are independent.
- Use only the options needed. The partner and transit groups work separately or together. Both require timed births for the people being read.

## Combined readings and reports

Use `read.py` for a combined reading, a school comparison or an export.
For a birth chart, collect the Gregorian birth date, local time, place and
gender convention for the traditional cycles. Resolve the place to an IANA
zone and longitude in degrees east. State the location and offset used.
For a lunar date, confirm the leap month and convert it first.

~~~bash
python scripts/read.py --birth "2000-05-05 23:20" --zone Asia/Singapore --longitude 103.85 --gender female --as-of 2026-06-09 --topic career
python scripts/read.py --question-time "2026-06-09 10:20" --question-zone Asia/Singapore --method all
~~~

- Combine these options for a joint reading. Use the time and place of the question for Qi Men. For “now” read the clock in the question zone. Never assume the question occurred at birth.
- For an unknown birth time, use `--birth YYYY-MM-DD --zone ZONE` alone. Give the possible three pillars and skip precise timing, strength and Zi Wei.
- Omitting longitude selects clock time. Use `--question-longitude` separately for a solar-time question. For a repeated hour clarify the earlier (0) or later (1) occurrence before supplying `--birth-fold` or `--question-fold`.
- Select `--topic general|career|wealth|relationships|study`. Compare the two strength checks and the requested Qi Men methods (`all`, `chaibu`, `zhirun`, `maoshan`). Read [calculation conventions](references/methods.md) and any warnings. A null useful stem means the rules leave the choice open. Explain the climate conditions before interpreting a candidate.
- Use `comparison` to identify relevant visible and hidden stems, palace groups and gates or deities. Distinguish direct placements from borrowed stars. Describe disagreements explicitly. Avoid forcing agreement or treating the month theme as a complete pattern analysis.
- The default output is JSON on stdout. Save `--html PATH` or `--json PATH` only when requested. Both contain personal information. Reuse the chart for follow-ups unless inputs change.

## Single-system commands

The individual birth scripts use longitude and a time-zone meridian.
For UTC+8 use 120 degrees, for UTC+9 use 135. Include the actual offset
at birth. The Qi Men script uses the question time and its own location.

### Step 1: Cast

Run the appropriate script(s) for the requested system:

```bash
python scripts/cast_bazi.py --date YYYY-MM-DD --time HH:MM \
  --longitude L --tz-meridian M --gender female|male [--year YYYY]

python scripts/cast_ziwei.py --date YYYY-MM-DD --time HH:MM \
  --longitude L --tz-meridian M --gender female|male

python scripts/cast_qimen.py --datetime "YYYY-MM-DD HH:MM" --longitude L
```

When both BaZi and Zi Wei are cast for the same person, cross-corroborate findings in the interpretation.

### Step 2: Check boundary cases

Before interpreting, check whether either of these applies:

- **Solar time correction changed the two-hour slot** — the BaZi script prints a clock-time VARIANT. Always tell the user which convention you are reading and why (see `references/methodology_forks.md` item 1).
- **Chart sits near a solar-term boundary or 23:00–24:00** — read `references/methodology_forks.md` before interpreting.

### Step 3: Interpret

Use only stars, gods, and interactions present in script output. Never invent shensha or interactions not printed.

| System | Reference file |
|--------|---------------|
| BaZi | `references/bazi_reading.md` |
| Zi Wei Dou Shu | `references/ziwei_and_qimen_reading.md` |
| Qi Men Dun Jia | `references/ziwei_and_qimen_reading.md` |
| Chinese branch compatibility | `references/bazi_reading.md` (compatibility section) |
| Boundary / school forks | `references/methodology_forks.md` |

### Step 4: Disclose forks

The Day Master strength verdict can legitimately differ between scoring schools, and it flips the advice. When the chart is near that boundary:

- Present conclusions that survive both verdicts
- State which method you used
- See `references/methodology_forks.md` item 3 for the full protocol

## Verifying External Charts

When the user brings a chart from another app or practitioner, reproduce it with the scripts and diff. Reference `references/methodology_forks.md` before declaring a mismatch.

| Expect exact match | Expect legitimate school differences |
|--------------------|--------------------------------------|
| Pillars, hidden stems, nayin | Hour pillar (solar time vs clock time) |
| Void branches | Life lord 命主 |
| 12 palace placements | Strength verdict and 用神 |
| Four transformations | Qi Men ju near solar-term boundaries |
| Decade ranges | |

**Known external engines (audited June 2026):**
- **Engine A** (solar time school) — matches our defaults exactly
- **Engine B** (clock time school) — matches the standalone scripts’ `--no-solar-correction` mode; solar-term boundaries are ephemeris-grade and trustworthy
- **Engine C** (open-source Zi Wei) — do not use for casting; has a buggy auxiliary-star engine (misplaces 擎羊陀羅左輔右弼火星鈴星天魁, omits 祿存)

## Testing

Run after any script change or environment change (library upgrades):

```bash
python scripts/run_tests.py
```

Runs the reference chart checks, the date-selection almanac suite and the combined reading tests.

## Honesty Requirements (non-negotiable)

- **Read every chart in isolation.** Base the reading only on the chart output.
  Do not bring in anything you know about the person from elsewhere — their job,
  studies, travel, past conversations, or any stored notes. Outside context
  contaminates the reading; the chart has to speak for itself.
- These are classical interpretive frameworks, not prediction engines. Present
  a reading as structured self-reflection — a mirror, not a forecast.
- Don't present timing as instructions for big decisions (starting a business,
  marriage, relocation, or anything medical, legal, or financial). Always point
  the user back to real-world factors.
- Explain every Chinese term the first time you use it, in plain words.
- Write "negative" flags as things to manage, never as fate.
- Keep the wording natural and direct. Skip the mystical register — say what a
  feature means for the person's actual life.
- If output from another AI or engine contains derivations, verify them with the
  scripts before endorsing them.
