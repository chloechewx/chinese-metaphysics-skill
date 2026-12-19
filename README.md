# Chinese Metaphysics Skill for Claude Code

A deterministic, reference-backed skill for casting and interpreting
classical Chinese metaphysics charts: **BaZi** (四柱八字 — Four Pillars of Destiny),
**Zi Wei Dou Shu** (紫微斗数 — Purple Star Astrology), and **Qi Men Dun Jia**
(奇门遁甲 — Mysterious gates Divination).

Python scripts calculate the charts locally. The assistant explains the
results and where traditional methods disagree. Treat readings as prompts
for reflection. The tests check software behavior, not predictive accuracy.

## What you can do

- **Read the Western zodiac in English** on its own or alongside the Chinese charts. Includes all 12 tropical signs, Sun, Moon, rising sign, Midheaven, planetary placements and five major aspects.
- **Compare all three charts** for career, wealth, relationships, study or a general reading
- **Compare schools** using two BaZi strength checks and three Qi Men methods
- **Export a report** as standalone HTML for printing or JSON for further analysis

- **Cast BaZi charts** — Four Pillars with luck pillars and annual overlays
- **Generate Zi Wei Dou Shu readings** — Purple Star charts with decade
  and annual forecasts
- **Perform Qi Men divination** — determine auspicious timing for decisions
- **Select auspicious dates (择日)** — almanac layer (宜/忌, 建除, 二十八宿,
  hour-level detail) cross-referenced against a natal chart for a business
  opening (开市), wedding, move, or signing
- **Check compatibility** — cross-examine multiple natal branches
- **Verify external charts** — reproduce charts from other practitioners
  and apps to compare methodology

## Installation

```bash
npx -y skills add chloechewx/chinese-metaphysics-skill \
  --skill chinese-metaphysics
```
Alternatively, upload the included `chinese-metaphysics.zip` to Claude Skills.

## Local setup

Use Python 3.10 for the tested combination of Qi Men dependencies. From
the repository root, create a virtual environment and activate it. On Windows
use `py -3.10 -m venv .venv` followed by `.\.venv\Scripts\Activate.ps1`.
On macOS or Linux use `python3.10 -m venv .venv` followed by `source .venv/bin/activate`.

~~~bash
cd chinese-metaphysics
python -m pip install -r requirements.txt
~~~

Run the examples and tests below from that directory. The individual
`cast_*.py` commands are still available.

## Quick start

Ask Claude to cast a chart with a birth date, time, location, and gender:
```
Cast my BaZi: born 1990-05-15, 14:30, Singapore, female
```

Other common requests:
- "Give me a Zi Wei reading for the same chart"
- "Is this a good time to start a new project?" (Qi Men timing)
- "Pick an auspicious date to open my shop in August 2026" (择日)
- "Check compatibility: my chart vs someone born 1988-03-22"
- "I have a chart from [insert Screenshot] — does it match yours?"

## Western zodiac

Ask Claude “What is my English zodiac sign? I was born on 15 May 1990.” For a Big Three reading, include the local birth time and birthplace. No gender is required for Western readings.

~~~bash
python scripts/read.py --western-only --birth 1990-05-15
python scripts/read.py --western-only --birth "1990-05-15 14:30" --zone Asia/Singapore --latitude 1.29 --longitude 103.85 --html zodiac.html
~~~

A date alone gives the Sun sign or possible signs near a transition. A time zone narrows the range and adds possible Moon signs. The Ascendant and Midheaven require the time and both coordinates. The Western chart always uses the recorded birth moment. To include it in the combined example below, add `--western --latitude 1.29`.

The [interpretation guide](chinese-metaphysics/references/western.md) draws on public [Cafe Astrology](https://cafeastrology.com/articles/how-to-read-natal-chart-report.html) guides and includes source links. Calculations run locally. The skill does not reproduce a hosted report or calculate houses or transits.

For Western-only use, `python -m pip install ephem tzdata` is sufficient. For the full skill use the requirements file above.

## Combined chart example

~~~bash
python scripts/read.py --birth "2000-05-05 23:20" --zone Asia/Singapore --longitude 103.85 --gender female --as-of 2026-06-09 --question-time "2026-06-09 10:20" --topic career --html reading.html --json reading.json
~~~

Omit both output flags to print JSON without saving a file. Keep reports
private because they include birth details. The HTML works offline.

- For a birth chart alone omit `--question-time`. If the time is unknown use `--birth 2000-05-05 --zone Asia/Singapore` for a limited reading.
- For a standalone question use `python scripts/read.py --question-time "2026-06-09 10:20" --question-zone Asia/Singapore --method all`.
- Birth and question times are separate. Each uses local clock time unless its own longitude is supplied. The question zone defaults to the birth zone.
- See [calculation conventions](chinese-metaphysics/references/methods.md) for historical offsets, solar-term limits, seasonal candidates and school differences. Run `python scripts/read.py --help` for all options.

## Testing

~~~bash
python scripts/run_tests.py
~~~

This runs the original chart and almanac checks plus the combined reading
suite, including historical offsets, daylight-saving transitions, school
comparisons and report output. Western tests compare placements against two published sample charts.

## Feedback & contributions

Found a calculation error, a methodology fork that isn't documented,
or a chart that doesn't match your expectations?

- **GitHub Issues** — open an issue at
  `https://github.com/chloechewx/chinese-metaphysics-skill/issues`
- **Email** — invertedspearofheaven@proton.me


## License

MIT. Seasonal reference data includes an adaptation from
[chinese-fortune](chinese-metaphysics/references/sources.md) under its
[MIT license](chinese-metaphysics/references/chinese-fortune-LICENSE.txt).
