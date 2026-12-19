# Calculation conventions

## Time

read.py resolves local time with zoneinfo and the historical UTC offset including daylight saving. Missing local times are rejected and repeated times need a fold. Birth solar correction uses four minutes per degree from the effective meridian, plus an approximate equation of time. It retains seconds but the engines cast at minute precision. Expect sensitivity within a minute or two of a boundary. The hour or civil date can change. BaZi uses sect 2, keeping the day until midnight. Zi Wei uses py-iztro's separate late Zi index. A date without a time is sampled across the civil day, with no solar correction. It cannot establish an exact instant.

The natal calculation follows the upstream local chart convention. It also checks year and month against the birth instant in UTC+8, the calendar library's term basis. When these disagree, disclose both. The BaZi annual pillar uses noon on the requested analysis date. Luck ranges use the library's calendar years. Zi Wei annual and decade layers use the library's horoscope for that date at noon. Year boundaries need not agree.

## BaZi

The weighted method is the upstream heuristic. It uses stem support, month and hidden roots, seasonal state and interaction penalties. Strong starts at 57 percent, weak ends at 43 percent. The independent majority check counts three votes. Seasonal 旺 or 相, any same-element hidden root, and support from at least two of the three non-day visible stems each count once. Two votes mean strong. These are alternative conventions, never probabilities. --strength majority changes the selected view. Both calculations remain visible.

The month theme is the Ten God of the first hidden stem of the month branch. It is a starting point only. No full special-pattern or transformation adjudication is attempted.

The climate lookup uses all 120 day-stem/month-branch cells from the reviewed source in [sources](sources.md). Read the general and conditional lists separately. Status describes support for the older table in that source. General candidates may still require conditions. A useful stem is only proposed if the two strength methods agree, the cell has supported_with_conditions status and exactly one general candidate overlaps the strength-balancing elements. Explain its required conditions and whether the stem is present. This screening rule is our own conservative convention. Never present the result as a prescription.

## Zi Wei and Qi Men

For the selected palace, use its two trine branches and opposite (offsets four, eight and six). The JSON records all placements and maps the annual and decade transformations to the natal palaces of their stars. Focus mappings are interpretive aids. Career uses 官禄 and 開門, wealth 财帛 and 生門, relationships 夫妻 and 六合, study 父母 and 景門. A general reading starts from 命宫 and the lead gate. No overall score combines the charts.

Qi Men offers the upstream 拆補 and 置閏 and an independent 茅山 variant on the same rotating board. The latter starts the upper cycle at the solar term instant, advances after 120 and 240 elapsed hours, and holds the lower cycle until the next term. The selection uses the real question instant in UTC+8. The board uses the chosen local clock or solar time. The upstream methods treat chart wall time as UTC+8 for solar terms. Outside that zone flag possible term-edge differences, especially when daylight saving applies. Board conventions such as centre placement can still differ across tools.
